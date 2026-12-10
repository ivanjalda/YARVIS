"""Motor: comprueba que la portada carga las imágenes de abajo de forma diferida (loading="lazy")."""
from motores import util_t6c, webs2

NOMBRE = "imagenes_sin_lazy"
FUNCION = "Comprueba que, si la portada tiene muchas imágenes, la mayoría (salvo las 3 primeras) usa loading=\"lazy\" para cargar más rápido"
METRICA = "webs con muchas imágenes sin carga diferida"
CADA_HORAS = 24
MIN_IMG = 12


def es_lazy(a):
    junto = " ".join(str(v) for v in a.values()).lower()
    return (a.get("loading") or "").strip().lower() == "lazy" or "data-src" in a or "lazy" in junto  # lazy por script también vale


def analizar(n, html):
    imgs = webs2.etiquetas(html, "img")
    if len(imgs) <= MIN_IMG:
        return {}
    resto = imgs[3:]
    lazy = sum(1 for a in resto if es_lazy(a))
    if lazy < 0.25 * len(resto):
        return {"imagenes_sin_lazy": f"La portada tiene {len(imgs)} imágenes y solo {lazy} de las {len(resto)} de abajo usan loading=\"lazy\"; añadirlo la hace más rápida."}
    return {}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
