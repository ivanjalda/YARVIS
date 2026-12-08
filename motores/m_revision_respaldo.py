"""Motor: lleva la lista de lo hecho por las IA de respaldo que Claude aún no ha revisado."""
import os
import re

from motores import comun

NOMBRE = "revision_respaldo"
FUNCION = "Mantiene respaldo/pendiente_revision.json con lo de las IA de respaldo sin revisar y avisa si algo salió sin revisión"
METRICA = "propuestas de IA de respaldo pendientes de revisar"
CADA_HORAS = 2

REVISADO = re.compile(r"(REVISAD[OA]|APLICAD[OA]|DESCARTAD[OA])", re.I)


def _estado_linea(texto):
    for l in texto.splitlines()[:25]:
        if re.search(r"\bEstado\s*:", l, re.I):
            return l
    return ""


def run(ctx):
    base = os.path.join(comun.RAIZ, "noche", "propuestas")
    extra = comun.leer_json(os.path.join(comun.RAIZ, "respaldo", "revisadas.json"), []) or []
    marcadas = set(extra if isinstance(extra, list) else [])
    pend, sin_revisar_publicado, total = [], [], 0
    if not os.path.isdir(base):
        return {"ok": False, "metrica": None, "detalle": "no existe la carpeta noche/propuestas", "avisos": []}
    for dirpath, _, archivos in os.walk(base):
        for a in sorted(archivos):
            if not a.endswith(".md") or a.upper().startswith("LEEME"):
                continue
            ruta = os.path.join(dirpath, a)
            rel = os.path.relpath(ruta, comun.RAIZ).replace(os.sep, "/")
            try:
                with open(ruta, encoding="utf-8") as f:
                    t = f.read()
            except Exception:
                continue
            total += 1
            est = _estado_linea(t)
            revisado = (rel in marcadas) or (bool(REVISADO.search(est)) and "SIN REVISAR" not in est.upper())
            if revisado:
                continue
            m = re.search(r"IA de respaldo \*\*(.+?)\*\*", t)
            c = re.search(r"^#\s*Propuesta\s*·\s*(.+?)\s*·\s*(\w+)", t, re.M)
            pend.append({"ruta": rel, "negocio": c.group(1) if c else "", "tarea": c.group(2) if c else "",
                         "ia": m.group(1) if m else "", "fecha": os.path.basename(dirpath)})
            if re.search(r"PUBLICAD[OA]", est, re.I):
                sin_revisar_publicado.append(rel)
    pend.sort(key=lambda x: x["ruta"])
    if not ctx.get("seco"):
        comun.guardar_json(os.path.join(comun.RAIZ, "respaldo", "pendiente_revision.json"),
                           {"actualizado": comun.iso(), "total": len(pend), "pendientes": pend})
    ruta_m = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    mem = comun.leer_json(ruta_m, {}) or {}
    ya = set(mem.get("avisados", []))
    avisos = []
    nuevos = [r for r in sin_revisar_publicado if r not in ya]
    if nuevos:
        avisos.append("Algo hecho por una IA de respaldo figura como publicado SIN revisión de Claude: "
                      + ", ".join(nuevos[:3]) + ". Hay que revisarlo cuanto antes.")
    comun.guardar_json(ruta_m, {"avisados": sorted(ya | set(sin_revisar_publicado)), "actualizado": comun.iso()})
    return {"ok": True, "metrica": len(pend),
            "detalle": f"{len(pend)} sin revisar de {total} propuestas de respaldo", "avisos": avisos}
