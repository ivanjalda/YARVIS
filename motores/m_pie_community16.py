"""Motor: la portada o su aviso legal nombran a Community16, dueño legal de las webs."""
import re

from motores import util_t6c, util_t7a

NOMBRE = "pie_community16"
FUNCION = "Comprueba que la portada o su aviso legal mencionan a Community16 (dueño legal de la web)"
METRICA = "webs que no nombran a Community16 en la portada ni en su aviso legal"
CADA_HORAS = 24
REGEX = re.compile(r"(?i)community\s*-?\s*16")


def analizar(n, html):
    encontrado, completo = util_t7a.buscar_en_portada_o_legal(n, html, REGEX)
    if encontrado or not completo:
        return {}
    return {"sin_community16": "Ni la portada ni su aviso legal nombran a Community16 como dueño de la web."}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
