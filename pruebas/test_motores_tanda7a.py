"""Pruebas de la tanda 7a de motores (10 motores de marca e identidad de las webs) con red simulada.

Se ejecuta con: python3 pruebas/test_motores_tanda7a.py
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
from motores import comun, webs  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 15, 12, 0, tzinfo=dt.timezone.utc)
DOM = "mimarca.com"
NEGOCIOS = [{"nombre": "Mi Marca", "repo": "", "dominio": DOM},
            {"nombre": "Otra Cosa", "repo": "", "dominio": "otracosa.com"}]
N = NEGOCIOS[0]


def motor(nombre):
    spec = importlib.util.spec_from_file_location("t7a_" + nombre, os.path.join(CARPETA, "m_" + nombre + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Red:
    def __init__(self):
        self.paginas, self.caida = {}, False

    def http_json(self, url, cabeceras=None, datos=None, metodo=None, espera=30):
        if self.caida:
            return 0, "sin red"
        return self.paginas.get(url, (404, ""))


def pag(cuerpo="", cabeza="", titulo="Mi Marca | tienda"):
    return f'<html lang="es"><head><title>{titulo}</title>{cabeza}</head><body>{cuerpo}</body></html>'


LEGAL = '<a href="/aviso-legal.html">Aviso legal</a>'
LD = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"%s"}</script>'

# nombre: (malo, bueno); dict ruta -> html
CASOS = {
    "redes_enlazadas": (
        {"": pag('<a href="https://www.facebook.com/sharer/sharer.php?u=x">Compartir</a>')},
        {"": pag('<a href="https://www.instagram.com/mimarca">IG</a>')}),
    "redes_ajenas": (
        {"": pag('<a href="https://www.instagram.com/otracosa_oficial">IG</a>')},
        {"": pag('<a href="https://www.instagram.com/mimarca">IG</a>')}),
    "logo_presente": (
        {"": pag('<img src="/a.png" alt="foto">')},
        {"": pag('<img src="/img/logo.svg" alt="">')}),
    "marca_en_titulo": (
        {"": pag("<p>Hola</p>", titulo="Inicio")},
        {"": pag("<p>Hola</p>", titulo="MiMarca - tienda")}),
    "telegram_marca": (
        {"": pag('<a href="https://t.me/canal_raro">TG</a>')},
        {"": pag('<a href="https://t.me/mimarca_avisos">TG</a>')}),
    "schema_organizacion": (
        {"": pag("", LD % "Cosas Raras SL")},
        {"": pag("", LD % "Mi Marca")}),
    "pie_community16": (
        {"": pag(LEGAL), "aviso-legal.html": pag("<p>Texto legal de la web</p>")},
        {"": pag(LEGAL), "aviso-legal.html": pag("<p>Titular: Community16 LLC</p>")}),
    "direccion_legal": (
        {"": pag(LEGAL), "aviso-legal.html": pag("<p>Titular: Community16 LLC</p>")},
        {"": pag(LEGAL), "aviso-legal.html": pag("<p>500 4th St NW, Albuquerque, NM</p>")}),
    "selector_idioma": (
        {"": pag('<a href="/en/">English</a>'), "en/": pag("<p>Welcome</p>")},
        {"": pag('<a href="/en/">English</a>'), "en/": pag('<a href="/">Español</a>')}),
    "premium_viva": (
        {"": pag('<a href="/premium.html">Premium</a>')},
        {"": pag('<a href="/premium.html">Premium</a>'), "premium.html": pag("<p>Planes</p>")}),
}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        viejo = (comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, webs.negocios)
        self.addCleanup(self._restaurar, viejo)
        comun.ESTADO = self.tmp
        comun.RAIZ = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, comun.RAIZ, True)
        self.red = Red()
        comun.http_json = self.red.http_json
        comun.ahora = lambda: AHORA
        webs.negocios = lambda: [dict(x) for x in NEGOCIOS]

    @staticmethod
    def _restaurar(v):
        comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, webs.negocios = v

    def poner(self, caso):
        self.red.paginas = {f"https://{DOM}/{k}": (200, v) for k, v in caso.items()}


class Ciclo(Base):
    def test_web_buena_sin_aviso(self):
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
                self.assertEqual(r["metrica"], 1, r)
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

    def test_sin_datos_todavia(self):
        for nombre in CASOS:
            with self.subTest(motor=nombre):
                self.setUp()
                self.poner({"": pag(titulo="Mi Marca")})
                r = motor(nombre).run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertIn(r["metrica"], (0, 1))

    def test_modo_seco_no_guarda(self):
        for nombre, (malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                self.poner(malo)
                r = motor(nombre).run({"seco": True})
                self.assertTrue(r["avisos"])
                self.assertFalse(os.path.exists(os.path.join(comun.ESTADO, nombre + "_datos.json")))


class Reglas(Base):
    def test_redes_enlazadas_en_script_y_compartir(self):
        a = motor("redes_enlazadas").analizar
        self.assertEqual(a(N, pag("<script>var l='https://tiktok.com/@mimarca'</script>")), {})
        self.assertTrue(a(N, pag('<a href="https://x.com/intent/tweet?text=a">t</a><a href="https://t.me/mimarca">tg</a>')))
        self.red.paginas[f"https://{DOM}/app.js"] = (200, "const u='https://youtube.com/@mimarca'")
        self.assertEqual(a(N, pag('<script src="/app.js"></script>')), {})
        self.assertEqual(a(N, pag('<script src="/roto.js"></script>')), {})  # no carga: no se marca

    def test_redes_ajenas_reglas(self):
        a = motor("redes_ajenas").analizar
        self.assertEqual(a(N, pag('<a href="https://tiktok.com/@mimarca.oficial">x</a>')), {})
        self.assertEqual(a(N, pag('<a href="https://instagram.com/otro_mundo">x</a>')), {})
        r = a(N, pag('<a href="https://t.me/OtraCosa_bot">x</a>'))
        self.assertEqual(len(r), 1)
        self.assertIn("Urgente", list(r.values())[0])
        self.assertEqual(a(N, pag('<a href="https://facebook.com/sharer/sharer.php?u=otracosa">x</a>')), {})

    def test_logo_reglas(self):
        a = motor("logo_presente").analizar
        self.assertEqual(a(N, pag('<img src="/m/mimarca.png">')), {})
        self.assertEqual(a(N, pag('<svg class="site-logo"></svg>')), {})
        self.assertEqual(a(N, pag("<script>h.innerHTML='<img src=logo.png>'</script>")), {})
        self.assertTrue(a(N, pag('<img src="/x.png" alt="foto">')))
        self.assertEqual(a(N, pag('<script src="/roto.js"></script>')), {})

    def test_titulo_reglas(self):
        a = motor("marca_en_titulo").analizar
        self.assertEqual(a(N, pag(titulo="MI MARCA")), {})
        self.assertEqual(a(N, pag(titulo="Tienda mimarca")), {})
        self.assertTrue(a(N, pag(titulo="Otra tienda")))
        self.assertEqual(a(N, pag(titulo="", cuerpo="<script>document.title='x'</script>")), {})

    def test_telegram_reglas(self):
        a = motor("telegram_marca").analizar
        self.assertEqual(a(N, pag('<a href="https://t.me/share/url?url=x">c</a>')), {})
        self.assertEqual(a(N, pag('<a href="https://t.me/s/mimarca_news">c</a>')), {})
        self.assertEqual(a(N, pag('<a href="https://t.me/+AbCdEf">c</a>')), {})
        self.assertEqual(len(a(N, pag('<a href="https://t.me/zzzcanal">c</a>'))), 1)

    def test_schema_reglas(self):
        a = motor("schema_organizacion").analizar
        self.assertEqual(a(N, pag("")), {})
        self.assertEqual(a(N, pag("", LD % "Community16 LLC")), {})
        self.assertEqual(a(N, pag("", '<script type="application/ld+json">{roto</script>')), {})
        graf = '<script type="application/ld+json">{"@graph":[{"@type":"WebSite","name":"Mi Marca"},{"@type":"Organization","name":"Cosas"}]}</script>'
        self.assertEqual(a(N, pag("", graf)), {})
        self.assertTrue(a(N, pag("", LD % "Algo Distinto")))

    def test_community16_en_portada_o_script(self):
        a = motor("pie_community16").analizar
        self.assertEqual(a(N, pag("<footer>© Community16 LLC</footer>")), {})
        self.assertEqual(a(N, pag("<script>f.innerHTML='Community 16'</script>")), {})
        self.assertTrue(a(N, pag("<p>Nada</p>")))  # sin enlaces legales y sin mención
        self.assertEqual(a(N, pag(LEGAL)), {})  # el aviso legal no carga: no se marca

    def test_direccion_reglas(self):
        a = motor("direccion_legal").analizar
        self.assertEqual(a(N, pag("<p>500 4th St NW</p>")), {})
        self.assertEqual(a(N, pag("<p>Albuquerque</p>")), {})
        self.assertTrue(a(N, pag("<p>Nada</p>")))
        self.red.paginas[f"https://{DOM}/privacidad.html"] = (200, pag("<p>Albuquerque, NM</p>"))
        self.assertEqual(a(N, pag('<a href="/privacidad.html">Privacidad</a>')), {})

    def test_selector_reglas(self):
        a = motor("selector_idioma").analizar
        self.assertEqual(a(N, pag()), {})  # sin /en/ no se marca
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag('<link rel="alternate" hreflang="es" href="/">'))
        self.assertEqual(a(N, pag('<a href="/en/">EN</a>')), {})
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag('<a href="../">ES</a>'))
        self.assertEqual(a(N, pag('<a href="/en/">EN</a>')), {})
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag('<a href="/es/">x</a>'))
        self.assertEqual(a(N, pag('<a href="/en/">EN</a>')), {})
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag("<script>go('/es/')</script>"))
        self.assertEqual(a(N, pag('<a href="/en/">EN</a>')), {})
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag("<p>solo ingles</p>"))
        self.assertTrue(a(N, pag('<a href="/en/">EN</a>')))
        del self.red.paginas[f"https://{DOM}/en/"]  # /en/ no carga: no se marca
        self.assertEqual(a(N, pag('<a href="/en/">EN</a>')), {})

    def test_premium_reglas(self):
        a = motor("premium_viva").analizar
        for c, esperado in ((404, 1), (200, 0), (403, 0), (500, 0), (0, 0)):
            self.red.paginas = {f"https://{DOM}/planes": (c, "")}
            self.assertEqual(len(a(N, pag('<a href="/planes">Planes</a>'))), esperado, c)
        self.red.paginas = {}
        self.assertEqual(a(N, pag('<a href="https://otra.com/premium">P</a><a href="#premium">P</a>')), {})
        self.assertEqual(len(a(N, pag('<a href="/zona">Hazte Premium</a>'))), 1)
        # href=\"/premium.html\" dentro de un texto de JavaScript: no es un enlace de la página
        self.red.paginas = {}
        self.assertEqual(a(N, pag('<script>var t={x:"<a href=\\"/premium.html\\">Premium</a>"};</script>')), {})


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
