"""Motor: informa de los workflows con tareas (jobs) sin tiempo máximo (timeout-minutes)."""
from motores import comun, util_t4, util_t5a

NOMBRE = "workflows_sin_timeout"
FUNCION = "Lee los procesos automáticos de cada repo e informa de los que tienen tareas sin tiempo máximo"
METRICA = "workflows con tareas sin timeout-minutes"
CADA_HORAS = 24


def run(ctx):
    def comprobar(n):
        repo = n["repo"]
        c, d = comun.gh(f"/repos/{repo}/contents/.github/workflows")
        if c == 404:
            return {"cargo": True, "problemas": {}}
        if c != 200 or not isinstance(d, list):
            return {"cargo": False}
        problemas = {}
        for a in d:
            nombre = a.get("name", "") if isinstance(a, dict) else ""
            if not nombre.endswith((".yml", ".yaml")):
                continue
            texto = util_t5a.contenido(repo, ".github/workflows/" + nombre)
            if not texto:
                continue
            falta = util_t5a.sin_timeout(texto)
            if falta:
                problemas["wf:" + nombre] = f"El proceso {nombre} tiene tareas sin tiempo máximo ({', '.join(falta[:4])})."
        return {"cargo": True, "problemas": problemas}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx, True), que="repos", solo_nuevas=True)
