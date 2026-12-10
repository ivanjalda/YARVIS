"""Motor: comprueba el icono para móviles (apple-touch-icon) de la portada."""
from motores import util_t6c, webs2

NOMBRE = "icono_apple"
FUNCION = "Comprueba que la portada declara el icono para móviles (apple-touch-icon)"
METRICA = "webs sin icono apple-touch-icon"
CADA_HORAS = 24


def analizar(n, html):
    for l in webs2.etiquetas(html, "link"):
        if "apple-touch-icon" in (l.get("rel") or "").lower():
            return {}
    if util_t6c.script_menciona(html, "apple-touch-icon"):
        return {}  # puede crearlo un script
    return {"icono_apple": "La portada no declara el icono para móviles (apple-touch-icon); con él queda bonito al guardarla en la pantalla de inicio."}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
