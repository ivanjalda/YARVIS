"""Motor: comprueba las etiquetas básicas Open Graph de la portada."""
from motores import util_t6c

NOMBRE = "og_completo"
FUNCION = "Comprueba que la portada tiene og:title, og:description, og:url y og:type para verse bien al compartirla"
METRICA = "webs con etiquetas Open Graph incompletas"
CADA_HORAS = 24
ETIQUETAS = (("og:title", "el título"), ("og:description", "la descripción"),
             ("og:url", "la dirección"), ("og:type", "el tipo de página"))


def analizar(n, html):
    m = util_t6c.metas(html)
    faltan = [f"{c} ({q})" for c, q in ETIQUETAS
              if not m.get(c) and not util_t6c.script_menciona(html, c)]  # un script puede crearla
    if not faltan:
        return {}
    return {"og_completo": "A la portada le faltan estas etiquetas para compartir: " + ", ".join(faltan) + "."}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
