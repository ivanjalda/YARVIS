"""Motor: avisa de los repos que gastan demasiados minutos de procesos automáticos en un día."""
import datetime as dt

from motores import comun, util_t4

NOMBRE = "minutos_actions"
FUNCION = "Suma los minutos de procesos automáticos de las últimas 24 h por repo y avisa de los que se disparan"
METRICA = "repos con más de 300 minutos de procesos en 24 h"
CADA_HORAS = 12
LIMITE_MIN = 300


def _fecha(t):
    return comun.desde_iso(t or "")


def run(ctx):
    desde = comun.iso(comun.ahora() - dt.timedelta(hours=24))

    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/actions/runs?per_page=100&created=>{desde}")
        if c != 200 or not isinstance(d, dict) or not isinstance(d.get("workflow_runs"), list):
            return {"cargo": False}
        total = 0.0
        for r in d["workflow_runs"]:
            if not isinstance(r, dict):
                continue
            ini, fin = _fecha(r.get("run_started_at") or r.get("created_at")), _fecha(r.get("updated_at"))
            if ini and fin and fin > ini:
                total += (fin - ini).total_seconds() / 60
        if total > LIMITE_MIN:
            return {"cargo": True, "problemas": {"minutos": f"Ha usado unos {int(total)} minutos de procesos en 24 h (límite de aviso {LIMITE_MIN}); conviene ver qué proceso se repite."}}
        return {"cargo": True, "problemas": {}}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx, True), que="repos")
