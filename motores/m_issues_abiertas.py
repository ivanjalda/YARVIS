"""Motor: issues abiertas (sin contar PR) en los repos de los negocios."""
from motores import comun, util_negocio as u

NOMBRE = "issues_abiertas"
FUNCION = "Cuenta las issues abiertas (sin PR) de cada repo, sobre todo las creadas por motores; resume solo si cambia la lista"
METRICA = "issues abiertas"
CADA_HORAS = 12


def _de_motor(i):
    us = i.get("user") or {}
    return us.get("type") == "Bot" or str(us.get("login", "")).endswith("[bot]")


def run(ctx):
    previo = u.memoria(NOMBRE)
    antes = dict((previo or {}).get("lista", {}))
    lista, errores, repos_ok = {}, [], 0
    for n in u.repos():
        repo = n["repo"]
        try:
            c, d = comun.gh(f"/repos/{repo}/issues?state=open&per_page=100")
        except Exception:
            c, d = 0, None
        if c != 200 or not isinstance(d, list):
            errores.append(u.corto(repo))
            for k, v in antes.items():
                if k.startswith(u.corto(repo) + "#"):
                    lista[k] = v
            continue
        repos_ok += 1
        for i in d:
            if not isinstance(i, dict) or i.get("pull_request"):
                continue
            lista[f"{u.corto(repo)}#{i.get('number')}"] = {"motor": _de_motor(i), "titulo": str(i.get("title", ""))[:60]}
    fallo = u.sin_red(repos_ok)
    if fallo:
        return fallo
    de_motor = sum(1 for v in lista.values() if v.get("motor"))
    avisos = []
    if set(lista) != set(antes):
        if lista:
            por_repo = {}
            for k in lista:
                por_repo[k.split("#")[0]] = por_repo.get(k.split("#")[0], 0) + 1
            top = ", ".join(f"{r} ({c})" for r, c in sorted(por_repo.items(), key=lambda x: -x[1])[:6])
            avisos.append(f"Issues abiertas: {len(lista)}, de motores: {de_motor}. Repos: {top}")
        else:
            avisos.append("Ya no queda ninguna issue abierta")
    u.guardar(NOMBRE, {"lista": lista}, ctx)
    det = f"{len(lista)} issues abiertas ({de_motor} creadas por motores)"
    if errores:
        det += f"; sin acceso a {len(errores)} repos"
    return {"ok": True, "metrica": len(lista), "detalle": det, "avisos": avisos}
