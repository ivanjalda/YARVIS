"""Motor: comprueba que la portada se sirve comprimida."""
from motores import util_t3, util_t7b, webs

NOMBRE = "compresion"
FUNCION = "Comprueba que la portada se sirve comprimida (gzip o br) para que cargue más rápido"
METRICA = "webs cuya portada se sirve sin comprimir"
CADA_HORAS = 24
MINIMO = 3000  # una portada diminuta no gana nada comprimiéndose


def analizar(n, html):
    if len(html.encode("utf-8", "replace")) < MINIMO:
        return {}
    c, cab, _ = util_t3.cabs(webs.portada(n), "GET", leer=1)
    if c != 200 or not cab or not (cab.get("content-type") or "").strip():
        return {}  # no se pudo leer la cabecera: no se marca
    if (cab.get("content-encoding") or "").strip().lower() in ("gzip", "br", "x-gzip", "deflate", "zstd"):
        return {}
    return {"compresion": "La portada se sirve sin comprimir (sin gzip ni br); comprimirla la haría cargar más rápido."}


def run(ctx):
    with util_t7b.aceptar_compresion():
        return util_t7b.corr(NOMBRE, analizar, ctx)
