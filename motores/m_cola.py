"""Motor: lee la tabla «Cola» de noche/plan.md y vigila las tareas «en curso» paradas."""
import hashlib
import os
import re

from motores import comun

NOMBRE = "cola"
FUNCION = "Cuenta pendiente, en curso y hecho de la cola y avisa de tareas en curso paradas más de 12 h"
METRICA = "tareas pendientes en la cola"
CADA_HORAS = 6
HORAS_PARADA = 12


def _leer(ctx):
    try:
        with open(os.path.join(comun.RAIZ, "noche", "plan.md"), encoding="utf-8") as f:
            return f.read()
    except Exception:
        pass
    try:
        return comun.raw(ctx.get("repo", "ivanjalda/YARVIS"), "noche/plan.md")
    except Exception:
        return None


def _clasificar(estado):
    e = estado.strip().lower()
    if e.startswith("en curso"):
        return "en curso"
    if e.startswith(("pendiente", "en espera", "a medias", "por hacer")):
        return "pendiente"
    if "hecho" in e or "hecha" in e:
        return "hecho"
    return "pendiente"


def _filas(texto):
    filas, dentro = [], False
    for l in texto.splitlines():
        if l.startswith("## "):
            if dentro:
                break
            dentro = l.startswith("## Cola")
            continue
        if not dentro or not l.startswith("|"):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) < 4 or c[0] in ("#", "") or set(c[0]) <= set("-: "):
            continue
        filas.append({"id": c[0], "tarea": c[1], "repo": c[2], "estado": " | ".join(c[3:])})
    return filas


def run(ctx):
    texto = _leer(ctx)
    if not texto:
        return {"ok": False, "metrica": None, "detalle": "no pude leer noche/plan.md", "avisos": []}
    filas = _filas(texto)
    if not filas:
        return {"ok": False, "metrica": None, "detalle": "no encontré la tabla de la cola", "avisos": []}
    cuenta = {"pendiente": 0, "en curso": 0, "hecho": 0}
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    mem = comun.leer_json(ruta, {}) or {}
    curso_prev = mem.get("en_curso", {})
    curso, avisos = {}, []
    ahora = comun.ahora()
    for f in filas:
        k = _clasificar(f["estado"])
        cuenta[k] += 1
        if k != "en curso":
            continue
        h = hashlib.sha1(f["estado"].encode("utf-8")).hexdigest()[:12]
        p = curso_prev.get(f["id"])
        if p and p.get("hash") == h:
            reg = p
        else:
            reg = {"hash": h, "desde": comun.iso(ahora), "avisado": False}
        desde = comun.desde_iso(reg["desde"]) or ahora
        if not reg.get("avisado") and (ahora - desde).total_seconds() > HORAS_PARADA * 3600:
            reg["avisado"] = True
            avisos.append(f"La tarea {f['id']} ({f['tarea'][:60]}) lleva más de {HORAS_PARADA} horas «en curso» sin cambios.")
        curso[f["id"]] = reg
    comun.guardar_json(ruta, {"en_curso": curso, "actualizado": comun.iso(ahora)})
    return {"ok": True, "metrica": cuenta["pendiente"],
            "detalle": f"{cuenta['pendiente']} pendientes, {cuenta['en curso']} en curso, {cuenta['hecho']} hechas",
            "avisos": avisos}
