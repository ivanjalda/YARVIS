"""Motor: avisa si hay muchas ejecuciones de YARVIS a la vez en cola o en marcha."""
from motores import comun, util_t6a, util_t6e

NOMBRE = "cola_runs_yarvis"
FUNCION = "Cuenta las ejecuciones de YARVIS en cola o en marcha y avisa si hay más de 4 a la vez"
METRICA = "ejecuciones de YARVIS en cola o en marcha"
CADA_HORAS = 2
MAXIMO = 4


def _cuenta(repo, estado):
    try:
        c, d = comun.gh(f"/repos/{repo}/actions/runs?status={estado}&per_page=1")
    except Exception:  # noqa: BLE001
        return None
    if c != 200 or not isinstance(d, dict) or not util_t6e.es_numero(d.get("total_count")):
        return None
    return int(d["total_count"])


def run(ctx):
    repo = util_t6a.repo_yarvis(ctx)
    cola, marcha = _cuenta(repo, "queued"), _cuenta(repo, "in_progress")
    if cola is None or marcha is None:
        return util_t6a.sin_red("las ejecuciones de YARVIS")
    total = cola + marcha
    problemas = {}
    if total > MAXIMO:
        problemas["yarvis|cola"] = f"Hay {total} ejecuciones de YARVIS a la vez ({cola} en cola y {marcha} en marcha); conviene dejar que terminen."
    det = f"{cola} en cola y {marcha} en marcha en YARVIS ({total} en total, aviso a partir de {MAXIMO + 1})"
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"yarvis"}, ctx, det, total, "Muchas ejecuciones a la vez:")
