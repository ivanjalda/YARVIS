"""Motor: comprueba que las imágenes de la portada tienen texto alternativo (alt)."""
from motores import util_t3, webs2

NOMBRE = "alt_imagenes"
FUNCION = "Comprueba que las imágenes de la portada llevan texto alternativo (alt), para Google y para personas con lector de pantalla"
METRICA = "webs con más de la mitad de imágenes sin alt"
CADA_HORAS = 24
MAXIMO = 60


def analizar(n, html):
    imgs = webs2.etiquetas(html, "img")[:MAXIMO]
    if not imgs:
        return {}
    sin = sum(1 for a in imgs if "alt" not in a)  # alt="" cuenta como decorativa: vale
    if sin * 2 > len(imgs):
        return {"alt": f"{sin} de {len(imgs)} imágenes de la portada no tienen texto alternativo (alt)."}
    return {}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
