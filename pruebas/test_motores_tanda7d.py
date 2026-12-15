"""Pruebas de la tanda 7d de motores (10 motores de contenido honesto y legal) con red simulada.

Se ejecuta con: python3 pruebas/test_motores_tanda7d.py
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
from motores import comun, ejecutar, util_t3, webs  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 15, 12, 0, tzinfo=dt.timezone.utc)
DOM = "web.com"
NUEVOS = ("afiliados_rel", "aviso_afiliados", "testimonios_revisar", "precio_tachado", "urgencia_falsa",
          "reembolso_visible", "cancelar_suscripcion", "botones_sin_texto", "fecha_legal_vieja", "telefono_empresa")


def motor(nombre):
    spec = importlib.util.spec_from_file_location("t7d_" + nombre, os.path.join(CARPETA, "m_" + nombre + ".py"))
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

    def cabs(self, url, metodo="HEAD", espera=15, leer=0):
        return (0, {}, 0) if self.caida else (404, {}, 0)


def pag(cuerpo="", cabeza=""):
    return (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Portada de prueba larga</title>{cabeza}</head>'
            f'<body>{cuerpo}</body></html>')


AMZ = '<a href="https://www.amazon.com/dp/B0TEST?tag=yo-20">Libro</a>'
AMZ_OK = '<a href="https://www.amazon.com/dp/B0TEST?tag=yo-20" rel="noopener sponsored">Libro</a>'
LEGAL = '<a href="/aviso.html">Aviso legal</a>'
TERMS = '<a href="/terms.html">Términos</a>'
PAGO = '<a href="https://buy.stripe.com/abc">Comprar</a>'
PREMIUM = "<h2>Premium</h2><p>9 €/mes</p>"

# nombre: (malo, bueno); dict ruta -> html
CASOS = {
    "afiliados_rel": ({"": pag(AMZ)}, {"": pag(AMZ_OK)}),
    "aviso_afiliados": (
        {"": pag(AMZ_OK + LEGAL), "aviso.html": pag("<p>Community16 LLC, Albuquerque</p>")},
        {"": pag(AMZ_OK + LEGAL), "aviso.html": pag("<p>Este sitio usa enlaces de afiliado y puede recibir una comisión.</p>")}),
    "testimonios_revisar": ({"": pag('<div class="testimonials">Gran servicio</div>')}, {"": pag('<div class="preview">Hola</div>')}),
    "precio_tachado": ({"": pag("<p><del>29 €</del> 19 €</p>")}, {"": pag("<p>19 €</p>")}),
    "urgencia_falsa": ({"": pag("<p>¡Solo quedan 3 unidades!</p>")}, {"": pag("<p>Disponible ahora</p>")}),
    "reembolso_visible": (
        {"": pag(PAGO + TERMS), "terms.html": pag("<p>Condiciones generales</p>")},
        {"": pag(PAGO + TERMS), "terms.html": pag("<p>Política de devoluciones: 14 días</p>")}),
    "cancelar_suscripcion": (
        {"": pag(PREMIUM + TERMS), "terms.html": pag("<p>Condiciones generales</p>")},
        {"": pag(PREMIUM + TERMS), "terms.html": pag("<p>Cancela cuando quieras</p>")}),
    "botones_sin_texto": (
        {"": pag("<button></button>" * 6)},
        {"": pag('<button aria-label="Menú"></button>' * 6)}),
    "fecha_legal_vieja": (
        {"": pag('<a href="/privacidad.html">Privacidad</a>'), "privacidad.html": pag("<p>Última actualización: 3 de marzo de 2023</p>")},
        {"": pag('<a href="/privacidad.html">Privacidad</a>'), "privacidad.html": pag("<p>Última actualización: 3 de marzo de 2026</p>")}),
    "telefono_empresa": ({"": pag("<p>Llámanos +1 202 555 0188</p>")}, {"": pag("<p>Llámanos +1 (505) 437-5675</p>")}),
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
        self.red.paginas = {f"https://{DOM}/{k}": (200, v) for k, v in caso.items()}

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

    def test_web_buena_sin_aviso(self):
        for nombre, (_, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                self.poner(bueno)
                r = motor(nombre).run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertEqual(r["metrica"], 0, r)
                self.assertEqual(r["avisos"], [], r)

    def test_malo_avisa_una_vez_y_avisa_arreglo(self):
        for nombre, (malo, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                m = motor(nombre)
                self.poner(malo)
                r = m.run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertGreaterEqual(r["metrica"], 1, r)
                self.assertTrue(r["avisos"])
                self.assertIn(DOM, r["detalle"])
                self.assertLessEqual(len(r["detalle"]), 400)
                self.assertEqual(m.run({"seco": False})["avisos"], [])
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
                self.assertEqual(self.memoria(nombre), antes)

    def test_modo_seco_no_guarda(self):
        for nombre, (malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                self.poner(malo)
                r = motor(nombre).run({"seco": True})
                self.assertTrue(r["avisos"])
                self.assertIsNone(self.memoria(nombre))

    def test_sin_datos_todavia(self):
        self.poner({"": pag("<p>Hola</p>")})
        for nombre in NUEVOS:
            with self.subTest(motor=nombre):
                r = motor(nombre).run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertEqual((r["metrica"], r["avisos"]), (0, []))


class Reglas(Base):
    N = {"nombre": "Web", "repo": "", "dominio": DOM}

    def test_afiliados_tipos(self):
        a = motor("afiliados_rel").analizar
        for href in ("https://www.amazon.es/dp/X?tag=a-21", "https://www.awin1.com/cread.php?x=1", "https://x.sjv.io/c/1",
                     "https://hop.clickbank.net/?a=1", "https://www.shareasale.com/r.cfm", "https://click.linksynergy.com/x",
                     "https://tienda.otra.com/p?ref=abc", "https://tienda.otra.com/p?aff=7"):
            self.assertTrue(a(self.N, pag(f'<a href="{href}">x</a>')), href)
        for href in ("https://www.amazon.es/dp/X", "https://web.com/p?ref=a", "/p?ref=a", "https://github.com/x?ref=a",
                     "https://tienda.otra.com/p"):
            self.assertEqual(a(self.N, pag(f'<a href="{href}">x</a>')), {}, href)
        self.assertEqual(a(self.N, pag('<a href="https://tienda.otra.com/p?ref=1" rel="nofollow">x</a>')), {})
        self.assertEqual(a(self.N, pag('<script>var l="<a href=\'https://www.amazon.com/x?tag=y\'>x</a>"</script>')), {})

    def test_aviso_afiliados_dudas(self):
        m = motor("aviso_afiliados")
        # el aviso legal no carga: no se marca
        self.poner({"": pag(AMZ + LEGAL)})
        r = m.run({"seco": True})
        self.assertEqual(r["metrica"], 0)
        # lo dice la propia portada (también dentro de un script)
        self.poner({"": pag(AMZ + "<script>var t='Enlaces de affiliate';</script>")})
        self.assertEqual(m.run({"seco": True})["metrica"], 0)
        self.poner({"": pag(AMZ + "<p>Ganamos una comisión</p>")})
        self.assertEqual(m.run({"seco": True})["metrica"], 0)

    def test_testimonios(self):
        a = motor("testimonios_revisar").analizar
        for cuerpo in ('<section id="reviews"></section>', '<div class="mi-opinion"></div>', '<div class="reseñas"></div>',
                       "<p>★★★★★ Excelente</p>"):
            self.assertTrue(a(self.N, pag(cuerpo)), cuerpo)
        self.assertEqual(a(self.N, pag('<div class="preview"></div><p>Revisa tu pedido</p>')), {})
        self.assertEqual(a(self.N, pag("<style>.review{color:red}</style><p>Hola</p>")), {})

    def test_tachado(self):
        a = motor("precio_tachado").analizar
        self.assertTrue(a(self.N, pag('<span style="text-decoration: line-through">$30</span>')))
        self.assertTrue(a(self.N, pag("<s>40 €</s>")))
        self.assertTrue(a(self.N, pag("<strike>$40</strike>")))
        self.assertEqual(a(self.N, pag("<del>Texto viejo sin precio</del><p>Lista</p>")), {})
        self.assertEqual(a(self.N, pag("<section><script>x=1</script><span>hola</span></section>")), {})

    def test_urgencia(self):
        a = motor("urgencia_falsa").analizar
        for t in ("Only 3 left in stock", "Solo quedan 2", "Sólo quedan 5 plazas", "La oferta termina en 2 horas", "Offer ends in 3 hours"):
            self.assertTrue(a(self.N, pag(f"<p>{t}</p>")), t)
        self.assertTrue(a(self.N, pag("<script>setInterval(tick,1000); var hours=12; // countdown</script>")))
        self.assertEqual(a(self.N, pag("<script>setInterval(reloj,1000); var hours=new Date().getHours();</script>")), {})
        self.assertEqual(a(self.N, pag("<p>Quedan pocas plazas en el curso</p>")), {})
        # temporizador normal (comprobar la sesión) en una página que habla de ofertas y horas: no es cuenta atrás
        self.assertEqual(a(self.N, pag("<script>var t=setInterval(function(){if(u)clearInterval(t)},500); var txt='oferta de 2 horas';</script>")), {})

    def test_reembolso_dudas(self):
        m = motor("reembolso_visible")
        self.poner({"": pag(PAGO + TERMS)})  # la página de términos no carga: ante la duda no se marca
        self.assertEqual(m.run({"seco": True})["metrica"], 0)
        self.poner({"": pag('<a href="https://www.paypal.com/x">Pagar</a><p>Garantía de reembolso 30 días</p>')})
        self.assertEqual(m.run({"seco": True})["metrica"], 0)
        self.poner({"": pag('<a href="/checkout">Pagar</a>' + TERMS), "terms.html": pag("<p>Sin nada</p>")})
        self.assertEqual(m.run({"seco": True})["metrica"], 1)

    def test_cancelar(self):
        m = motor("cancelar_suscripcion")
        self.poner({"": pag("<p>Premium $9 per month</p><p>Cancel anytime</p>")})
        self.assertEqual(m.run({"seco": True})["metrica"], 0)
        self.poner({"": pag("<p>Premium gratis</p>")})
        self.assertEqual(m.run({"seco": True})["metrica"], 0)
        self.poner({"": pag("<p>Premium $9/month</p>")})
        self.assertEqual(m.run({"seco": True})["metrica"], 1)

    def test_botones(self):
        a = motor("botones_sin_texto").analizar
        self.assertEqual(a(self.N, pag("<button></button>" * 5)), {})
        self.assertTrue(a(self.N, pag('<a href="/x"><i class="fa"></i></a>' * 6)))
        self.assertEqual(a(self.N, pag('<a href="/x"><img src="a.png" alt="Inicio"></a>' * 8)), {})
        self.assertEqual(a(self.N, pag('<button title="Cerrar"></button>' * 8)), {})
        self.assertEqual(a(self.N, pag("<button>Comprar</button>" * 8)), {})
        self.assertEqual(a(self.N, pag('<a name="x"></a>' * 8 + "<script>x='<button></button>'</script>")), {})

    def test_fecha_legal(self):
        for anio, marca in ((2023, True), (2024, True), (2025, False), (2026, False)):
            self.poner({"": pag('<a href="/aviso.html">Aviso legal</a>'), "aviso.html": pag(f"<p>Updated: {anio}</p>")})
            self.assertEqual(motor("fecha_legal_vieja").run({"seco": True})["metrica"], int(marca), anio)
        self.poner({"": pag('<a href="/aviso.html">Aviso legal</a>')})  # no carga: ante la duda no se marca
        self.assertEqual(motor("fecha_legal_vieja").run({"seco": True})["metrica"], 0)

    def test_telefono(self):
        a = motor("telefono_empresa").analizar
        self.assertEqual(a(self.N, pag('<a href="tel:+15054375675">Llamar</a><p>+1 505 437 5675</p><p>+1-505-437-5675</p>')), {})
        r = a(self.N, pag('<a href="tel:+12125550100">x</a><p>+1 (305) 555-0111</p><p>+34 600 000 000</p>'))
        self.assertEqual(sorted(r), ["telefono_12125550100", "telefono_13055550111"])
        self.assertEqual(a(self.N, pag("<p>Pedido 11234567890123</p>")), {})


class Carga(unittest.TestCase):
    def test_ejecutar_carga_todos(self):
        motores, errores = ejecutar.cargar(CARPETA)
        self.assertEqual(errores, [])
        self.assertGreaterEqual(len(motores), 160)
        nombres = {m.NOMBRE for m in motores}
        self.assertTrue(set(NUEVOS) <= nombres)


if __name__ == "__main__":
    unittest.main()
