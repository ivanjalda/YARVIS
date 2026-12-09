"""Motor: workflows apagados (GitHub los desactiva solo tras 60 días sin actividad)."""
from motores import comun, util_negocio as u

NOMBRE = "workflows_desactivados"
FUNCION = "Busca workflows en estado disabled_* en cada repo (GitHub los apaga tras 60 días sin actividad) y avisa de los nuevos"
METRICA = "workflows desactivados"
CADA_HORAS = 24


def run(ctx):
    previo = u.memoria(NOMBRE)
    antes = dict((previo or {}).get("lista", {}))
    lista, errores, repos_ok = {}, [], 0
    for n in u.repos():
        repo = n["repo"]
        try:
            c, d = comun.gh(f"/repos/{repo}/actions/workflows?per_page=100")
        except Exception:
            c, d = 0, None
        if c != 200 or not isinstance(d, dict) or not isinstance(d.get("workflows"), list):
            errores.append(u.corto(repo))
            for k, v in antes.items():
                if k.startswith(repo + "|"):
                    lista[k] = v
            continue
        repos_ok += 1
        for w in d["workflows"]:
            if str(w.get("state", "")).startswith("disabled"):
                lista[f"{repo}|{w.get('name', w.get('id'))}"] = w.get("state")
    fallo = u.sin_red(repos_ok)
    if fallo:
        return fallo
    nuevos = sorted(k for k in lista if k not in antes)
    avisos = []
    if nuevos:
        partes = [f"{u.corto(k.split('|', 1)[0])} → {k.split('|', 1)[1]}" for k in nuevos[:8]]
        avisos.append("Tareas automáticas apagadas (hay que reactivarlas): " + "; ".join(partes)
                      + (f" (y {len(nuevos) - 8} más)" if len(nuevos) > 8 else ""))
    u.guardar(NOMBRE, {"lista": lista}, ctx)
    det = f"{len(lista)} workflows desactivados en {repos_ok} repos revisados"
    if errores:
        det += f"; sin acceso a {len(errores)} repos"
    return {"ok": True, "metrica": len(lista), "detalle": det, "avisos": avisos}
