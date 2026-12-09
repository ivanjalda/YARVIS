"""Motor: avisa de los procesos automáticos (workflows) que han fallado las 3 últimas veces seguidas."""
from motores import comun, util_t4

NOMBRE = "fallos_seguidos"
FUNCION = "Avisa de los procesos automáticos de cada repo cuyas 3 últimas ejecuciones terminadas han fallado"
METRICA = "procesos automáticos con 3 fallos seguidos"
CADA_HORAS = 3
SEGUIDOS = 3
IGNORAR = ("skipped", "cancelled", "neutral", "stale", None)


def run(ctx):
    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/actions/runs?per_page=30")
        if c != 200 or not isinstance(d, dict) or not isinstance(d.get("workflow_runs"), list):
            return {"cargo": False}
        runs = [r for r in d["workflow_runs"]
                if isinstance(r, dict) and r.get("status") == "completed" and r.get("conclusion") not in IGNORAR]
        runs.sort(key=lambda r: r.get("created_at") or "", reverse=True)
        por = {}
        for r in runs:
            por.setdefault(r.get("name") or "sin nombre", []).append(r.get("conclusion"))
        problemas = {}
        for nombre, res in por.items():
            if len(res) >= SEGUIDOS and all(x == "failure" for x in res[:SEGUIDOS]):
                problemas["fallo:" + nombre] = f"El proceso «{nombre}» ha fallado las {SEGUIDOS} últimas veces; conviene revisarlo."
        return {"cargo": True, "problemas": problemas}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx), que="repos")
