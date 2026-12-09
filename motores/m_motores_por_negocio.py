"""Motor: cuántos motores (workflows activos) tiene cada negocio frente al objetivo del dueño."""
from motores import comun, util_negocio as u

NOMBRE = "motores_por_negocio"
FUNCION = "Cuenta los workflows activos de cada repo frente al objetivo (mínimo 10, después 50) y avisa cuando uno cruza el 10"
METRICA = "negocios por debajo de 10 motores"
CADA_HORAS = 24

MINIMO = 10
OBJETIVO = 50


def activos(repo):
    c, d = comun.gh(f"/repos/{repo}/actions/workflows?per_page=100")
    if c != 200 or not isinstance(d, dict) or not isinstance(d.get("workflows"), list):
        return None
    return sum(1 for w in d["workflows"] if w.get("state") == "active")


def run(ctx):
    previo = u.memoria(NOMBRE)
    antes = dict((previo or {}).get("conteo", {}))
    conteo, errores, repos_ok = {}, [], 0
    for n in u.repos():
        repo = n["repo"]
        try:
            v = activos(repo)
        except Exception:
            v = None
        if v is None:
            errores.append(u.corto(repo))
            if repo in antes:
                conteo[repo] = antes[repo]
            continue
        repos_ok += 1
        conteo[repo] = v
    fallo = u.sin_red(repos_ok)
    if fallo:
        return fallo
    avisos = []
    if previo is not None:
        cruzan10 = [r for r, v in conteo.items() if v >= MINIMO and antes.get(r, 0) < MINIMO]
        cruzan50 = [r for r, v in conteo.items() if v >= OBJETIVO and antes.get(r, 0) < OBJETIVO]
        if cruzan10:
            avisos.append("Llegan a 10 motores o más: " + ", ".join(f"{u.corto(r)} ({conteo[r]})" for r in sorted(cruzan10)[:8]))
        if cruzan50:
            avisos.append("Llegan al objetivo de 50 motores: " + ", ".join(u.corto(r) for r in sorted(cruzan50)[:8]))
    u.guardar(NOMBRE, {"conteo": conteo}, ctx)
    bajo = sorted((v, u.corto(r)) for r, v in conteo.items() if v < MINIMO)
    det = f"{len(bajo)} negocios por debajo de {MINIMO} motores de {len(conteo)} revisados"
    if bajo:
        det += ". Más bajos: " + ", ".join(f"{n} ({v})" for v, n in bajo[:5])
    if errores:
        det += f"; sin acceso a {len(errores)} repos"
    return {"ok": True, "metrica": len(bajo), "detalle": det, "avisos": avisos}
