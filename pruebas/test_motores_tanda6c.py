"""Pruebas de la tanda 6c de motores (10 motores de portada y sitemap) con red y archivos simulados.

Se ejecuta con: python3 pruebas/test_motores_tanda6c.py
No hace ninguna petición de verdad: todo pasa por una red falsa.
"""
import datetime as dt
import importlib.util
import os
import shutil
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, util_t3, webs  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 10, 12, 0, tzinfo=dt.timezone.utc)
DOM = "web.com"
NUEVOS = ("sitemap_urls_vivas", "titulo_longitud", "og_completo",
          "imagenes_sin_dimensiones", "imagenes_sin_lazy", "icono_apple", "ingles_real_en", "scripts_bloqueantes", "html_basico", "correo_contacto_marca")


def motor(nombre):
    spec = importlib.util.spec_from_file_location("t6c_" + nombre, os.path.join(CARPETA, "m_" + nombre + ".py"))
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


def pag(cuerpo="", cabeza="", titulo="Portada de prueba larga"):
    return (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>{titulo}</title>{cabeza}</head>'
            f'<body>{cuerpo}</body></html>')


OG = "".join(f'<meta property="og:{k}" content="x">' for k in ("title", "description", "url", "type"))
ES_TXT = "la casa de el sol que y en los para " * 25
EN_TXT = "the cat and the dog to play for you of " * 25
LOCS = lambda *u: "<urlset>" + "".join(f"<url><loc>{x}</loc></url>" for x in u) + "</urlset>"  # noqa: E731
EXT = lambda n, extra="": "".join(f'<script src="https://cdn{i}.otro.com/a.js"{extra}></script>' for i in range(n))  # noqa: E731
IMG = lambda n, extra="": "".join(f'<img src="/i{i}.png"{extra}>' for i in range(n))  # noqa: E731
CORREO = "community16jalda@gmail.com"

# nombre: (malo, bueno); dict ruta -> html y opcional "cabs" -> {url: (codigo, {})}
CASOS = {
    "sitemap_urls_vivas": (
        {"": pag(), "sitemap.xml": LOCS("https://web.com/", "https://web.com/viva", "https://web.com/muerta"),
         "cabs": {"https://web.com/": (200, {}), "https://web.com/viva": (200, {}), "https://web.com/muerta": (404, {})}},
        {"": pag(), "sitemap.xml": LOCS("https://web.com/", "https://web.com/viva", "https://web.com/muerta"),
         "cabs": {"https://web.com/": (200, {}), "https://web.com/viva": (200, {}), "https://web.com/muerta": (200, {})}}),
    "titulo_longitud": (
        {"": pag(titulo="T" * 85)},
        {"": pag(titulo="T" * 40)}),
    "og_completo": (
        {"": pag(cabeza='<meta property="og:title" content="x">')},
        {"": pag(cabeza=OG)}),
    "imagenes_sin_dimensiones": (
        {"": pag(IMG(6))},
        {"": pag(IMG(6, ' width="10" height="10"'))}),
    "imagenes_sin_lazy": (
        {"": pag(IMG(14))},
        {"": pag(IMG(14, ' loading="lazy"'))}),
    "icono_apple": (
        {"": pag()},
        {"": pag(cabeza='<link rel="apple-touch-icon" href="/a.png">')}),
    "ingles_real_en": (
        {"": pag('<a href="/en/">English</a>'), "en/": pag(f"<p>{ES_TXT}</p>")},
        {"": pag('<a href="/en/">English</a>'), "en/": pag(f"<p>{EN_TXT}</p>")}),
    "scripts_bloqueantes": (
        {"": pag(cabeza=EXT(9))},
        {"": pag(cabeza=EXT(9, " defer"))}),
    "html_basico": (
        {"": "<html><head><title>Portada de prueba larga</title></head><body>Hola</body></html>",
         "cabs": {"https://web.com/": (200, {"content-type": "text/html"})}},
        {"": pag()}),
    "correo_contacto_marca": (
        {"": pag('<a href="/aviso-legal.html">Aviso legal</a>'), "aviso-legal.html": pag(f"<p>Escríbenos a {CORREO}</p>")},
        {"": pag('<a href="/aviso-legal.html">Aviso legal</a>'), "aviso-legal.html": pag("<p>Escríbenos a hola@web.com</p>")}),
}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.raiz = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.addCleanup(shutil.rmtree, self.raiz, True)
        viejo = (comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios)
        self.addCleanup(self._restaurar, viejo)
        comun.ESTADO, comun.RAIZ = self.tmp, self.raiz
        self.red = Red()
        comun.http_json = self.red.http_json
        util_t3.cabs = self.red.cabs
        comun.ahora = lambda: AHORA
        webs.negocios = lambda: [{"nombre": "Web", "repo": "", "dominio": DOM}]

    @staticmethod
    def _restaurar(v):
        comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios = v

    def poner(self, caso):
        self.red.paginas, self.red.cabeceras = {}, {}
        for k, v in caso.items():
            if k == "cabs":
                self.red.cabeceras = dict(v)
            else:
                self.red.paginas[f"https://{DOM}/{k}"] = (200, v)

    def memoria(self, nombre):
        ruta = os.path.join(self.tmp, nombre + "_datos.json")
        if not os.path.exists(ruta):
            return None
        with open(ruta, encoding="utf-8") as f:
            return f.read()


