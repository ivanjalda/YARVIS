"""Motor: marca los workflows que se activan con pull_request_target (riesgo si ejecutan código ajeno)."""
import re

from motores import util_t6b, util_t7c

NOMBRE = "pull_request_target"
FUNCION = "Mira los procesos de cada repo y marca los que se activan con pull_request_target, que puede dar permisos a código ajeno"
METRICA = "procesos con pull_request_target"
CADA_HORAS = 24
_ON = re.compile(r"""^(?:on|"on"|'on')\s*:(.*)$""")


def bloque_on(texto):
    """Texto del bloque 'on:' de primer nivel (sin comentarios), o ''."""
    lineas = util_t6b.sin_comentarios(texto).splitlines()
    sal, dentro = [], False
    for l in lineas:
        if not l.strip():
            continue
        if not l.startswith((" ", "\t", "-")):
            m = _ON.match(l)
            dentro = bool(m)
            if m:
                sal.append(m.group(1))
            continue
        if dentro:
            sal.append(l)
    return "\n".join(sal)


def evaluar(arch, texto):
    if re.search(r"\bpull_request_target\b", bloque_on(texto)):
        return (f"El proceso {arch} se activa con pull_request_target, que da permisos y claves a código que llega de fuera; "
                "conviene revisarlo.")
    return None


def run(ctx):
    return util_t7c.por_workflow(NOMBRE, "prt", evaluar, ctx, linea_base=False)
