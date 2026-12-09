"""Motor: avisa de los repos de negocio sin ningún commit en las últimas 48 horas."""
from motores import comun, util_t4

NOMBRE = "commits_recientes"
FUNCION = "Mira si cada repo de negocio ha tenido algún cambio (commit) en las últimas 48 h y avisa de los que se paran"
METRICA = "repos de negocio sin commits en 48 h"
CADA_HORAS = 6
HORAS = 48


def run(ctx):
    ahora = comun.ahora()

    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/commits?per_page=1")
        if c != 200 or not isinstance(d, list):
            return {"cargo": False}
        if not d:
            return {"cargo": True, "problemas": {"sin48h": "Todavía no tiene ningún cambio registrado; conviene empezar a trabajarlo."}}
        commit = d[0].get("commit", {}) if isinstance(d[0], dict) else {}
        t = (commit.get("committer") or {}).get("date") or (commit.get("author") or {}).get("date") or ""
        f = comun.desde_iso(t)
        if f is None:
            return {"cargo": False}
        horas = (ahora - f).total_seconds() / 3600
        if horas > HORAS:
            return {"cargo": True, "problemas": {"sin48h": f"Lleva {int(horas // 24)} días sin cambios; conviene darle un empujón."}}
        return {"cargo": True, "problemas": {}}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx), que="repos")
