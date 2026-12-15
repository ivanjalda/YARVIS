"""Motor: avisa si queda poco cupo de consultas a GitHub (consultar el cupo no lo gasta)."""
from motores import comun, util_t6e

NOMBRE = "cupo_github"
FUNCION = "Mira cuántas consultas le quedan al cupo de GitHub y avisa si quedan menos de 500"
METRICA = "consultas restantes del cupo de GitHub"
CADA_HORAS = 2
MINIMO = 500


def run(ctx):
    try:
        c, d = comun.gh("/rate_limit")
    except Exception:  # noqa: BLE001
        c, d = 0, None
    core = ((d.get("resources") or {}).get("core") or {}) if c == 200 and isinstance(d, dict) else {}
    resto, limite = core.get("remaining"), core.get("limit")
    if not util_t6e.es_numero(resto):
        return {"ok": False, "metrica": 0, "avisos": [],
                "detalle": "No pude leer el cupo de GitHub (sin conexión o sin permiso); no cambio nada"}
    problemas = {}
    if resto < MINIMO and not (util_t6e.es_numero(limite) and limite < 1000):
        problemas["yarvis|cupo"] = f"Quedan {int(resto)} consultas del cupo de GitHub; conviene que los motores esperen a la próxima hora."
    det = f"Quedan {int(resto)} consultas del cupo de GitHub" + (f" de {int(limite)}" if util_t6e.es_numero(limite) else "")
    if util_t6e.es_numero(limite) and limite < 1000:
        det += " (cupo sin clave, no se avisa)"
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"yarvis"}, ctx, det, resto, "Cupo de GitHub bajo:")

