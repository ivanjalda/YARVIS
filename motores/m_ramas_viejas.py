"""Motor: cuenta ramas viejas (sin commits en 7 días y sin PR abierta). Solo informa, nunca borra."""
import os
import datetime as dt

from motores import comun

NOMBRE = "ramas_viejas"
FUNCION = "Cuenta ramas distintas de main sin commits en 7 días y sin PR abierta (solo informa)"
METRICA = "ramas viejas en todos los repos"
CADA_HORAS = 24

try:
    from motores.negocios import NEGOCIOS
except Exception:
    NEGOCIOS = [{"nombre": r, "repo": "ivanjalda/" + r, "dominio": ""} for r in [
        "dazmond-store", "dazpremiumfit-store", "DAZ-Premium-Fit-Performance", "Vamont-Academy",
        "nexus-market-scanner", "sports-edge", "Aprende-Idiomas", "LotoLab", "Rastreador-de-Precios",
        "Visados", "EXAM-ANALITICS", "Talento-Vocal", "agente-tiendas", "YARVIS", "CEO-Community16"]]

DIAS = 7


def _fecha(t):
    try:
        return dt.datetime.strptime(t, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except Exception:
        return None


def run(ctx):
    viejas, errores, repos = [], 0, 0
    limite = comun.ahora() - dt.timedelta(days=DIAS)
    vistos = set()
    for n in NEGOCIOS:
        repo = n.get("repo", "")
        if not repo or repo in vistos:
            continue
        vistos.add(repo)
        try:
            c, ramas = comun.gh(f"/repos/{repo}/branches?per_page=100")
            if c != 200 or not isinstance(ramas, list):
                errores += 1
                continue
            repos += 1
            c2, prs = comun.gh(f"/repos/{repo}/pulls?state=open&per_page=100")
            con_pr = {(p.get("head") or {}).get("ref") for p in prs} if c2 == 200 and isinstance(prs, list) else set()
            for r in ramas[:40]:
                nombre = r.get("name", "")
                if nombre in ("main", "master") or nombre in con_pr:
                    continue
                sha = (r.get("commit") or {}).get("sha", "")
                c3, com = comun.gh(f"/repos/{repo}/commits/{sha}")
                if c3 != 200 or not isinstance(com, dict):
                    continue
                f = _fecha(((com.get("commit") or {}).get("committer") or {}).get("date", ""))
                if f and f < limite:
                    viejas.append(f"{repo}:{nombre}")
        except Exception:
            errores += 1
    if repos == 0:
        return {"ok": False, "metrica": None, "detalle": "no pude leer ningún repositorio", "avisos": []}
    viejas = sorted(set(viejas))
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    mem = comun.leer_json(ruta, {}) or {}
    nuevas = [v for v in viejas if v not in set(mem.get("viejas", []))]
    avisos = []
    if nuevas and "viejas" in mem:
        avisos.append(f"Hay {len(nuevas)} rama(s) vieja(s) nueva(s) sin actividad (no se borra nada): "
                      + ", ".join(nuevas[:5]) + ("…" if len(nuevas) > 5 else "") + ".")
    comun.guardar_json(ruta, {"viejas": viejas, "actualizado": comun.iso()})
    return {"ok": True, "metrica": len(viejas),
            "detalle": f"{len(viejas)} ramas viejas en {repos} repos" + (f" ({errores} sin leer)" if errores else ""),
            "avisos": avisos}
