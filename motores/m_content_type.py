"""Motor: comprueba el tipo de contenido de la portada."""
from motores import util_t3, util_t7b, webs

NOMBRE = "content_type"
FUNCION = "Comprueba que la portada responde con content-type text/html"
METRICA = "webs cuya portada no se anuncia como text/html"
CADA_HORAS = 24
VALIDOS = ("text/html", "application/xhtml+xml")


def analizar(n, html):
    c, cab, _ = util_t3.cabs(webs.portada(n), "HEAD")
    if c in (0, 400, 403, 405, 501):
        c, cab, _ = util_t3.cabs(webs.portada(n), "GET")
    tipo = ((cab or {}).get("content-type") or "").strip().lower()
    if c != 200 or not tipo:
        return {}  # sin cabecera legible: no se marca
    if any(tipo.startswith(v) for v in VALIDOS):
        return {}
    return {"content_type": f"La portada responde con content-type {tipo.split(';')[0]} y no text/html; algunos navegadores podrían no mostrarla bien."}


def run(ctx):
    return util_t7b.corr(NOMBRE, analizar, ctx)
