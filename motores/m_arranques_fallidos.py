"""Motor: marca los workflows cuya última ejecución de los últimos 7 días no pudo ni arrancar (startup_failure)."""
from motores import comun, util_t6b

NOMBRE = "arranques_fallidos"
FUNCION = "Mira las ejecuciones de los últimos 7 días y marca los procesos que no pudieron arrancar (archivo de workflow inválido)"
METRICA = "procesos que no arrancan"
CADA_HORAS = 6
DIAS = 7


def run(ctx):
    limite = comun.ahora().timestamp() - DIAS * 86400

    def comprobar(n):
        repo = n["repo"]
        c, d = comun.gh(f"/repos/{repo}/actions/runs?per_page=100")
        if c != 200 or not isinstance(d, dict) or not isinstance(d.get("workflow_runs"), list):
            return {"cargo": False}
        vistos, problemas = set(), {}
        for r in d["workflow_runs"]:  # de más nueva a más vieja: solo cuenta la última de cada workflow
            if not isinstance(r, dict):
                continue
            f = comun.desde_iso(r.get("created_at", ""))
            if f is None or f.timestamp() < limite:
                continue
            wid = r.get("workflow_id") or r.get("path") or r.get("name")
            if wid in vistos:
                continue
            vistos.add(wid)
            if r.get("conclusion") == "startup_failure":
                nombre = r.get("path") or r.get("name") or str(wid)
                nombre = nombre.split("@")[0].split("/")[-1]
                problemas["arranque:" + str(nombre)] = (
                    f"El proceso {r.get('name') or nombre} no ha podido arrancar (archivo {nombre} con algún error); conviene revisarlo.")
        return {"cargo": True, "problemas": problemas}

    return util_t6b.correr(NOMBRE, comprobar, ctx, que="repos", linea_base=False)
