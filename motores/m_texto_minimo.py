"""Motor: avisa si la portada podría verse en blanco para Google."""
import re

from motores import util_t6d, util_t7b, webs, webs2

NOMBRE = "texto_minimo"
FUNCION = "Avisa si la portada tiene muy poco texto visible y tampoco lo pinta con scripts (podría verse en blanco para Google)"
METRICA = "webs que podrían verse en blanco para Google"
CADA_HORAS = 24
MIN_TEXTO = 150
MIN_SCRIPTS = 5000
PINTA = re.compile(r"(?i)innerhtml|textcontent|innertext|createelement|insertadjacent|document\.write|\.html\(|\.append\(|reactdom|createapp|new vue|\.mount\(|render\(")


def analizar(n, html):
    h = util_t7b.limpio(html)
    if len(webs.Pagina(h).texto_visible(True)) >= MIN_TEXTO:
        return {}
    if re.search(r"(?i)<(?:iframe|canvas|frameset|object|embed)\b", h):
        return {}
    _, lineas = webs2.scripts(h)
    propios, todos = util_t7b.scripts_propios(n, html)
    if not todos:
        return {}  # algún script propio no cargó: ante la duda, no se marca
    todo = lineas + propios
    if sum(len(t) for t in todo) >= MIN_SCRIPTS or any(PINTA.search(t) for t in todo):
        return {}
    return {"texto_minimo": f"La portada tiene muy poco texto visible (menos de {MIN_TEXTO} caracteres) y casi nada en sus scripts; Google podría verla en blanco."}


def run(ctx):
    return util_t7b.corr(NOMBRE, analizar, ctx)
