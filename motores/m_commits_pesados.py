"""Motor: avisa de archivos de más de 10 MB añadidos en los commits de las últimas 24 h."""
import datetime as dt
import urllib.parse

from motores import comun, util_t4

NOMBRE = "commits_pesados"
FUNCION = "Mira los commits de las últimas 24 h y avisa de archivos nuevos de más de 10 MB"
METRICA = "archivos pesados nuevos (más de 10 MB)"
CADA_HORAS = 12
MAX_BYTES = 10 * 1024 * 1024
MAX_COMMITS = 10
MAX_CONSULTAS = 15


def run(ctx):
    desde = comun.iso(comun.ahora() - dt.timedelta(hours=24))

    def comprobar(n):
        repo = n["repo"]
        c, d = comun.gh(f"/repos/{repo}/commits?since={desde}&per_page=30")
        if c != 200 or not isinstance(d, list):
            return {"cargo": False}
        problemas = {}
        for com in d[:MAX_COMMITS]:
            sha = com.get("sha") if isinstance(com, dict) else None
            if not sha:
                continue
            c2, det = comun.gh(f"/repos/{repo}/commits/{sha}")
            if c2 != 200 or not isinstance(det, dict):
                continue  # ante la duda, no se marca
            consultas = 0
            for f in det.get("files") or []:
                if not isinstance(f, dict) or f.get("status") != "added":
                    continue
                nombre = f.get("filename") or ""
                tam = f.get("size")
                if not isinstance(tam, int):
                    if f.get("patch") and (f.get("changes") or 0) < 20000:
                        continue  # texto pequeño
                    if consultas >= MAX_CONSULTAS:
                        continue
                    consultas += 1
                    c3, info = comun.gh(f"/repos/{repo}/contents/{urllib.parse.quote(nombre)}?ref={sha}")
                    tam = info.get("size") if c3 == 200 and isinstance(info, dict) else None
                if isinstance(tam, int) and tam > MAX_BYTES:
                    problemas[f"pesado:{sha[:7]}:{nombre}"] = (
                        f"El archivo {nombre} ({tam // (1024 * 1024)} MB) se añadió en el cambio {sha[:7]}; conviene no subir archivos tan grandes.")
        return {"cargo": True, "problemas": problemas}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx, True), que="repos", solo_nuevas=True)
