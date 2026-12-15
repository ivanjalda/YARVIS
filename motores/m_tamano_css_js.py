"""Motor: avisa si los CSS y JS propios de la portada pesan demasiado."""
from motores import util_t7b, webs

NOMBRE = "tamano_css_js"
FUNCION = "Suma lo que pesan los CSS y JS propios de la portada (hasta 15 archivos) y avisa si pasan de 1,5 MB"
METRICA = "webs con CSS y JS propios demasiado pesados"
CADA_HORAS = 24
LIMITE = int(1.5 * util_t7b.MB)
MAX_ARCHIVOS = 15


def analizar(n, html):
    total = 0
    for u in util_t7b.css_y_js(n, html)[:MAX_ARCHIVOS]:
        r = webs.fetch(u)
        if webs.cargada(r):
            total += r["bytes"]
    if total > LIMITE:
        return {"tamano_css_js": f"Los CSS y JS propios de la portada suman {total / util_t7b.MB:.1f} MB (más de 1,5 MB); aligerarlos la haría más rápida."}
    return {}


def run(ctx):
    return util_t7b.corr(NOMBRE, analizar, ctx)
