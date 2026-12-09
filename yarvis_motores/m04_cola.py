"""Motor 4: puntos de noche/plan.md por estado y antigüedad."""
import re
from yarvis_motores import comun

NUMERO = 4
NOMBRE = "cola"
FUNCION = "Clasifica los puntos de la cola por estado y mide cuánto llevan en ese estado (aprende el día en que cambian)"


def clasificar(estado):
    e = comun.sin_acentos(estado.lower())
    ini = e[:90]
    if e.startswith("en espera"):
        return "espera"
    if e.startswith("pendiente"):
        return "pendiente"
    if "en curso" in ini:
        return "en_curso"
    if e.startswith("a medias") or "a medias" in ini:
        return "a_medias"
    if e.startswith("hecho") or e.startswith("vuelta") or " hecho" in ini or "hecha" in ini:
        return "hecho"
    return "otro"


def run(ctx):
    txt = ctx.local("noche/plan.md")
    filas = comun.filas_cola(txt)
    if not filas:
        return {"ok": False, "metrica": 0, "resumen": "No encontré la tabla de la cola en noche/plan.md", "datos": {}, "avisos": []}
    mem = ctx.memoria(NOMBRE)
    cambios = dict(mem.get("desde", {}))
    cuentas, detalle, avisos = {}, [], []
    for f in filas:
        c = clasificar(f["estado"])
        cuentas[c] = cuentas.get(c, 0) + 1
        prev = cambios.get(f["punto"])
        if not prev or prev.get("estado") != c:
            cambios[f["punto"]] = {"estado": c, "desde": comun.iso()}
        edad = comun.horas_desde(cambios[f["punto"]]["desde"])
        detalle.append({"punto": f["punto"], "negocio": f["negocio"][:60], "estado": c, "horas_en_estado": round(edad, 1)})
        if c == "en_curso" and edad > 36:
            avisos.append((f"cola_en_curso:{f['punto']}", f"Cola: el punto {f['punto']} lleva más de {int(edad // 24) or 1} día(s) «en curso»; conviene revisar que alguien lo siga."))
        if c == "pendiente" and edad > 72:
            avisos.append((f"cola_pendiente:{f['punto']}", f"Cola: el punto {f['punto']} sigue pendiente desde hace {int(edad // 24)} días."))
    activos = {f["punto"] for f in filas}
    cambios = {k: v for k, v in cambios.items() if k in activos}
    abiertos = cuentas.get("pendiente", 0) + cuentas.get("en_curso", 0) + cuentas.get("a_medias", 0)
    return {"ok": True, "metrica": abiertos,
            "resumen": f"{len(filas)} puntos: " + ", ".join(f"{v} {k}" for k, v in sorted(cuentas.items())),
            "datos": {"cuentas": cuentas, "puntos": detalle}, "avisos": avisos[:4], "riesgo": {},
            "aprendido": {"desde": cambios}}
