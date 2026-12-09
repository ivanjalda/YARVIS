"""Motor: comprueba que el año del copyright del pie no está anticuado."""
import re

from motores import comun, util_t3, webs

NOMBRE = "ano_copyright"
FUNCION = "Comprueba que el año del «© AAAA» o «Copyright AAAA» del pie es el de este año o el anterior"
METRICA = "webs con el año del copyright anticuado"
CADA_HORAS = 24
RX = re.compile(r"(?i)(?:©|\(c\)|copyright)(?:\s|©|\(c\))*((?:19|20)\d{2})(?:\s*[-–—]\s*((?:19|20)\d{2}))?")


def analizar(n, html):
    pie = " ".join(webs.Pagina(html).texto_pie)
    anos = [int(m.group(2) or m.group(1)) for m in RX.finditer(pie)]
    if not anos:
        return {}
    ultimo = max(anos)
    actual = comun.ahora().year
    if ultimo < actual - 1:
        return {"copyright": f"El pie dice © {ultimo} y estamos en {actual}; conviene actualizar el año."}
    return {}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
