"""Motor: marca los horarios (cron) que corren más de una vez cada 5 minutos."""
from motores import util_t5a, util_t7c

NOMBRE = "cron_frecuente"
FUNCION = "Mira los horarios (cron) de los procesos de cada repo y marca los que corren más a menudo que cada 5 minutos"
METRICA = "procesos con horario demasiado frecuente"
CADA_HORAS = 24
MINIMO_MIN = 5


def _campo(txt):
    """Conjunto de minutos (0-59) que cubre el campo de minutos de un cron, o None si no se entiende."""
    res = set()
    for parte in txt.split(","):
        paso = 1
        if "/" in parte:
            parte, p = parte.split("/", 1)
            if not p.isdigit() or int(p) < 1:
                return None
            paso = int(p)
        if parte == "*":
            a, b = 0, 59
        elif "-" in parte:
            x, y = parte.split("-", 1)
            if not (x.isdigit() and y.isdigit()):
                return None
            a, b = int(x), int(y)
        elif parte.isdigit():
            a = int(parte)
            b = 59 if paso > 1 else a
        else:
            return None
        if a > b or b > 59:
            return None
        res.update(range(a, b + 1, paso))
    return res


def muy_frecuente(expr):
    """True si el cron corre, de media, más de una vez cada 5 minutos (13 o más minutos distintos por hora)."""
    f = (expr or "").split()
    if len(f) < 5:
        return False
    mins = _campo(f[0])
    return bool(mins) and len(mins) > 60 // MINIMO_MIN


def evaluar(arch, texto):
    malos = [c for c in util_t5a.crons(texto) if muy_frecuente(c)]
    if malos:
        return (f"El proceso {arch} tiene un horario muy frecuente ({malos[0]}); GitHub no garantiza menos de 5 minutos, "
                "conviene espaciarlo.")
    return None


def run(ctx):
    return util_t7c.por_workflow(NOMBRE, "cron", evaluar, ctx)
