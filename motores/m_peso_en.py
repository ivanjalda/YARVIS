"""Motor: avisa si la versión /en/ pesa demasiado."""
from motores import util_t7b, webs

NOMBRE = "peso_en"
FUNCION = "Si la portada enlaza /en/ y carga, avisa si su HTML pasa de 500 KB"
METRICA = "webs cuya versión /en/ pesa demasiado"
CADA_HORAS = 24
LIMITE = 500 * 1024


def analizar(n, html):
    u = util_t7b.url_en(n, html)
    if not u:
        return {}
    r = webs.fetch(u)
    if not webs.cargada(r):
        return {}
    if r["bytes"] > LIMITE:
        return {"peso_en": f"La versión en inglés ({u}) pesa {r['bytes'] // 1024} KB de HTML (más de 500 KB); se abre lenta en el móvil."}
    return {}


def run(ctx):
    return util_t7b.corr(NOMBRE, analizar, ctx)
