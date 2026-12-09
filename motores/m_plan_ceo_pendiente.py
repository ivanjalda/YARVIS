"""Motor: cuenta los puntos de PLAN-CEO.md que todavía no tienen marca de hecho."""
import base64
import re

from motores import comun, util_t4

NOMBRE = "plan_ceo_pendiente"
FUNCION = "Cuenta los puntos de PLAN-CEO.md sin marca de hecho (✅ o «hecho») y avisa si aparecen puntos nuevos"
METRICA = "puntos pendientes del plan del CEO"
CADA_HORAS = 12
REPO = "ivanjalda/CEO-Community16"
RUTA = "PLAN-CEO.md"
PUNTO = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(?:\[( |x|X)\]\s*)?(.+)$")
HECHO = re.compile(r"✅|\bhecho\b|\bhecha\b", re.I)


def run(ctx):
    try:
        c, d = comun.gh(f"/repos/{REPO}/contents/{RUTA}")
    except Exception:  # noqa: BLE001
        c, d = 0, None
    if c != 200 or not isinstance(d, dict) or not d.get("content"):
        return {"ok": False, "metrica": None, "detalle": f"No pude leer {RUTA} de {REPO.split('/')[-1]}; no cambio nada", "avisos": []}
    try:
        texto = base64.b64decode(d["content"]).decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return {"ok": False, "metrica": None, "detalle": f"No pude entender {RUTA} de {REPO.split('/')[-1]}", "avisos": []}
    total, problemas = 0, {}
    for l in texto.splitlines():
        m = PUNTO.match(l)
        if not m:
            continue
        total += 1
        if (m.group(1) or "").lower() == "x" or HECHO.search(m.group(2)):
            continue
        limpio = " ".join(re.sub(r"[*_`]", "", m.group(2)).lower().split())
        problemas[f"plan|{util_t4.huella(limpio)}"] = f"Hay un punto nuevo pendiente en el plan del CEO: «{' '.join(re.sub(r'[*_`]', '', m.group(2)).split())[:80]}»."
    return util_t4.resultado_simple(
        NOMBRE, problemas, {"plan"}, ctx, {"plan": "Plan del CEO"},
        f"{len(problemas)} puntos pendientes de {total} en {RUTA}", len(problemas), solo_nuevas=True)
