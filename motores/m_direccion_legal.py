"""Motor: la dirección de Community16 LLC aparece en la portada o en su aviso legal."""
import re

from motores import util_t6c, util_t7a

NOMBRE = "direccion_legal"
FUNCION = "Informa si ni la portada ni el aviso legal o la privacidad muestran la dirección de Community16 LLC (Albuquerque, 4th St NW)"
METRICA = "webs sin la dirección legal visible"
CADA_HORAS = 24
REGEX = re.compile(r"(?i)albuquerque|4th\s+st(?:reet)?\b")


def analizar(n, html):
    encontrado, completo = util_t7a.buscar_en_portada_o_legal(n, html, REGEX)
    if encontrado or not completo:
        return {}
    return {"sin_direccion": "Para tu información: no se ve la dirección de Community16 LLC (Albuquerque) en la portada ni en su aviso legal."}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
