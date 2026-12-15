"""Motor: la portada muestra el logo de la marca."""
import re

from motores import util_t5b, util_t6c, util_t7a, webs2

NOMBRE = "logo_presente"
FUNCION = "Comprueba que la portada tiene una imagen o dibujo (svg) con el logo o el nombre de la marca"
METRICA = "webs sin logo a la vista en la portada"
CADA_HORAS = 24
ATRIBUTOS = ("alt", "class", "id", "src", "title", "aria-label", "data-src")
PINTA_LOGO = re.compile(r"(?i)logo")


def en_etiquetas(n, html):
    claves = util_t7a.claves_marca(n)
    for tag in ("img", "svg", "picture", "source"):
        for a in webs2.etiquetas(html, tag):
            for k in ATRIBUTOS:
                v = a.get(k) or ""
                if PINTA_LOGO.search(v) or any(c in util_t7a.compacto(v) for c in claves):
                    return True
    for tag in ("a", "div", "span", "header", "figure"):
        for a in webs2.etiquetas(html, tag):
            if PINTA_LOGO.search((a.get("class") or "") + " " + (a.get("id") or "")):
                return True
    return False


def analizar(n, html):
    if en_etiquetas(n, html):
        return {}
    encontrado, completo = util_t5b.buscar_en_todo(n, html, PINTA_LOGO)
    if encontrado or not completo:
        return {}
    return {"sin_logo": "No se ve el logo de la marca en la portada."}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
