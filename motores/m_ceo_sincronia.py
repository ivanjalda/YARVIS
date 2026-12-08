"""Motor: vigila que el informe del CEO se siga actualizando y cuántos negocios no están en verde."""
import os
import re
import datetime as dt

from motores import comun

NOMBRE = "ceo_sincronia"
FUNCION = "Comprueba que estado/INFORME.md del CEO se actualiza cada pocas horas y lee «N de M en verde»"
METRICA = "negocios que no están en verde"
CADA_HORAS = 3
REPO = "ivanjalda/CEO-Community16"
RUTA = "estado/INFORME.md"
MAX_HORAS = 3.25


def _fecha_ultimo_cambio():
    c, d = comun.gh(f"/repos/{REPO}/commits?path={RUTA}&per_page=1")
    if c == 200 and isinstance(d, list) and d:
        t = ((d[0].get("commit") or {}).get("committer") or {}).get("date", "")
        try:
            return dt.datetime.strptime(t, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        except Exception:
            return None
    return None


def run(ctx):
    texto = comun.raw(REPO, RUTA)
    if not texto:
        return {"ok": False, "metrica": None, "detalle": "no pude leer el informe del CEO", "avisos": []}
    m = re.search(r"(\d+)\s+de\s+(\d+)\s+en\s+verde", texto, re.I)
    if not m:
        return {"ok": False, "metrica": None, "detalle": "el informe no trae la línea «N de M en verde»", "avisos": []}
    verde, total = int(m.group(1)), int(m.group(2))
    fuera = max(total - verde, 0)
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    mem = comun.leer_json(ruta, {}) or {}
    avisos = []
    cambio = _fecha_ultimo_cambio()
    parado = False
    if cambio is not None:
        horas = (comun.ahora() - cambio).total_seconds() / 3600
        parado = horas > MAX_HORAS
        if parado and not mem.get("parado"):
            avisos.append(f"El informe del CEO no se actualiza desde hace {int(horas)} horas. Conviene mirar si el CEO sigue trabajando.")
    prev = mem.get("fuera")
    if prev is not None and fuera > prev:
        avisos.append(f"Ahora hay {fuera} negocios que no están en verde (antes {prev}).")
    comun.guardar_json(ruta, {"parado": parado, "fuera": fuera, "actualizado": comun.iso()})
    det = f"{verde} de {total} en verde" + (" · informe parado" if parado else "")
    return {"ok": True, "metrica": fuera, "detalle": det, "avisos": avisos}
