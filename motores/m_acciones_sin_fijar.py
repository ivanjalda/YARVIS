"""Motor: marca las acciones de terceros usadas con @main o @master (la rama cambia sin aviso)."""
import re

from motores import util_t6b, util_t7c

NOMBRE = "acciones_sin_fijar"
FUNCION = "Mira los procesos de cada repo y marca las acciones de terceros usadas con @main o @master en vez de una versión fija"
METRICA = "procesos con acciones de terceros sin fijar"
CADA_HORAS = 24
_USO = re.compile(r"""\buses\s*:\s*['"]?([\w.\-]+)/([\w.\-/]+)@(main|master)\b""")


def sin_fijar(texto):
    res = []
    for m in _USO.finditer(util_t6b.sin_comentarios(texto)):
        if m.group(1).lower() in ("actions", "github"):
            continue
        e = f"{m.group(1)}/{m.group(2)}@{m.group(3)}"
        if e not in res:
            res.append(e)
    return res


def evaluar(arch, texto):
    v = sin_fijar(texto)
    if v:
        return f"El proceso {arch} usa acciones de terceros sin versión fija ({', '.join(v[:3])}); conviene fijar una versión."
    return None


def run(ctx):
    return util_t7c.por_workflow(NOMBRE, "fijar", evaluar, ctx)
