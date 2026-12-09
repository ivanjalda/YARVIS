"""Pruebas de la tanda 4b de motores (10 motores de portada) con red y archivos simulados.

Se ejecuta con: python3 pruebas/test_motores_tanda4b.py
No hace ninguna petición de verdad: todo pasa por una red falsa.
"""
import datetime as dt
import importlib.util
import json
import os
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, util_t3, webs  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 9, 12, 0, tzinfo=dt.timezone.utc)
ANO = AHORA.year
DOM = "web.com"


def motor(nombre):
    spec = importlib.util.spec_from_file_location("t4b_" + nombre, os.path.join(CARPETA, "m_" + nombre + ".py"))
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
        c, cab = self.cabeceras.get(url, (404, {}))
        return c, cab, 0


def pag(cuerpo="", cabeza="", lang="es", titulo="Portada de prueba larga"):
    return f'<html lang="{lang}"><head><title>{titulo}</title>{cabeza}</head><body>{cuerpo}</body></html>' if lang else \
        f"<html><head><title>{titulo}</title>{cabeza}</head><body>{cuerpo}</body></html>"


HL_BUENO = '<link rel="alternate" hreflang="es" href="https://web.com/"><link rel="alternate" hreflang="en" href="https://web.com/en/">'
ENLACE_EN = '<a href="/en/">English</a>'
JS_ANA = '<script async src="https://www.googletagmanager.com/gtag/js?id=G-1"></script>'
VIEW = '<meta name="viewport" content="width=device-width, initial-scale=1">'


def jsonld(t):
    return f'<script type="application/ld+json">{t}</script>'


