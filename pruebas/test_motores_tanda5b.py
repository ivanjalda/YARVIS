"""Pruebas de la tanda 5b de motores (10 motores de portada) con red y archivos simulados.

Se ejecuta con: python3 pruebas/test_motores_tanda5b.py
No hace ninguna petición de verdad: todo pasa por una red falsa.
"""
import datetime as dt
import importlib.util
import os
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, util_t3, webs  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 9, 12, 0, tzinfo=dt.timezone.utc)
DOM = "web.com"


def motor(nombre):
    spec = importlib.util.spec_from_file_location("t5b_" + nombre, os.path.join(CARPETA, "m_" + nombre + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Red:
    def __init__(self):
        self.paginas, self.cabeceras, self.caida = {}, {}, False

    def http_json(self, url, cabeceras=None, datos=None, metodo=None, espera=30):
        if self.caida:
            return 0, "sin red"
        return self.paginas.get(url, (404, ""))

    def cabs(self, url, metodo="HEAD", espera=15, leer=0):
        if self.caida:
            return 0, {}, 0
        c, cab = self.cabeceras.get((url, metodo), self.cabeceras.get(url, (404, {})))
        return c, cab, 0


def pag(cuerpo="", cabeza=""):
    return f'<html lang="es"><head><title>Portada de prueba larga</title>{cabeza}</head><body>{cuerpo}</body></html>'


def sitemap(*fechas):
    filas = "".join(f"<url><loc>https://web.com/p{i}</loc><lastmod>{f}</lastmod></url>" for i, f in enumerate(fechas))
    return f'<?xml version="1.0"?><urlset>{filas}</urlset>'


DESC_OK = '<meta name="description" content="' + "Descripción clara y útil de la web para quien la busca en Google. " + '">'
FEED_OK = '<rss version="2.0"><channel><item><title>a</title></item></channel></rss>'
FEED_LINK = '<link rel="alternate" type="application/rss+xml" href="/feed.xml">'

# nombre: (malo, bueno); dict ruta -> html y opcional "cabs" -> {url: (codigo, {})}
CASOS = {
    "sitemap_fechas": (
        {"": pag(), "sitemap.xml": sitemap("2026-10-01", "2026-11-01")},
        {"": pag(), "sitemap.xml": sitemap("2026-10-01", "2026-12-05")}),
    "enlaces_externos": (
        {"": pag('<a href="https://otra.com/x">Otra</a>'), "cabs": {"https://otra.com/x": (404, {})}},
        {"": pag('<a href="https://otra.com/x">Otra</a>'), "cabs": {"https://otra.com/x": (200, {})}}),
    "meta_descripcion": (
        {"": pag("<p>Hola</p>")},
        {"": pag("<p>Hola</p>", DESC_OK)}),
    "h1_portada": (
        {"": pag("<p>Hola</p>")},
        {"": pag("<h1>Bienvenido</h1>")}),
    "alt_imagenes": (
        {"": pag('<img src="a.png"><img src="b.png"><img src="c.png" alt="c">')},
        {"": pag('<img src="a.png" alt="A"><img src="b.png" alt=""><img src="c.png">')}),
    "noindex_portada": (
        {"": pag("<p>Hola</p>", '<meta name="robots" content="noindex, nofollow">')},
        {"": pag("<p>Hola</p>", '<meta name="robots" content="index, follow">'), "cabs": {"https://web.com/": (200, {})}}),
    "rss_valido": (
        {"": pag("", FEED_LINK), "feed.xml": '<rss version="2.0"><channel></channel></rss>'},
        {"": pag("", FEED_LINK), "feed.xml": FEED_OK}),
    "enlaces_telegram": (
        {"": pag('<a href="https://t.me/canal_roto">Telegram</a>'), "cabs": {"https://t.me/canal_roto": (404, {})}},
        {"": pag('<a href="https://t.me/canal">Telegram</a>'), "cabs": {"https://t.me/canal": (200, {})}}),
    "seccion_suscripcion": (
        {"": pag("<p>Nuestros productos</p>")},
        {"": pag("<a href='/premium'>Hazte Premium</a>")}),
    "asistente_web": (
        {"": pag("<p>Nuestros productos</p>")},
        {"": pag('<div id="chat-box"></div>')}),
}


class Base(unittest.TestCase):
    def setUp(self):
        self.viejo = (comun.ESTADO, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios)
        comun.ESTADO = tempfile.mkdtemp()
        self.red = Red()
        comun.http_json = self.red.http_json
        util_t3.cabs = self.red.cabs
        comun.ahora = lambda: AHORA
        webs.negocios = lambda: [{"nombre": "Web", "repo": "", "dominio": DOM}]

    def tearDown(self):
        comun.ESTADO, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios = self.viejo

    def poner(self, caso):
        self.red.paginas, self.red.cabeceras = {}, {}
        for k, v in caso.items():
            if k == "cabs":
                self.red.cabeceras = dict(v)
            else:
                self.red.paginas[f"https://{DOM}/{k}"] = (200, v)


class Ciclo(Base):
    def test_web_buena_sin_fallo(self):
        for nombre, (_, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                self.poner(bueno)
                r = motor(nombre).run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertEqual(r["metrica"], 0, r)
                self.assertEqual(r["avisos"], [], r)

    def test_web_mala_avisa_una_vez_y_avisa_arreglo(self):
        for nombre, (malo, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                m = motor(nombre)
                self.poner(malo)
                r = m.run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertGreaterEqual(r["metrica"], 1, r)
                self.assertTrue(r["avisos"], "debe avisar de lo nuevo")
                self.assertIn(DOM, r["detalle"])
                self.assertEqual(m.run({"seco": False})["avisos"], [], "no debe repetir")
                self.poner(bueno)
                r3 = m.run({"seco": False})
                self.assertEqual(r3["metrica"], 0)
                self.assertTrue(any("Arreglado" in a for a in r3["avisos"]), r3)
                self.assertEqual(m.run({"seco": False})["avisos"], [])

    def test_red_caida(self):
        for nombre, (malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                m = motor(nombre)
                self.poner(malo)
                m.run({"seco": False})
                ruta = os.path.join(comun.ESTADO, nombre + "_datos.json")
                with open(ruta, encoding="utf-8") as f:
                    antes = f.read()
                self.red.caida = True
                r = m.run({"seco": False})
                self.assertFalse(r["ok"])
                self.assertEqual(r["avisos"], [])
                with open(ruta, encoding="utf-8") as f:
                    self.assertEqual(f.read(), antes)

    def test_modo_seco_no_guarda(self):
        for nombre, (malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                self.poner(malo)
                r = motor(nombre).run({"seco": True})
                self.assertTrue(r["avisos"])
                self.assertFalse(os.path.exists(os.path.join(comun.ESTADO, nombre + "_datos.json")))


class Reglas(Base):
    N = {"nombre": "Web", "repo": "", "dominio": DOM}

    def test_sitemap_limite_y_sin_lastmod(self):
        m = motor("sitemap_fechas")
        self.red.paginas[f"https://{DOM}/sitemap.xml"] = (200, sitemap("2026-11-25"))  # 14 días: vale
        self.assertEqual(m.run({"seco": True})["metrica"], 0)
        self.red.paginas[f"https://{DOM}/sitemap.xml"] = (200, sitemap("2026-11-24"))  # 15 días
        self.assertEqual(m.run({"seco": True})["metrica"], 1)
        self.red.paginas[f"https://{DOM}/sitemap.xml"] = (200, '<urlset><url><loc>https://web.com/</loc></url></urlset>')
        self.assertEqual(m.run({"seco": True})["metrica"], 0)
        self.red.paginas[f"https://{DOM}/sitemap.xml"] = (404, "")
        r = m.run({"seco": True})
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)

    def test_sitemap_indice(self):
        m = motor("sitemap_fechas")
        self.red.paginas[f"https://{DOM}/sitemap.xml"] = (200, "<sitemapindex><sitemap><loc>https://web.com/s1.xml</loc></sitemap></sitemapindex>")
        self.red.paginas[f"https://{DOM}/s1.xml"] = (200, sitemap("2026-01-01"))
        self.assertEqual(m.run({"seco": True})["metrica"], 1)
        self.red.paginas[f"https://{DOM}/s1.xml"] = (200, sitemap("2026-12-08"))
        self.assertEqual(m.run({"seco": True})["metrica"], 0)

    def test_enlaces_externos_reglas(self):
        a = motor("enlaces_externos").analizar
        self.red.cabeceras = {"https://muerta.com/": (410, {}), "https://bloquea.com/": (403, {}),
                              "https://robot.com/": (429, {}), "https://roto.com/": (500, {}),
                              "https://insta.com/": (404, {}), ("https://head405.com/", "HEAD"): (405, {}),
                              ("https://head405.com/", "GET"): (404, {}), "https://ok.com/": (200, {})}
        html = pag("".join(f'<a href="{u}">x</a>' for u in (
            "https://muerta.com/", "https://bloquea.com/", "https://robot.com/", "https://roto.com/", "https://ok.com/",
            "https://head405.com/", "https://web.com/interna", "/relativa", "mailto:a@b.com",
            "https://instagram.com/x", "https://www.facebook.com/x", "https://t.me/x", "https://x.com/y",
            "https://sinfin.com/${id}")))
        r = a(self.N, html)
        self.assertEqual(sorted(r), ["ext:https://head405.com/", "ext:https://muerta.com/"])

    def test_enlaces_externos_maximo_diez(self):
        a = motor("enlaces_externos").analizar
        self.red.cabeceras = {f"https://s{i}.com/": (404, {}) for i in range(15)}
        html = pag("".join(f'<a href="https://s{i}.com/">x</a>' for i in range(15)))
        self.assertEqual(len(a(self.N, html)), 10)

    def test_meta_descripcion_longitudes(self):
        a = motor("meta_descripcion").analizar
        mk = lambda t: pag("", f'<meta name="description" content="{t}">')  # noqa: E731
        self.assertTrue(a(self.N, mk("a" * 49)))
        self.assertEqual(a(self.N, mk("a" * 50)), {})
        self.assertEqual(a(self.N, mk("a" * 170)), {})
        self.assertTrue(a(self.N, mk("a" * 171)))
        self.assertTrue(a(self.N, pag()))
        self.assertEqual(a(self.N, pag("", "<script>var m=document.createElement('meta');m.name='description'</script>")), {})

    def test_h1(self):
        a = motor("h1_portada").analizar
        self.assertEqual(a(self.N, pag("<h1 class='x'>Hola <span>mundo</span></h1>")), {})
        self.assertTrue(a(self.N, pag("<h1> </h1><h2>Otro</h2>")))
        self.assertTrue(a(self.N, pag("<h2>Sin h1</h2>")))
        # h1 creado por un script en línea o propio: no se marca
        self.assertEqual(a(self.N, pag("<div id=app></div><script>app.innerHTML='<h1>Hola</h1>'</script>")), {})
        self.red.paginas[f"https://{DOM}/app.js"] = (200, "const t=document.createElement('h1')")
        self.assertEqual(a(self.N, pag('<script src="/app.js"></script>')), {})
        self.red.paginas[f"https://{DOM}/app.js"] = (200, "console.log(1)")
        self.assertTrue(a(self.N, pag('<script src="/app.js"></script>')))
        # script propio que no carga: ante la duda, no se marca
        self.assertEqual(a(self.N, pag('<script src="/roto.js"></script>')), {})

    def test_alt(self):
        a = motor("alt_imagenes").analizar
        self.assertEqual(a(self.N, pag("<p>sin imágenes</p>")), {})
        self.assertEqual(a(self.N, pag('<img src="a"><img src="b" alt="B">')), {})  # justo 50 %
        self.assertTrue(a(self.N, pag('<img src="a"><img src="b"><img src="c" alt="C">')))
        self.assertEqual(a(self.N, pag('<img src="a" alt=""><img src="b" alt="">')), {})
        muchas = "".join('<img src="x%d">' % i for i in range(80))
        self.assertIn("60", a(self.N, pag(muchas))["alt"])

    def test_noindex_cabecera_y_html(self):
        a = motor("noindex_portada").analizar
        self.red.cabeceras = {"https://web.com/": (200, {"x-robots-tag": "noindex"})}
        self.assertTrue(a(self.N, pag()))
        self.red.cabeceras = {"https://web.com/": (200, {"x-robots-tag": "all"})}
        self.assertEqual(a(self.N, pag()), {})
        self.red.cabeceras = {}
        self.assertEqual(a(self.N, pag("", '<meta name="robots" content="index,follow">')), {})
        self.assertEqual(a(self.N, pag("<!-- <meta name='robots' content='noindex'> -->")), {})
        self.assertEqual(a(self.N, pag("<script>x='<meta name=\"robots\" content=\"noindex\">'</script>")), {})
        self.assertTrue(a(self.N, pag("", '<META NAME="ROBOTS" CONTENT="NoIndex">')))

    def test_rss_reglas(self):
        a = motor("rss_valido").analizar
        atom = '<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>a</title></entry></feed>'
        self.red.paginas[f"https://{DOM}/feed.xml"] = (200, atom)
        self.assertEqual(a(self.N, pag("", '<link rel="alternate" type="application/atom+xml" href="/feed.xml">')), {})
        self.assertEqual(a(self.N, pag()), {})  # sin feed no se marca
        self.assertTrue(a(self.N, pag("", '<link rel="alternate" type="application/rss+xml" href="/otro.xml">')))  # 404
        self.red.paginas[f"https://{DOM}/otro.xml"] = (200, "<html>no es feed</html>")
        self.assertTrue(a(self.N, pag("", '<link rel="alternate" type="application/rss+xml" href="/otro.xml">')))
        self.red.paginas[f"https://{DOM}/otro.xml"] = (503, "")
        self.assertEqual(a(self.N, pag("", '<link rel="alternate" type="application/rss+xml" href="/otro.xml">')), {})
        self.assertEqual(a(self.N, pag("", '<link rel="stylesheet" href="/x.css"><link rel="alternate" hreflang="en" href="/en/">')), {})

    def test_telegram_solo_404(self):
        a = motor("enlaces_telegram").analizar
        for c, esperado in ((404, 1), (200, 0), (403, 0), (429, 0), (500, 0), (0, 0)):
            self.red.cabeceras = {"https://t.me/c": (c, {})}
            self.assertEqual(len(a(self.N, pag('<a href="https://t.me/c">t</a>'))), esperado, c)
        self.red.cabeceras = {f"https://t.me/c{i}": (404, {}) for i in range(8)}
        self.assertEqual(len(a(self.N, pag("".join(f'<a href="https://t.me/c{i}">t</a>' for i in range(8))))), 5)

    def test_suscripcion_en_script(self):
        a = motor("seccion_suscripcion").analizar
        self.assertEqual(a(self.N, pag("<script>document.write('Suscríbete')</script>")), {})
        self.assertEqual(a(self.N, pag("<h2>Newsletter</h2>")), {})
        self.assertEqual(a(self.N, pag("<p>Boletín semanal</p>")), {})
        self.assertTrue(a(self.N, pag("<p>Productos</p>")))
        self.red.paginas[f"https://{DOM}/app.js"] = (200, "render('Membresía')")
        self.assertEqual(a(self.N, pag('<script src="/app.js"></script>')), {})
        self.assertEqual(a(self.N, pag('<script src="/roto.js"></script>')), {})  # no carga: no se marca

    def test_asistente_rastros(self):
        a = motor("asistente_web").analizar
        for cuerpo in ("<button>Abrir chat</button>", "<div class='mi-chatbot'></div>", "<p>Tu asistente virtual</p>",
                       "<script>openChat()</script>", "<script>$('#chat-launcher')</script>", "<div class='chat_widget'></div>"):
            self.assertEqual(a(self.N, pag(cuerpo)), {}, cuerpo)
        self.assertTrue(a(self.N, pag("<p>Hablamos por correo</p>")))
        self.red.paginas[f"https://{DOM}/bot.js"] = (200, "window.assistant = {}")
        self.assertEqual(a(self.N, pag('<script src="/bot.js"></script>')), {})


class Carga(unittest.TestCase):
    def test_ejecutar_carga_todos(self):
        from motores import ejecutar
        mods, errores = ejecutar.cargar(CARPETA)
        self.assertEqual(errores, [])
        nombres = {m.NOMBRE for m in mods}
        for n in CASOS:
            self.assertIn(n, nombres)
        self.assertEqual(len(mods), len(nombres))


if __name__ == "__main__":
    unittest.main(verbosity=1)
