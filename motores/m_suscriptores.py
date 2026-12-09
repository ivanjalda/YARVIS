"""Motor: suscriptores de cada negocio (solo cifras, sin datos personales)."""
from motores import comun, util_negocio as u

NOMBRE = "suscriptores"
FUNCION = "Cuenta los suscriptores que ya guardan los repos de cada negocio y avisa de altas nuevas (solo cifras)"
METRICA = "suscriptores totales"
CADA_HORAS = 12

PATRONES = ["data/suscriptores*.json", "data/kit*.json", "yarvis/estado.json"]
CLAVES = ("suscriptores", "subscribers", "suscripciones", "altas", "usuarios", "total_suscriptores", "total", "count")
CLAVES_ESTADO = ("suscriptores", "subscribers", "total_suscriptores")


def contar(obj, claves=CLAVES):
    if isinstance(obj, list):
        return len(obj)
    if isinstance(obj, dict):
        for k in claves:
            v = obj.get(k)
            if isinstance(v, (list, dict)):
                return len(v)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                return int(v)
    return None


def run(ctx):
    previo = u.memoria(NOMBRE)
    antes = dict((previo or {}).get("totales", {}))
    totales, errores, repos_ok = {}, [], 0
    for n in u.repos():
        repo = n["repo"]
        rutas = u.arbol(repo)
        if rutas is None:
            errores.append(u.corto(repo))
            if repo in antes:
                totales[repo] = antes[repo]
            continue
        repos_ok += 1
        cifras = []
        for ruta in u.filtrar(rutas, PATRONES):
            obj = u.json_repo(repo, ruta)
            v = contar(obj, CLAVES_ESTADO if ruta.endswith("estado.json") else CLAVES)
            if v is not None:
                cifras.append(v)
        if cifras:
            totales[repo] = max(cifras)  # max y no suma: varios archivos pueden repetir la misma lista
    fallo = u.sin_red(repos_ok)
    if fallo:
        return fallo
    avisos = []
    if previo is not None:
        for repo, t in sorted(totales.items()):
            dif = t - antes.get(repo, 0)
            if dif > 0:
                avisos.append(f"{u.corto(repo)}: {dif} suscriptores nuevos (total {t})")
    u.guardar(NOMBRE, {"totales": totales}, ctx)
    total = sum(totales.values())
    det = f"{total} suscriptores en {len(totales)} negocios con datos"
    if errores:
        det += f"; sin acceso a {len(errores)} repos"
    return {"ok": True, "metrica": total, "detalle": det, "avisos": avisos[:8]}