class Ciclo(Base):
    def test_contrato(self):
        for nombre in NUEVOS:
            m = motor(nombre)
            self.assertEqual(m.NOMBRE, nombre)
            self.assertTrue(m.FUNCION and m.METRICA and callable(m.run))
            self.assertEqual(m.CADA_HORAS, 24)

    def test_web_buena_sin_fallo(self):
        for nombre, (_, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                self.poner(bueno)
                r = motor(nombre).run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertEqual(r["metrica"], 0, r)
                self.assertEqual(r["avisos"], [], r)

    def test_web_mala_avisa_una_vez_y_avisa_arreglo(self):
        for nombre, (malo, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                m = motor(nombre)
                self.poner(malo)
                r = m.run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertGreaterEqual(r["metrica"], 1, r)
                self.assertTrue(r["avisos"], "debe avisar de lo nuevo")
                self.assertIn(DOM, r["detalle"])
                self.assertLessEqual(len(r["detalle"]), 400)
                self.assertEqual(m.run({"seco": False})["avisos"], [], "no debe repetir")
                self.poner(bueno)
                r3 = m.run({"seco": False})
                self.assertEqual(r3["metrica"], 0)
                self.assertTrue(any("Arreglado" in a for a in r3["avisos"]), r3)
                self.assertEqual(m.run({"seco": False})["avisos"], [])

    def test_red_caida_no_toca_memoria(self):
        for nombre, (malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                m = motor(nombre)
                self.poner(malo)
                m.run({"seco": False})
                antes = self.memoria(nombre)
                self.assertIsNotNone(antes)
                self.red.caida = True
                r = m.run({"seco": False})
                self.red.caida = False
                self.assertFalse(r["ok"], r)
                self.assertEqual(r["avisos"], [])
                self.assertTrue(r["detalle"])
                self.assertLessEqual(len(r["detalle"]), 400)
                self.assertEqual(self.memoria(nombre), antes)

    def test_modo_seco_no_guarda(self):
        for nombre, (malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                self.poner(malo)
                r = motor(nombre).run({"seco": True})
                self.assertTrue(r["avisos"])
                self.assertIsNone(self.memoria(nombre))

    def test_sin_datos_todavia(self):
        """La web carga pero no hay sitemap, robots, /en/ ni páginas legales: ok y métrica 0."""
        self.poner({"": pag()})
        for nombre in ("sitemap_urls_vivas", "ingles_real_en", "correo_contacto_marca"):
            with self.subTest(motor=nombre):
                r = motor(nombre).run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertEqual(r["metrica"], 0)
                self.assertEqual(r["avisos"], [])


class Reglas(Base):
    N = {"nombre": "Web", "repo": "", "dominio": DOM}

    def test_sitemap_urls_reglas(self):
        a = motor("sitemap_urls_vivas")
        urls = [f"https://web.com/p{i}" for i in range(12)]
        self.assertEqual(a.elegir(urls), urls[:5] + urls[-3:])
        self.assertEqual(a.elegir(urls[:6]), urls[:6])
        for c, esperado in ((404, 1), (410, 1), (200, 0), (0, 0), (403, 0), (429, 0), (500, 0), (503, 0)):
            self.red.paginas = {f"https://{DOM}/sitemap.xml": (200, LOCS("https://web.com/x"))}
            self.red.cabeceras = {"https://web.com/x": (c, {})}
            r = a.run({"seco": True})
            self.assertEqual(r["metrica"], esperado, c)
        # HEAD dice 404 pero GET responde bien: no se marca
        self.red.cabeceras = {("https://web.com/x", "HEAD"): (404, {}), ("https://web.com/x", "GET"): (200, {})}
        self.assertEqual(a.run({"seco": True})["metrica"], 0)

    def test_sitemap_urls_ajenas_e_indice(self):
        a = motor("sitemap_urls_vivas")
        self.red.paginas = {f"https://{DOM}/sitemap.xml": (200, LOCS("https://otra.com/x", "https://web.com/&amp;ok"))}
        self.red.cabeceras = {"https://otra.com/x": (404, {}), "https://web.com/&ok": (200, {})}
        self.assertEqual(a.run({"seco": True})["metrica"], 0)
        self.red.paginas = {f"https://{DOM}/sitemap.xml": (200, "<sitemapindex><sitemap><loc>https://web.com/s1.xml</loc></sitemap></sitemapindex>"),
                            f"https://{DOM}/s1.xml": (200, LOCS("https://web.com/muerta"))}
        self.red.cabeceras = {"https://web.com/muerta": (410, {})}
        self.assertEqual(a.run({"seco": True})["metrica"], 1)
        self.red.paginas = {f"https://{DOM}/sitemap.xml": (404, "")}
        r = a.run({"seco": True})
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)

    def test_titulo_limites(self):
        a = motor("titulo_longitud").analizar
        for largo, esperado in ((9, True), (10, False), (70, False), (71, True)):
            self.assertEqual(bool(a(self.N, pag(titulo="a" * largo))), esperado, largo)
        self.assertEqual(a(self.N, "<html><head></head><body></body></html>"), {})  # sin title lo hace otro motor
        self.assertEqual(a(self.N, pag(titulo="${titulo}")), {})
        self.assertEqual(a(self.N, pag(titulo="  Una   portada \n con espacios raros  ")), {})

    def test_og_reglas(self):
        a = motor("og_completo").analizar
        self.assertEqual(a(self.N, pag(cabeza=OG)), {})
        r = a(self.N, pag(cabeza='<meta property="og:title" content="x"><meta name="og:type" content="website">'))
        self.assertIn("og:description", r["og_completo"])
        self.assertIn("og:url", r["og_completo"])
        self.assertNotIn("og:type", r["og_completo"])
        self.assertTrue(a(self.N, pag(cabeza=OG.replace('content="x"', 'content=""', 1))))
        # lo crea un script: no se marca
        self.assertEqual(a(self.N, pag(cabeza="<script>['og:title','og:description','og:url','og:type'].forEach(add)</script>")), {})

    def test_dimensiones_reglas(self):
        a = motor("imagenes_sin_dimensiones").analizar
        self.assertEqual(a(self.N, pag(IMG(4))), {})  # muy pocas imágenes
        self.assertTrue(a(self.N, pag(IMG(5))))
        self.assertEqual(a(self.N, pag(IMG(10, ' style="width:10px;height:5px"'))), {})
        self.assertTrue(a(self.N, pag(IMG(10, ' style="max-width:10px;line-height:5px"'))))
        self.assertTrue(a(self.N, pag(IMG(10, ' width="10"'))))
        self.assertEqual(a(self.N, pag('<img src="data:image/png;base64,AA">' * 20)), {})
        self.assertEqual(a(self.N, pag('<img src="/p.png" width="1" height="1">' * 20)), {})
        con = IMG(4, ' width="9" height="9"') + IMG(6)  # 6 de 10 sin tamaño: justo 60 %, no se marca
        self.assertEqual(a(self.N, pag(con)), {})
        self.assertTrue(a(self.N, pag(IMG(4, ' width="9" height="9"') + IMG(7))))

    def test_lazy_reglas(self):
        a = motor("imagenes_sin_lazy").analizar
        self.assertEqual(a(self.N, pag(IMG(12))), {})  # no más de 12
        self.assertTrue(a(self.N, pag(IMG(13))))
        self.assertEqual(a(self.N, pag(IMG(3) + IMG(10, ' loading="lazy"'))), {})  # las 3 primeras no cuentan
        self.assertEqual(a(self.N, pag(IMG(14, ' data-src="/x.png"'))), {})
        self.assertEqual(a(self.N, pag(IMG(14, ' class="lazyload"'))), {})
        self.assertEqual(a(self.N, pag(IMG(3) + IMG(8) + IMG(3, ' loading="lazy"'))), {})  # 3 de 14 >= 25 %
        self.assertTrue(a(self.N, pag(IMG(3) + IMG(11) + IMG(2, ' loading="lazy"'))))  # 2 de 13

    def test_apple_reglas(self):
        a = motor("icono_apple").analizar
        self.assertEqual(a(self.N, pag(cabeza='<link rel="apple-touch-icon-precomposed" href="/a.png">')), {})
        self.assertTrue(a(self.N, pag(cabeza='<link rel="icon" href="/f.ico">')))
        self.assertEqual(a(self.N, pag(cabeza="<script>l.rel='apple-touch-icon'</script>")), {})

    def test_ingles_reglas(self):
        a = motor("ingles_real_en")
        enlace = '<a href="/en/">English</a>'
        self.red.paginas = {f"https://{DOM}/": (200, pag(enlace))}
        # español claro pero con pocas palabras: no se marca
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag("la casa de el sol que y en los para " * 10))
        self.assertEqual(a.run({"seco": True})["metrica"], 0)
        # mucho texto español: se marca
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag(ES_TXT))
        self.assertEqual(a.run({"seco": True})["metrica"], 1)
        # mezcla pareja: no se marca
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag(ES_TXT + EN_TXT))
        self.assertEqual(a.run({"seco": True})["metrica"], 0)
        # el español dentro de un script no cuenta
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag(f"<p>{EN_TXT}</p><script>var t='{ES_TXT}'</script>"))
        self.assertEqual(a.run({"seco": True})["metrica"], 0)
        # /en/ no carga o la portada no la enlaza: no se marca
        self.red.paginas[f"https://{DOM}/en/"] = (500, "")
        self.assertEqual(a.run({"seco": True})["metrica"], 0)
        self.red.paginas = {f"https://{DOM}/": (200, pag()), f"https://{DOM}/en/": (200, pag(ES_TXT))}
        self.assertEqual(a.run({"seco": True})["metrica"], 0)

    def test_scripts_reglas(self):
        a = motor("scripts_bloqueantes").analizar
        self.assertEqual(a(self.N, pag(cabeza=EXT(8))), {})
        self.assertTrue(a(self.N, pag(cabeza=EXT(9))))
        self.assertEqual(a(self.N, pag(cabeza=EXT(9, " async"))), {})
        self.assertEqual(a(self.N, pag(cabeza=EXT(9, ' type="module"'))), {})
        self.assertTrue(a(self.N, pag(cabeza=EXT(9, ' data-nombre="defer"'))))  # 'defer' dentro de un valor no cuenta
        self.assertEqual(a(self.N, pag(cuerpo=EXT(20))), {})  # en el body no frenan la carga
        self.assertEqual(a(self.N, pag(cabeza="".join('<script src="/s%d.js"></script>' % i for i in range(12)))), {})
        self.assertEqual(a(self.N, pag(cabeza="<!--" + EXT(12) + "-->")), {})
        self.assertTrue(a(self.N, pag(cabeza="".join('<script src="//cdn.otro.com/s%d.js"></script>' % i for i in range(9)))))
        self.assertEqual(a(self.N, pag(cabeza="".join('<script src="https://www.web.com/s%d.js"></script>' % i for i in range(12)))), {})

    def test_html_basico_reglas(self):
        a = motor("html_basico").analizar
        self.assertEqual(a(self.N, pag()), {})
        self.assertEqual(a(self.N, "<!doctype HTML><html><head><META charset=utf-8></head></html>"), {})
        self.assertEqual(a(self.N, "﻿<!-- hola -->\n<!DOCTYPE html><html><head><meta http-equiv='Content-Type' content='text/html; charset=utf-8'></head></html>"), {})
        sin = "<!DOCTYPE html><html><head><title>x</title></head></html>"
        self.red.cabeceras = {"https://web.com/": (200, {"content-type": "text/html; charset=utf-8"})}
        self.assertEqual(a(self.N, sin), {})  # el servidor declara la codificación
        self.red.cabeceras = {"https://web.com/": (200, {"content-type": "text/html"})}
        self.assertEqual(list(a(self.N, sin)), ["charset"])
        self.red.cabeceras = {"https://web.com/": (0, {})}
        self.assertEqual(a(self.N, sin), {})  # no se pudo comprobar: no se marca
        self.assertEqual(list(a(self.N, "<html><head><meta charset='utf-8'></head></html>")), ["doctype"])

    def test_correo_reglas(self):
        a = motor("correo_contacto_marca")
        self.red.paginas = {f"https://{DOM}/": (200, pag(f"<script>var c='{CORREO.upper()}'</script>"))}
        r = a.run({"seco": True})
        self.assertEqual(r["metrica"], 1)
        self.assertIn("la portada", r["avisos"][0])
        self.red.paginas = {f"https://{DOM}/": (200, pag('<a href="/contacto.html">Contacto</a><a href="/otra.html">Otra</a><a href="https://ajena.com/legal">Legal</a>')),
                            f"https://{DOM}/contacto.html": (200, pag("Escribe a " + CORREO)),
                            f"https://{DOM}/otra.html": (200, pag(CORREO)),
                            "https://ajena.com/legal": (200, CORREO)}
        r = a.run({"seco": True})
        self.assertEqual(r["metrica"], 1)
        self.assertIn("/contacto.html", r["avisos"][0])
        self.assertNotIn("/otra.html", r["avisos"][0])  # solo páginas de contacto o legales
        self.assertNotIn("ajena.com", r["avisos"][0])  # solo páginas propias
        # correo escrito con entidad HTML
        self.red.paginas = {f"https://{DOM}/": (200, pag("<p>community16jalda&#64;gmail.com</p>"))}
        self.assertEqual(a.run({"seco": True})["metrica"], 1)
        # correo de la marca: nada
        self.red.paginas = {f"https://{DOM}/": (200, pag("<p>hola@web.com</p>"))}
        self.assertEqual(a.run({"seco": True})["metrica"], 0)

    def test_detalle_siempre_corto(self):
        m = motor("sitemap_urls_vivas")
        webs.negocios = lambda: [{"nombre": f"W{i}", "repo": "", "dominio": f"w{i}.com"} for i in range(17)]
        for i in range(17):
            u = [f"https://w{i}.com/pagina-muy-larga-numero-{j}-con-nombre-largo" for j in range(8)]
            self.red.paginas[f"https://w{i}.com/sitemap.xml"] = (200, LOCS(*u))
            for x in u:
                self.red.cabeceras[x] = (404, {})
        r = m.run({"seco": True})
        self.assertTrue(r["ok"])
        self.assertLessEqual(len(r["detalle"]), 400)
        self.assertLessEqual(len(r["avisos"]), 9)


class Carga(unittest.TestCase):
    def test_ejecutar_carga_todos(self):
        from motores import ejecutar
        mods, errores = ejecutar.cargar(CARPETA)
        self.assertEqual(errores, [])
        nombres = {m.NOMBRE for m in mods}
        for n in NUEVOS:
            self.assertIn(n, nombres)
        self.assertEqual(len(mods), len(nombres))


if __name__ == "__main__":
    unittest.main(verbosity=1)
