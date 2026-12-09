"""Pruebas con textos copiados de portadas reales (9/12/2026) para vigilar falsos positivos de las reglas de contenido.

Los textos están recortados a las partes que importan para cada regla. No hace ninguna petición.
"""
import importlib.util
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, webs  # noqa: E402


def motor(nombre):
    spec = importlib.util.spec_from_file_location("real_" + nombre, os.path.join(RAIZ, "motores", "m_" + nombre + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def pag(cuerpo, cabeza="", lang="es"):
    return f'<html lang="{lang}"><head><title>Titulo de portada real</title>{cabeza}</head><body><main>{cuerpo}</main></body></html>'


SPORTEVLAB = pag("""<h1>Predicciones deportivas con datos reales</h1><p>Calculamos la probabilidad de cada resultado con modelos propios alimentados solo con resultados reales. Nada se borra ni se modifica.</p>
<h2>SPORTEVLAB PREMIUM</h2><p>Todos los pronósticos del día en tu Telegram privado y en tu correo</p><p>Historial público: cada acierto y cada fallo, sin promesas de ganancias</p>
<a href="/premium">Hazte Premium · 5 €/mes</a><p>Pago seguro con Stripe · cancelas cuando quieras · solo +18</p>
<p>2026-12-08 19:20 UTC última actualización</p><p>Predicciones publicadas antes de cada partido. Acertar el favorito no significa ganar dinero apostando: no prometemos ganancias.</p>
<h3>Valor no es acierto seguro</h3><p>Ese partido concreto se puede perder: por eso publicamos cada fallo.</p>
<p>Ahora mismo no marcamos ninguna apuesta de valor: ninguna regla ha demostrado todavía ganar dinero.</p>
<p>🔞 Solo +18 (21+ en la mayoría de EE. UU.). Son probabilidades, no promesas de ganancias. Juega con responsabilidad.</p>
<h3>Solo datos reales</h3><p>Resultados oficiales y públicos. Si una fuente falla, no publicamos predicciones nuevas.</p>
<footer><a href="mailto:hola@sportevlab.com">Contacto</a></footer>""", '<link rel="canonical" href="https://sportevlab.com/"><link rel="alternate" hreflang="en" href="https://sportevlab.com/?lang=en">')

VALMONT = pag("""<h1>Aprende a invertir en bolsa con método</h1><p>Desde $5.99 · Pago seguro con Stripe · Descarga inmediata</p>
<p>✓ Garantía de 14 días</p><p>✓ Sin promesas falsas</p>
<p>Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida.</p>
<h2>La bola de nieve financiera: cómo el interés compuesto multiplica tu dinero</h2>
<p>$27 $9.99 Comprar</p><p>Más allá del ABC: Estrategias avanzadas para multiplicar tu capital</p>
<h2>Suscripciones</h2><p>PREMIUM · SUSCRIPCIÓN MENSUAL POR CORREO</p><p>$100 $9.99/mes</p><p>El inversor de élite se anticipa.</p>
<footer><a href="/legal/">Aviso legal · Privacidad</a></footer>""", '<link rel="canonical" href="https://valmontco.com/">')

AURORA = pag("""<h1>Siempre hay un nuevo amanecer.</h1><p>Lo que sientes hoy no es para siempre. Aquí tienes a Aurora y, si lo necesitas, el teléfono de una persona que puede ayudarte.</p>
<p>Aurora no es una persona ni un profesional sanitario.</p><p>No diagnostica ni receta. No sustituye a un psicólogo o a un médico.</p>
<p>Si escribes algo que indique riesgo, Aurora te muestra cómo llamar al 988, al 024 o a emergencias (112 / 911).</p>
<p>El cortisol es la hormona que el cuerpo usa para responder al estrés.</p><a href="tel:988">988</a>""")

VISAGLOBO = pag("""<h1>La vida del inmigrante ya es dura. Vamos a facilitarla.</h1><a href="#planes">Premium · 5 €/mes</a>
<p>ℹ️ Información general con fuentes oficiales. No es asesoría legal: para tu caso, abogado o representante acreditado.</p>
<p>Normas nuevas y tasas de 2027</p><p>BBC · Sat, 22 Aug 2026</p>
<footer>VisaGlobo No sustituye el asesoramiento de un abogado. <a href="/legal/">Condiciones de uso y aviso legal</a> Contacto y Em <a href="mailto:hola@visaglobo.com">escríbenos</a></footer>""")


def n(dom):
    return {"nombre": "x", "repo": "", "dominio": dom}


class Reales(unittest.TestCase):
    def test_sportevlab_sin_falsos_positivos(self):
        for nombre in ("fechas_caducadas", "promesas_prohibidas", "avisos_obligatorios", "contacto_visible", "canonical_coherente"):
            self.assertEqual(motor(nombre).analizar(n("sportevlab.com"), SPORTEVLAB), {}, nombre)

    def test_valmont(self):
        for nombre in ("fechas_caducadas", "promesas_prohibidas", "avisos_obligatorios", "canonical_coherente"):
            self.assertEqual(motor(nombre).analizar(n("valmontco.com"), VALMONT), {}, nombre)
        # de verdad no muestra ningún correo ni enlace de contacto en la portada: es un hallazgo real
        self.assertIn("sin_contacto", motor("contacto_visible").analizar(n("valmontco.com"), VALMONT))

    def test_aurora(self):
        for nombre in ("fechas_caducadas", "promesas_prohibidas", "avisos_obligatorios"):
            self.assertEqual(motor(nombre).analizar(n("auroraalma.com"), AURORA), {}, nombre)

    def test_visaglobo(self):
        for nombre in ("fechas_caducadas", "avisos_obligatorios", "contacto_visible"):
            self.assertEqual(motor(nombre).analizar(n("visaglobo.com"), VISAGLOBO), {}, nombre)

    def test_moneda_no_juzga_si_el_html_no_esta_en_ingles(self):
        # hreflang en apunta a /?lang=en pero el HTML que llega sigue en español (cambia con JavaScript)
        resultado = {}
        comun_http = comun.http_json
        try:
            comun.http_json = lambda url, *a, **k: (200, SPORTEVLAB)
            resultado = motor("moneda_mercado").analizar(n("sportevlab.com"), SPORTEVLAB)
        finally:
            comun.http_json = comun_http
        self.assertEqual(resultado, {})


if __name__ == "__main__":
    unittest.main()
