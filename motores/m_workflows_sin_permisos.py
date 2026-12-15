"""Motor: informa de los workflows sin bloque permissions (buena práctica de seguridad)."""
import re

from motores import util_t6b, util_t7c

NOMBRE = "workflows_sin_permisos"
FUNCION = "Lee los procesos automáticos de cada repo e informa de los que no limitan sus permisos (bloque permissions)"
METRICA = "procesos sin bloque permissions"
CADA_HORAS = 24
_PERM = re.compile(r"(?m)^\s*-?\s*permissions\s*:")


def evaluar(arch, texto):
    if _PERM.search(util_t6b.sin_comentarios(texto)):
        return None
    return f"El proceso {arch} no limita sus permisos (falta el bloque permissions); añadirlo es una buena práctica de seguridad."


def run(ctx):
    return util_t7c.por_workflow(NOMBRE, "perm", evaluar, ctx)
