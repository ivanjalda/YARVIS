"""Motor: avisa de los procesos programados (schedule) que llevan mucho más tiempo del normal sin ejecutarse."""
from motores import comun, util_t4, util_t5a

NOMBRE = "cron_atrasados"
FUNCION = "Mira los procesos con horario (cron) de cada repo y avisa si llevan más de 3 veces su intervalo sin ejecutarse"
METRICA = "procesos programados atrasados"
CADA_HORAS = 6
VECES = 3
MINIMO_H = 3


def run(ctx):
    ahora = comun.ahora()

    def comprobar(n):
        repo = n["repo"]
        c, lista = util_t5a.workflows(repo)
        if c != 200:
            return {"cargo": False}
        problemas = {}
        for w in lista:
            ruta = w.get("path") or ""
            if not ruta or w.get("state", "active") != "active":
                continue
            texto = util_t5a.contenido(repo, ruta)
            iv = util_t5a.intervalo_workflow(texto) if texto and "schedule" in texto else None
            if not iv:
                continue
            c2, d = comun.gh(f"/repos/{repo}/actions/workflows/{w.get('id')}/runs?event=schedule&per_page=1")
            if c2 != 200 or not isinstance(d, dict) or not d.get("workflow_runs"):
                continue  # sin datos todavía: no se marca
            r = d["workflow_runs"][0]
            f = comun.desde_iso(r.get("created_at", ""))
            if f is None:
                continue
            horas = (ahora - f).total_seconds() / 3600
            if horas > max(VECES * iv, MINIMO_H):
                nombre = w.get("name") or ruta
                problemas["cron:" + ruta.split("/")[-1]] = (
                    f"El proceso «{nombre}» debería correr {util_t5a.describir(iv)} y lleva {int(horas)} horas sin hacerlo; conviene revisarlo.")
        return {"cargo": True, "problemas": problemas}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx, True), que="repos")
