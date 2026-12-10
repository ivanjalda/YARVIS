"""Motor: comprueba que respaldo.yml de YARVIS se ejecuta con la frecuencia esperada."""
import datetime as dt

from motores import comun, util_negocio, util_t6a

NOMBRE = "respaldo_frecuencia"
FUNCION = "Cuenta las ejecuciones de respaldo.yml de YARVIS en 24 h y avisa si son menos de 6 o si la última tiene más de 6 h"
METRICA = "ejecuciones de respaldo.yml en las últimas 24 h"
CADA_HORAS = 6
MINIMO = 6
HORAS_ULTIMA = 6


def run(ctx):
    repo = util_t6a.repo_yarvis(ctx)
    pref = util_t6a.prefijo_yarvis(ctx)
    ahora = comun.ahora()
    desde = comun.iso(ahora - dt.timedelta(hours=24))
    try:
        c, d = comun.gh(f"/repos/{repo}/actions/workflows/respaldo.yml/runs?per_page=100&created=>{desde}")
    except Exception:  # noqa: BLE001
        c, d = 0, None
    if c == 404:  # todavía no existe ese proceso: sin datos
        return {"ok": True, "metrica": 0, "avisos": [], "detalle": "Todavía no veo respaldo.yml en YARVIS; no hay nada que contar"}
    if c != 200 or not isinstance(d, dict) or not isinstance(d.get("workflow_runs"), list):
        return util_t6a.sin_red("las ejecuciones de respaldo.yml")
    fechas = [util_negocio.parse_fecha(r.get("created_at") or r.get("run_started_at"))
              for r in d["workflow_runs"] if isinstance(r, dict)]
    fechas = [f for f in fechas if f]
    n = len(fechas)
    problemas = {}
    if n < MINIMO:
        problemas[pref + "|pocas"] = (f"respaldo.yml solo se ha ejecutado {n} vez(veces) en 24 h (lo normal es {MINIMO} o más); "
                                      "conviene revisar su horario.")
    if fechas:
        horas = util_t6a.horas_desde(max(fechas), ahora)
        if horas > HORAS_ULTIMA:
            problemas[pref + "|parado"] = f"La última ejecución de respaldo.yml fue hace {int(horas)} horas (lo normal es menos de {HORAS_ULTIMA})."
        ult = f"; la última hace {horas:.1f} h"
    else:
        ult = "; no hay ninguna ejecución en 24 h"
    det = f"{n} ejecuciones de respaldo.yml en YARVIS en 24 h (mínimo {MINIMO}){ult}"
    return util_t6a.cerrar(NOMBRE, problemas, {pref}, ctx, {pref: "YARVIS"}, det, n)