# nombre: (malo, bueno); cada uno es dict ruta -> html (o (codigo, html)) y opcional "cabs" -> {url: (codigo, {})}
CASOS = {
    "hreflang": (
        {"": pag(ENLACE_EN, HL_BUENO), "en/": pag("", "", "en")},
        {"": pag(ENLACE_EN, HL_BUENO), "en/": pag("", HL_BUENO, "en")}),
    "titulos_duplicados": (
        {"": pag(ENLACE_EN, titulo="Mi tienda de zapatos"), "en/": pag("", titulo="mi tienda de zapatos", lang="en")},
        {"": pag(ENLACE_EN, titulo="Mi tienda de zapatos"), "en/": pag("", titulo="My shoe store", lang="en")}),
    "og_imagen": (
        {"": pag("", '<meta property="og:image" content="https://web.com/og.png">'), "cabs": {"https://web.com/og.png": (404, {})}},
        {"": pag("", '<meta property="og:image" content="https://web.com/og.png">'), "cabs": {"https://web.com/og.png": (200, {})}}),
    "datos_estructurados": (
        {"": pag("", jsonld("{esto no es json")), },
        {"": pag("", jsonld('{"@type": "Organization", "name": "Web"}'))}),
    "peso_portada": (
        {"": pag("<p>" + "a" * 520000 + "</p>")},
        {"": pag("<p>corta</p>")}),
    "textos_de_relleno": (
        {"": pag("<p>Precio: [precio] Lorem ipsum dolor</p>")},
        {"": pag("<p>Todo para tu casa</p><script>var x = undefined; // TODO</script>")}),
    "ano_copyright": (
        {"": pag(f"<footer>© {ANO - 3} Web</footer>")},
        {"": pag(f"<footer>© 2019-{ANO} Web</footer>")}),
    "consentimiento_analitica": (
        {"": pag(f"<p>Hola</p>", JS_ANA)},
        {"": pag(f'<div id="cookie-banner">Aceptar cookies</div>', JS_ANA)}),
    "lang_html": (
        {"": pag("<p>Hola</p>", lang="")},
        {"": pag("<p>Hola</p>")}),
    "viewport_movil": (
        {"": pag("<p>Hola</p>")},
        {"": pag("<p>Hola</p>", VIEW)}),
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
        self.red.paginas = {}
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
                self.assertIn(DOM, r["detalle"], "el detalle dice qué web falla")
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

    def test_relleno(self):
        a = motor("textos_de_relleno").analizar
        self.assertTrue(a(self.N, pag("<p>TODO: poner texto</p>")))
        self.assertTrue(a(self.N, pag("<p>Hola {{nombre}}</p>")))
        self.assertTrue(a(self.N, pag("<p>Total: null€</p>")))
        self.assertTrue(a(self.N, pag("<p>Valor NaN y undefined</p>")))
        self.assertEqual(a(self.N, pag("<p>Todo lo que necesitas, todo el día. Un nullable.</p>")), {})
        self.assertEqual(a(self.N, pag("<script>x = {{a:1}}; // FIXME XXX</script><style>/*TODO*/</style>")), {})

    def test_copyright(self):
        a = motor("ano_copyright").analizar
        self.assertTrue(a(self.N, pag(f"<footer>Copyright {ANO - 2}</footer>")))
        self.assertTrue(a(self.N, pag(f"<footer>© 2020-{ANO - 2} Web</footer>")))
        self.assertEqual(a(self.N, pag(f"<footer>© {ANO - 1} Web</footer>")), {})
        self.assertEqual(a(self.N, pag(f"<footer>&copy; 2015-{ANO} Web</footer>")), {})
        self.assertEqual(a(self.N, pag("<footer>Sin año</footer>")), {})
        self.assertEqual(a(self.N, pag(f"<p>© {ANO - 5} en el cuerpo</p>")), {})

    def test_analitica(self):
        a = motor("consentimiento_analitica").analizar
        self.assertEqual(a(self.N, pag("<p>Hola</p>")), {})
        self.assertTrue(a(self.N, pag("", '<script defer src="https://plausible.io/js/script.js"></script>')))
        self.assertTrue(a(self.N, pag("", "<script>fbq('init','1')</script>")))
        self.assertEqual(a(self.N, pag("", "<script>gtag('consent','default',{})</script>" + JS_ANA)), {})
        # el consentimiento puede vivir en un script propio
        self.red.paginas[f"https://{DOM}/js/banner.js"] = (200, "mostrarAvisoCookies()")
        self.assertEqual(a(self.N, pag("", JS_ANA + '<script src="/js/banner.js"></script>')), {})
        self.red.paginas[f"https://{DOM}/js/otro.js"] = (200, "console.log(1)")
        self.assertTrue(a(self.N, pag("", JS_ANA + '<script src="/js/otro.js"></script>')))
        # script propio que no carga: ante la duda, no se marca
        self.assertEqual(a(self.N, pag("", JS_ANA + '<script src="/js/roto.js"></script>')), {})

    def test_viewport(self):
        a = motor("viewport_movil").analizar
        self.assertEqual(a(self.N, pag("", '<meta name="viewport" content="width = device-width,initial-scale=1">')), {})
        self.assertTrue(a(self.N, pag("", '<meta name="viewport" content="width=1024">')))
        self.assertTrue(a(self.N, pag()))

    def test_lang_html_en(self):
        m = motor("lang_html")
        self.red.paginas[f"https://{DOM}/"] = (200, pag(ENLACE_EN))
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag("", lang="es"))
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 1)
        self.red.paginas[f"https://{DOM}/en/"] = (200, pag("", lang="en-US"))
        self.assertEqual(m.run({"seco": False})["metrica"], 0)
        # sin enlace a /en/ no se mira /en/
        self.red.paginas[f"https://{DOM}/"] = (200, pag("<p>Hola</p>", lang="es-ES"))
        self.assertEqual(motor("lang_html").run({"seco": True})["metrica"], 0)

    def test_hreflang_y_titulos_sin_en(self):
        self.red.paginas[f"https://{DOM}/"] = (200, pag("<p>Sin versión inglesa</p>"))
        self.assertEqual(motor("hreflang").run({"seco": True})["metrica"], 0)
        self.assertEqual(motor("titulos_duplicados").run({"seco": True})["metrica"], 0)
        # enlace a /en/ que no carga: no se marca
        self.red.paginas[f"https://{DOM}/"] = (200, pag(ENLACE_EN))
        self.assertEqual(motor("hreflang").run({"seco": True})["metrica"], 0)

    def test_og_imagen_relativa_y_bloqueo(self):
        m = motor("og_imagen")
        self.red.paginas[f"https://{DOM}/"] = (200, pag("", '<meta property="og:image" content="/img/og.png">'))
        self.red.cabeceras = {f"https://{DOM}/img/og.png": (301, {})}
        self.assertEqual(m.run({"seco": True})["metrica"], 0)
        self.red.cabeceras = {f"https://{DOM}/img/og.png": (403, {})}
        self.assertEqual(m.run({"seco": True})["metrica"], 0)
        self.red.cabeceras = {}
        self.assertEqual(m.run({"seco": True})["metrica"], 1)
        self.red.paginas[f"https://{DOM}/"] = (200, pag())
        self.assertEqual(m.run({"seco": True})["metrica"], 0)

    def test_peso_limite(self):
        a = motor("peso_portada").analizar
        self.assertEqual(a(self.N, "x" * (500 * 1024)), {})
        self.assertTrue(a(self.N, "x" * (500 * 1024 + 1)))


class Carga(unittest.TestCase):
    def test_ejecutar_carga_todos(self):
        from motores import ejecutar
        mods, errores = ejecutar.cargar(CARPETA)
        self.assertEqual(errores, [])
        nombres = {m.NOMBRE for m in mods}
        for n in CASOS:
            self.assertIn(n, nombres)
            self.assertTrue(os.path.exists(os.path.join(CARPETA, f"m_{n}.py")))


if __name__ == "__main__":
    unittest.main()
