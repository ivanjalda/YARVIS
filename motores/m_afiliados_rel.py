"""Motor: enlaces de afiliado de la portada sin rel sponsored o nofollow (solo informa)."""
from motores import util_t7d

NOMBRE = "afiliados_rel"
FUNCION = "Avisa si la portada tiene enlaces de afiliado (Amazon con tag, Awin, Impact, ClickBank, ShareASale, Rakuten, ?ref= o ?aff=) sin rel sponsored o nofollow"
METRICA = "webs con enlaces de afiliado sin rel sponsored o nofollow"
CADA_HORAS = 24


def analizar(n, html):
    malos = [(h, u) for h, u, a in util_t7d.enlaces_afiliado(n, html) if util_t7d.sin_rel(a)]
    if not malos:
        return {}
    sitios = ", ".join(sorted({h for h, _ in malos})[:4])
    return {"afiliados_rel": f"La portada tiene {len(malos)} enlace(s) de afiliado ({sitios}) sin rel=\"sponsored\" o \"nofollow\"; conviene añadirlo (solo informo)."}


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
