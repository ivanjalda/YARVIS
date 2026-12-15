"""Motor: avisa de propuestas de IA de respaldo que llevan más de 48 h sin revisar."""
import datetime as dt
import glob
import os
import re

from motores import comun, util_t6e

NOMBRE = "propuestas_viejas"
FUNCION = "Busca en noche/propuestas las que siguen «SIN REVISAR» pasadas 48 horas y avisa de las más viejas"
METRICA = "propuestas sin revisar con más de 48 h"
CADA_HORAS = 6
HORAS = 48


def _estado(texto):
    for l in texto.splitlines()[:25]:
        if re.search(r"\bEstado\s*:", l, re.I):
            return l
    return ""


def _momento(carpeta, archivo):
    """Hora (UTC) según el nombre de la carpeta AAAA-MM-DD y el HHMM del archivo; sin hora cuenta como fin del día."""
    try:
        dia = dt.datetime.strptime(carpeta, "%Y-%m-%d")
    except ValueError:
        return None
    m = re.match(r"^(\d{2})(\d{2})(?!\d)", archivo)
    hh, mm = (int(m.group(1)), int(m.group(2))) if m else (23, 59)
    if hh > 23 or mm > 59:
        hh, mm = 23, 59
    local = dia.replace(hour=hh, minute=mm, tzinfo=dt.timezone(dt.timedelta(hours=1)))
    return local.astimezone(dt.timezone.utc)


def run(ctx):
    base = os.path.join(comun.RAIZ, "noche", "propuestas")
    extra = comun.leer_json(os.path.join(comun.RAIZ, "respaldo", "revisadas.json"), []) or []
    marcadas = set(extra if isinstance(extra, list) else [])
    ahora = comun.ahora()
    total, viejas = 0, []
    for ruta in sorted(glob.glob(os.path.join(base, "*", "*.md"))):
        archivo = os.path.basename(ruta)
        if archivo.upper().startswith("LEEME"):
            continue
        rel = os.path.relpath(ruta, comun.RAIZ).replace(os.sep, "/")
        try:
            with open(ruta, encoding="utf-8") as f:
                est = _estado(f.read())
        except Exception:  # noqa: BLE001
            continue
        total += 1
        if "SIN REVISAR" not in est.upper() or rel in marcadas:
            continue
        t = _momento(os.path.basename(os.path.dirname(ruta)), archivo)
        if t is not None and (ahora - t).total_seconds() > HORAS * 3600:
            viejas.append((t, rel))
    if total == 0:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay propuestas en noche/propuestas", "avisos": []}
    viejas.sort()
    problemas = {f"yarvis|prop:{rel}": f"La propuesta {rel} lleva más de {HORAS} horas sin revisar." for _, rel in viejas}
    det = f"{total} propuestas, {len(viejas)} sin revisar con más de {HORAS} h"
    if viejas:
        det += ": " + ", ".join(r for _, r in viejas[:5])
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"yarvis"}, ctx, det, len(viejas), "Propuestas esperando revisión:")
