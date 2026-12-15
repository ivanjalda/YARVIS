"""Motor: precios tachados en la portada (solo informa; nunca cambia precios)."""
import re

from motores import util_t7d, webs2

NOMBRE = "precio_tachado"
FUNCION = "Avisa de los precios tachados de la portada para que una persona compruebe que el precio anterior es real (solo informa, no toca precios)"
METRICA = "webs con precios tachados que revisar"
CADA_HORAS = 24
MONEDA = re.compile(r"(?i)[€$£]|\b(?:eur|usd|euros?|dollars?)\b")
TACHADO = re.compile(r"(?is)<(del|s|strike)\b[^>]*>(.*?)</\1>")
ESTILO = re.compile(r"""(?is)<([a-z][a-z0-9]*)\b[^>]*style\s*=\s*["'][^"']*line-through[^"']*["'][^>]*>(.*?)</\1>""")


def analizar(n, html):
    limpio = util_t7d.limpio(html)
    cuenta = 0
    for rx in (TACHADO, ESTILO):
        for m in rx.finditer(limpio):
            dentro = webs2.quitar_etiquetas(m.group(2))
            antes = webs2.quitar_etiquetas(limpio[max(0, m.start() - 40):m.start()])[-25:]
            despues = webs2.quitar_etiquetas(limpio[m.end():m.end() + 60])[:25]
            if MONEDA.search(dentro) or MONEDA.search(antes) or MONEDA.search(despues):
                cuenta += 1
    if not cuenta:
        return {}
    return {"precio_tachado": f"La portada muestra {cuenta} precio(s) tachado(s): conviene comprobar que el precio anterior es real (solo informo, no toco precios)."}


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
