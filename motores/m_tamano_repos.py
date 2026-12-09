"""Motor: tamaño de cada repositorio y crecimiento diario."""
from motores import comun, util_negocio as u

NOMBRE = "tamano_repos"
FUNCION = "Mide el tamaño de cada repo y su crecimiento diario; avisa si crece más de un 20 % en un día o pasa de 900 MB"
METRICA = "repos de más de 900 MB"
CADA_HORAS = 24

LIMITE_KB = 900 * 1024
CRECE = 0.20
MIN_SALTO_KB = 2048  # evita avisar por repos diminutos que doblan de tamaño con 100 KB


def run(ctx):
    previo = u.memoria(NOMBRE)
    antes = dict((previo or {}).get("tam", {}))
    tam, errores, repos_ok = {}, [], 0
    for n in u.repos():
        repo = n["repo"]
        try:
            c, d = comun.gh(f"/repos/{repo}")
        except Exception:
            c, d = 0, None
        if c != 200 or not isinstance(d, dict) or not isinstance(d.get("size"), (int, float)):
            errores.append(u.corto(repo))
            if repo in antes:
                tam[repo] = antes[repo]
            continue
        repos_ok += 1
        tam[repo] = int(d["size"])
    fallo = u.sin_red(repos_ok)
    if fallo:
        return fallo
    avisos = []
    for repo, kb in sorted(tam.items()):
        ant = antes.get(repo)
        if ant is None:
            continue
        if ant > 0 and kb - ant >= MIN_SALTO_KB and (kb - ant) / ant > CRECE:
            avisos.append(f"{u.corto(repo)} ha crecido un {round((kb - ant) * 100 / ant)} % en un día ({ant // 1024} MB a {kb // 1024} MB)")
        if kb > LIMITE_KB >= ant:
            avisos.append(f"{u.corto(repo)} pasa de 900 MB ({kb // 1024} MB); el límite práctico de GitHub Pages es de 1 GB")
    u.guardar(NOMBRE, {"tam": tam}, ctx)
    grandes = [r for r, kb in tam.items() if kb > LIMITE_KB]
    mayor = max(tam.items(), key=lambda x: x[1])
    det = f"{len(grandes)} repos de más de 900 MB; el mayor es {u.corto(mayor[0])} con {mayor[1] // 1024} MB"
    if errores:
        det += f"; sin acceso a {len(errores)} repos"
    return {"ok": True, "metrica": len(grandes), "detalle": det, "avisos": avisos[:8]}
