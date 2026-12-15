"""Motor: marca los procesos con horario que hacen git push y no tienen concurrency (chocan entre pasadas)."""
import re

from motores import util_t5a, util_t7c

NOMBRE = "sin_concurrencia"
FUNCION = "Marca los procesos con horario que suben cambios con git push y no tienen concurrency, porque pueden chocar entre pasadas"
METRICA = "procesos con horario y git push sin concurrency"
CADA_HORAS = 24


def evaluar(arch, texto):
    t = util_t7c.sin_comentarios_fin(texto)
    if not (util_t5a.crons(texto) or re.search(r"(?m)^\s*schedule\s*:", t)):
        return None
    if not re.search(r"\bgit\s+push\b", t):
        return None
    if re.search(r"(?m)^\s*concurrency\s*:", t):
        return None
    return (f"El proceso {arch} corre con horario y sube cambios con git push, pero no tiene concurrency; "
            "dos pasadas a la vez pueden chocar.")


def run(ctx):
    return util_t7c.por_workflow(NOMBRE, "conc", evaluar, ctx)
