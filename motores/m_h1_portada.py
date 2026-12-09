"""Motor: comprueba que la portada tiene un título principal (h1) con texto."""
import re

from motores import util_t5b, util_t3, webs2

NOMBRE = "h1_portada"
FUNCION = "Comprueba que la portada tiene un título principal (h1) con texto, importante para Google"
METRICA = "webs sin título principal (h1) en la portada"
CADA_HORAS = 24
H1 = re.compile(r"(?is)<h1\b[^>]*>(.*?)</h1>")
EN_JS = re.compile(r"(?i)h1")


def analizar(n, html):
    sin_scripts = re.sub(r"(?is)<(script|style|noscript|template)\b.*?</\1>", " ", html or "")
    if any(webs2.quitar_etiquetas(t) for t in H1.findall(sin_scripts)):
        return {}
    _, lineas = webs2.scripts(html)
    if any(EN_JS.search(t) for t in lineas):
        return {}  # un script en línea parece crearlo
    textos, completo = util_t5b.scripts_propios(n, html)
    if any(EN_JS.search(t) for t in textos) or not completo:
        return {}  # un script propio parece crearlo, o no pude leerlo: ante la duda no se marca
    return {"h1": "La portada no tiene título principal (h1) con texto."}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
