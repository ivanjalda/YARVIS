"""Motor: busca en los registros de ejecuciones fallidas señales de llaves caducadas (nunca muestra claves)."""
import os
import re
import datetime as dt

from motores import comun

NOMBRE = "tokens_caducados"
FUNCION = "Revisa ejecuciones fallidas recientes y detecta señales de llaves o tokens caducados"
METRICA = "repos con señales de llave caducada"
CADA_HORAS = 6

try:
    from motores.negocios import NEGOCIOS
except Exception:
    NEGOCIOS = [{"nombre": r, "repo": "ivanjalda/" + r, "dominio": ""} for r in [
        "dazmond-store", "dazpremiumfit-store", "DAZ-Premium-Fit-Performance", "Vamont-Academy",
        "nexus-market-scanner", "sports-edge", "Aprende-Idiomas", "LotoLab", "Rastreador-de-Precios",
        "Visados", "EXAM-ANALITICS", "Talento-Vocal", "agente-tiendas", "YARVIS", "CEO-Community16"]]

FUERTE = re.compile(r"\b401\b|unauthorized|bad credentials", re.I)
TOKEN = re.compile(r"token", re.I)
MALO = re.compile(r"expired|invalid|revoked|not valid|denied|caducad|rejected|failed", re.I)
VENTANA_H = 24


def _senal(log):
    for linea in log.splitlines():
        if FUERTE.search(linea):
            return True
        if TOKEN.search(linea) and MALO.search(linea):
            return True
    return False


def run(ctx):
    limite = comun.ahora() - dt.timedelta(hours=VENTANA_H)
    con_senal, revisados, errores = [], 0, 0
    vistos = set()
    for n in NEGOCIOS:
        repo = n.get("repo", "")
        if not repo or repo in vistos:
            continue
        vistos.add(repo)
        try:
            c, d = comun.gh(f"/repos/{repo}/actions/runs?status=failure&per_page=5")
            if c != 200 or not isinstance(d, dict):
                errores += 1
                continue
            revisados += 1
            hay = False
            for r in (d.get("workflow_runs") or [])[:3]:
                f = comun.desde_iso(r.get("created_at", ""))
                if f and f < limite:
                    continue
                c2, j = comun.gh(f"/repos/{repo}/actions/runs/{r.get('id')}/jobs")
                if c2 != 200 or not isinstance(j, dict):
                    continue
                for job in (j.get("jobs") or []):
                    if job.get("conclusion") != "failure":
                        continue
                    try:
                        c3, log = comun.gh(f"/repos/{repo}/actions/jobs/{job.get('id')}/logs")
                    except Exception:
                        continue
                    if c3 == 200 and isinstance(log, str) and _senal(log):
                        hay = True
                        break
                if hay:
                    break
            if hay:
                con_senal.append(repo)
        except Exception:
            errores += 1
    if revisados == 0:
        return {"ok": False, "metrica": None, "detalle": "no pude leer ningún repositorio", "avisos": []}
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    mem = comun.leer_json(ruta, {}) or {}
    previos = set(mem.get("con_senal", []))
    avisos = [f"En {r} una ejecución falló con señales de llave caducada (error 401 o sin permiso). El arreglo va en autorizaciones."
              for r in sorted(set(con_senal) - previos)]
    comun.guardar_json(ruta, {"con_senal": sorted(con_senal), "actualizado": comun.iso()})
    return {"ok": True, "metrica": len(con_senal),
            "detalle": f"{len(con_senal)} repos con señales en {revisados} revisados" + (f" ({errores} sin leer)" if errores else ""),
            "avisos": avisos}
