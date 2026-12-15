"""Pruebas de la tanda 7b de motores (10 motores de rendimiento de webs) con red simulada.

Se ejecuta con: python3 pruebas/test_motores_tanda7b.py
No hace ninguna petición de verdad.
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
B = f"https://{DOM}/"


def motor(nombre):
    spec = importlib.util.spec_from_file_location("t7b_" + nombre, os.path.join(CARPETA, "m_" + nombre + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Red:
    def __init__(self):
        self.paginas, self.cabeceras, self.caida, self.reloj, self.coste = {}, {}, False, 0.0, {}

    def http_json(self, url, cabeceras=None, datos=None, metodo=None, espera=30):
        if self.caida:
            return 0, "sin red"
        self.reloj += self.coste.get(url, 0.0)
        return self.paginas.get(url, (404, ""))

    def cabs(self, url, metodo="HEAD", espera=15, leer=0):
        if self.caida:
            return 0, {}, 0
        c, cab = self.cabeceras.get((url, metodo), self.cabeceras.get(url, (404, {})))
        return c, cab, 0


def pag(cuerpo="", cabeza="", relleno=0):
    return f'<html lang="es"><head><title>Portada de prueba larga</title>{cabeza}</head><body>{cuerpo}<!-- {"x" * relleno} --></body></html>'


TEXTO = "<p>" + "Texto de la web con contenido útil para los clientes. " * 6 + "</p>"
EN = '<a href="/en/">English</a>'
GZ = (200, {"content-type": "text/html", "content-encoding": "gzip"})
SINGZ = (200, {"content-type": "text/html"})
IMG = lambda ext, k=12: "".join(f'<img src="/i{i}.{ext}" alt="a">' for i in range(k))  # noqa: E731
FUENTES = lambda k: '<link href="https://fonts.googleapis.com/css2?' + "&amp;".join(f"family=Fuente{i}:wght@400" for i in range(k)) + '" rel="stylesheet">'  # noqa: E731

# nombre: (malo, bueno); dict ruta -> html; "cabs" -> cabeceras; "coste" -> segundos por url
CASOS = {
    "compresion": (
        {"": pag(TEXTO, relleno=4000), "cabs": {B: SINGZ}},
        {"": pag(TEXTO, relleno=4000), "cabs": {B: GZ}}),
    "tamano_css_js": (
        {"": pag("", '<link rel="stylesheet" href="/a.css"><script src="/a.js"></script>'), "a.css": "c" * 1000000, "a.js": "j" * 700000},
        {"": pag("", '<link rel="stylesheet" href="/a.css"><script src="/a.js"></script>'), "a.css": "c" * 1000, "a.js": "j" * 7000}),
    "numero_recursos": (
        {"": pag(IMG("png", 140) + "".join(f'<script src="/s{i}.js"></script>' for i in range(15)))},
        {"": pag(IMG("png", 140) + "".join(f'<script src="/s{i}.js"></script>' for i in range(5)))}),
    "fuentes_externas": (
        {"": pag("", FUENTES(6))},
        {"": pag("", FUENTES(3))}),
    "imagenes_modernas": (
        {"": pag(IMG("png", 14))},
        {"": pag(IMG("webp", 14))}),
    "texto_minimo": (
        {"": pag("<div id=app></div>", '<script src="/app.js"></script>'), "app.js": "var a=1;"},
        {"": pag(TEXTO)}),
    "service_worker": (
        {"": pag("", "<script>navigator.serviceWorker.register('/sw.js')</script>")},
        {"": pag("", "<script>navigator.serviceWorker.register('/sw.js')</script>"), "sw.js": "self.x=1"}),
    "tiempo_en": (
        {"": pag(EN), "en/": pag(TEXTO), "coste": {B + "en/": 6.0}, "repetir": True},
        {"": pag(EN), "en/": pag(TEXTO), "coste": {B + "en/": 0.5}}),
    "content_type": (
        {"": pag(TEXTO), "cabs": {B: (200, {"content-type": "text/plain"})}},
        {"": pag(TEXTO), "cabs": {B: (200, {"content-type": "text/html; charset=utf-8"})}}),
    "peso_en": (
        {"": pag(EN), "en/": pag(TEXTO, relleno=520000)},
        {"": pag(EN), "en/": pag(TEXTO, relleno=2000)}),
}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        viejo = (comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios)
        self.addCleanup(self._restaurar, viejo)
        comun.ESTADO, comun.RAIZ = self.tmp, self.tmp
        self.red = Red()
        comun.http_json = self.red.http_json
        util_t3.cabs = self.red.cabs
        comun.ahora = lambda: AHORA
        webs.negocios = lambda: [{"nombre": "Web", "repo": "", "dominio": DOM}]

    @staticmethod
    def _restaurar(v):
        comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios = v

    def poner(self, caso):
        self.red.paginas, self.red.cabeceras, self.red.coste = {}, {}, {}
        for k, v in caso.items():
            if k == "cabs":
                self.red.cabeceras = dict(v)
            elif k == "coste":
                self.red.coste = dict(v)
            elif k == "repetir":
                pass
            else:
                self.red.paginas[B + k] = (200, v)

    def motor(self, nombre):
        m = motor(nombre)
        if hasattr(m, "_reloj"):
            m._reloj = lambda: self.red.reloj
        return m

    def ruta(self, nombre):
        return os.path.join(self.tmp, nombre + "_datos.json")

    def pasadas(self, m, caso, n=1):
        r = None
        for _ in range(n):
            r = m.run({"seco": False})
        return r


class Ciclo(Base):
    def test_contrato(self):
        for nombre in CASOS:
            m = motor(nombre)
            self.assertEqual(m.NOMBRE, nombre)
            self.assertTrue(m.FUNCION and m.METRICA and m.CADA_HORAS and callable(m.run))

    def test_bueno_sin_aviso(self):
        for nombre, (_, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                self.poner(bueno)
                r = self.pasadas(self.motor(nombre), bueno, 2)
                self.assertTrue(r["ok"], r)
                self.assertEqual((r["metrica"], r["avisos"]), (0, []), r)

    def test_malo_avisa_una_vez_y_arreglado(self):
        for nombre, (malo, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                m = self.motor(nombre)
                self.poner(malo)
                r = self.pasadas(m, malo, 2 if malo.get("repetir") else 1)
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
                self.setUp()
                m = self.motor(nombre)
                self.poner(malo)
                self.pasadas(m, malo, 2 if malo.get("repetir") else 1)
                with open(self.ruta(nombre), encoding="utf-8") as f:
                    antes = f.read()
                self.red.caida = True
                r = m.run({"seco": False})
                self.assertFalse(r["ok"])
                self.assertEqual(r["avisos"], [])
                with open(self.ruta(nombre), encoding="utf-8") as f:
                    self.assertEqual(f.read(), antes)

    def test_seco_no_guarda(self):
        for nombre, (malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                m = self.motor(nombre)
                self.poner(malo)
                r = None
                for _ in range(2):
                    r = m.run({"seco": True})
                if nombre != "tiempo_en":  # tiempo_en necesita dos pasadas reales para avisar
                    self.assertTrue(r["avisos"])
                self.assertFalse(os.path.exists(self.ruta(nombre)))


class Reglas(Base):
    N = {"nombre": "Web", "repo": "", "dominio": DOM}

    def test_compresion_duda(self):
        a = motor("compresion").analizar
        grande = pag(TEXTO, relleno=4000)
        self.red.cabeceras = {B: SINGZ}
        self.assertTrue(a(self.N, grande))
        self.assertEqual(a(self.N, pag(TEXTO)), {})  # portada diminuta
        self.red.cabeceras = {B: (200, {"content-type": "text/html", "content-encoding": "br"})}
        self.assertEqual(a(self.N, grande), {})
        self.red.cabeceras = {}  # no se puede leer
        self.assertEqual(a(self.N, grande), {})
        self.red.cabeceras = {B: (200, {})}
        self.assertEqual(a(self.N, grande), {})

    def test_compresion_pide_cabecera(self):
        import urllib.request
        m = motor("compresion")
        visto = []
        orig = m.util_t3.cabs
        m.util_t3.cabs = lambda *a, **k: (visto.append(dict(urllib.request._opener.addheaders)), (200, {"content-type": "text/html", "content-encoding": "gzip"}, 0))[1]
        self.addCleanup(setattr, m.util_t3, "cabs", orig)
        self.poner({"": pag(TEXTO, relleno=4000)})
        antes = urllib.request._opener
        m.run({"seco": True})
        self.assertTrue(visto and "gzip" in visto[0].get("Accept-Encoding", ""))
        self.assertIs(urllib.request._opener, antes)

    def test_css_js_limite_y_ajenos(self):
        a = motor("tamano_css_js").analizar
        self.red.paginas[B + "a.js"] = (200, "j" * 1500000)
        self.assertEqual(a(self.N, pag("", '<script src="/a.js"></script>')), {})  # 1,43 MB
        self.red.paginas[B + "a.js"] = (200, "j" * 1700000)
        self.assertTrue(a(self.N, pag("", '<script src="/a.js"></script>')))
        self.assertEqual(a(self.N, pag("", '<script src="https://cdn.otra.com/a.js"></script>')), {})
        self.assertEqual(a(self.N, pag("", '<script src="/falta.js"></script>')), {})

    def test_recursos_limite(self):
        a = motor("numero_recursos").analizar
        self.assertEqual(a(self.N, pag(IMG("png", 150))), {})
        self.assertTrue(a(self.N, pag(IMG("png", 151))))
        self.assertEqual(a(self.N, pag("<!--" + IMG("png", 200) + "-->")), {})

    def test_fuentes_formatos(self):
        f = motor("fuentes_externas").familias
        self.assertEqual(len(f('<link href="https://fonts.googleapis.com/css?family=A:400|B|C+D">')), 3)
        self.assertEqual(len(f(FUENTES(5))), 5)
        a = motor("fuentes_externas").analizar
        self.assertEqual(a(self.N, pag("", FUENTES(4))), {})
        self.assertTrue(a(self.N, pag("", FUENTES(5))))

    def test_imagenes_modernas_reglas(self):
        a = motor("imagenes_modernas").analizar
        self.assertEqual(a(self.N, pag(IMG("png", 10))), {})  # no más de 10
        self.assertTrue(a(self.N, pag(IMG("jpg", 11))))
        self.assertEqual(a(self.N, pag(IMG("png", 10) + IMG("webp", 2))), {})  # 2/12 = 17 %
        pic = "".join('<picture><source type="image/webp" srcset="/x.webp"><img src="/x%d.png"></picture>' % i for i in range(12))
        self.assertEqual(a(self.N, pag(pic)), {})
        self.assertEqual(a(self.N, pag("".join('<img src="https://cdn.otra.com/%d.png">' % i for i in range(20)))), {})
        self.assertEqual(a(self.N, pag(IMG("svg", 20))), {})

    def test_texto_minimo_reglas(self):
        a = motor("texto_minimo").analizar
        self.assertEqual(a(self.N, pag(TEXTO)), {})
        self.assertEqual(a(self.N, pag("<div id=app></div><script>document.getElementById('app').innerHTML='Hola'</script>")), {})
        self.assertEqual(a(self.N, pag("<div id=app></div><script>" + "var x=1;" * 800 + "</script>")), {})
        self.assertTrue(a(self.N, pag("<div id=app></div><script>var x=1;</script>")))
        self.assertEqual(a(self.N, pag('<iframe src="https://otra.com"></iframe>')), {})
        self.assertEqual(a(self.N, pag('<script src="/roto.js"></script>')), {})  # script propio sin leer
        self.red.paginas[B + "app.js"] = (200, "document.body.innerHTML='<h1>Hola</h1>'")
        self.assertEqual(a(self.N, pag('<script src="/app.js"></script>')), {})

    def test_service_worker_reglas(self):
        a = motor("service_worker").analizar
        self.assertEqual(a(self.N, pag(TEXTO)), {})
        sw = pag("", '<script>navigator.serviceWorker.register("sw.js")</script>')
        self.assertTrue(a(self.N, sw))
        self.red.paginas[B + "sw.js"] = (500, "")
        self.assertEqual(a(self.N, sw), {})  # error pasajero: no se marca
        self.red.paginas[B + "sw.js"] = (200, "x")
        self.assertEqual(a(self.N, sw), {})
        self.assertEqual(a(self.N, pag("<!-- navigator.serviceWorker.register('/sw.js') -->")), {})
        self.red.paginas[B + "reg.js"] = (200, "navigator.serviceWorker.register('/otro.js')")
        self.assertTrue(a(self.N, pag('<script src="/reg.js"></script>')))

    def test_tiempo_en_dos_pasadas_y_sin_en(self):
        m = self.motor("tiempo_en")
        self.poner(CASOS["tiempo_en"][0])
        self.assertEqual(m.run({"seco": False})["avisos"], [])  # primera lenta: solo se apunta
        self.poner(CASOS["tiempo_en"][1])
        self.assertEqual(m.run({"seco": False})["avisos"], [])  # rápida: reinicia la cuenta
        self.poner(CASOS["tiempo_en"][0])
        self.assertEqual(m.run({"seco": False})["avisos"], [])  # lenta, pero ya no es seguida
        self.assertTrue(m.run({"seco": False})["avisos"])  # segunda seguida
        self.poner({"": pag(TEXTO)})  # sin enlace /en/
        self.assertEqual(m.run({"seco": False})["metrica"], 0)

    def test_tiempo_en_no_carga_no_marca(self):
        m = self.motor("tiempo_en")
        self.poner({"": pag(EN), "coste": {B + "en/": 9.0}})  # /en/ da 404: no cuenta
        for _ in range(3):
            r = m.run({"seco": False})
            self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))

    def test_content_type_reglas(self):
        a = motor("content_type").analizar
        self.red.cabeceras = {(B, "HEAD"): (405, {}), (B, "GET"): (200, {"content-type": "text/html"})}
        self.assertEqual(a(self.N, pag()), {})
        self.red.cabeceras = {B: (200, {"content-type": "application/octet-stream"})}
        self.assertTrue(a(self.N, pag()))
        self.red.cabeceras = {B: (200, {})}
        self.assertEqual(a(self.N, pag()), {})
        self.red.cabeceras = {}
        self.assertEqual(a(self.N, pag()), {})

    def test_peso_en_limite(self):
        a = motor("peso_en").analizar
        self.red.paginas[B + "en/"] = (200, pag(TEXTO, relleno=490000))
        self.assertEqual(a(self.N, pag(EN)), {})
        self.red.paginas[B + "en/"] = (200, pag(TEXTO, relleno=520000))
        self.assertTrue(a(self.N, pag(EN)))
        self.assertEqual(a(self.N, pag(TEXTO)), {})  # sin enlace /en/
        self.red.paginas[B + "en/"] = (500, "")
        self.assertEqual(a(self.N, pag(EN)), {})  # no carga: no se marca

    def test_sin_datos_todavia(self):
        for nombre in CASOS:
            with self.subTest(motor=nombre):
                self.setUp()
                self.poner({"": pag(TEXTO)})
                r = self.motor(nombre).run({"seco": False})
                self.assertTrue(r["ok"])
                self.assertEqual(r["metrica"], 0)


if __name__ == "__main__":
    unittest.main()
