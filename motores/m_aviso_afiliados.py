"""Motor: si hay enlaces de afiliado, la web lo dice (afiliado, affiliate, comisión, commission)."""
import re

from motores import util_t7d

NOMBRE = "aviso_afiliados"
FUNCION = "Comprueba que, si la portada tiene enlaces de afiliado, ella o su aviso legal avisan de ello (afiliado, affiliate, comisión, commission)"
METRICA = "webs con enlaces de afiliado y sin aviso de afiliación"
CADA_HORAS = 24
AVISO = re.compile(r"(?i)afiliad|affiliate|comisi[oó]n|commission")


def analizar(n, html):
    if not util_t7d.enlaces_afiliado(n, html):
        return {}
    encontrado, completo = util_t7d.buscar(n, html, AVISO)
    if encontrado:
        return {}
    if not completo:
        return None  # alguna página legal no se pudo leer: ante la duda no se marca
    return {"aviso_afiliados": "Hay enlaces de afiliado pero ni la portada ni el aviso legal avisan de ello (por ejemplo «afiliado» o «comisión»)."}


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
