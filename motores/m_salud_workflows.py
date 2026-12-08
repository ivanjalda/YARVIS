"""Motor: salud de los workflows de GitHub Actions de todos los negocios."""
import os

from motores import comun, negocios

NOMBRE = "salud_workflows"
FUNCION = "Mira la última ejecución de cada workflow de cada repo y avisa de fallos nuevos y de los que se arreglan"
METRICA = "workflows en fallo"
CADA_HORAS = 1

MALOS = ("failure", "timed_out", "startup_failure")


def _ruta():
    return os.path.join(comun.ESTADO, NOMBRE + "_datos.json")


def _repos():
    vistos, res = set(), []
    for n in negocios.NEGOCIOS:
        if n["repo"] not in vistos:
            vistos.add(n["repo"])
            res.append(n)
    return res


def run(ctx):
    previo = comun.leer_json(_ruta(), {}) or {}
    antes = dict(previo.get("fallos", {}))
    ahora_fallos, total_wf, errores, repos_ok = {}, 0, [], 0
    for n in _repos():
        repo = n["repo"]
        try:
            c, d = comun.gh(f"/repos/{repo}/actions/runs?per_page=50")
        except Exception as e:
            c, d = 0, str(e)
        if c != 200 or not isinstance(d, dict):
            errores.append(repo.split("/")[-1])
            for k, v in antes.items():  # conservar lo que ya sabíamos de este repo
                if k.startswith(repo + "|"):
                    ahora_fallos[k] = v
            continue
        repos_ok += 1
        vistos = set()
        for r in d.get("workflow_runs", []):
            if r.get("status") != "completed":
                continue
            wid = r.get("workflow_id") or r.get("name")
            if wid in vistos:
                continue
            vistos.add(wid)
            total_wf += 1
            if r.get("conclusion") in MALOS:
                ahora_fallos[f"{repo}|{r.get('name', wid)}"] = r.get("html_url", "")
    if repos_ok == 0:
        return {"ok": False, "metrica": 0, "detalle": "No pude consultar GitHub (sin conexión o sin permiso)", "avisos": []}
    nuevos = sorted(k for k in ahora_fallos if k not in antes)
    arreglados = sorted(k for k in antes if k not in ahora_fallos)

    def _txt(k):
        repo, wf = k.split("|", 1)
        return f"{repo.split('/')[-1]} → {wf}"

    avisos = []
    if nuevos:
        avisos.append("Hay tareas automáticas nuevas con fallo: " + "; ".join(_txt(k) for k in nuevos[:8])
                      + (f" (y {len(nuevos) - 8} más)" if len(nuevos) > 8 else ""))
    if arreglados:
        avisos.append("Se han arreglado y vuelven a verde: " + "; ".join(_txt(k) for k in arreglados[:8]))
    if not ctx.get("seco"):
        comun.guardar_json(_ruta(), {"fallos": ahora_fallos, "ultima": comun.iso()})
    det = f"{len(ahora_fallos)} workflows en fallo de {total_wf} revisados en {repos_ok} repos"
    if errores:
        det += f"; sin acceso a {len(errores)} repos ({', '.join(errores[:4])})"
    return {"ok": True, "metrica": len(ahora_fallos), "detalle": det, "avisos": avisos}
