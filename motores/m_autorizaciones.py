"""Motor: cuenta los puntos de noche/autorizaciones.md y avisa de los nuevos."""
import os
import re

from motores import comun

NOMBRE = "autorizaciones"
FUNCION = "Cuenta los puntos de autorizaciones.md y avisa una vez al día de los puntos nuevos"
METRICA = "puntos pendientes de autorización"
CADA_HORAS = 24

PUNTO = re.compile(r"^\s*(\d+)\.\s+(?:\*\*)?(.+?)(?:\*\*)?(?:\s·.*)?$")


def _leer(ctx):
    try:
        with open(os.path.join(comun.RAIZ, "noche", "autorizaciones.md"), encoding="utf-8") as f:
            return f.read()
    except Exception:
        pass
    try:
        return comun.raw(ctx.get("repo", "ivanjalda/YARVIS"), "noche/autorizaciones.md")
    except Exception:
        return None


def run(ctx):
    texto = _leer(ctx)
    if not texto:
        return {"ok": False, "metrica": None, "detalle": "no pude leer noche/autorizaciones.md", "avisos": []}
    puntos, hechos, en_hecho = {}, 0, False
    for l in texto.splitlines():
        if l.startswith("## "):
            en_hecho = l.startswith("## Hecho")
            continue
        if en_hecho:
            if re.match(r"^\s*[-*]\s+", l):
                hechos += 1
            continue
        m = PUNTO.match(l)
        if m:
            titulo = re.sub(r"\*+", "", m.group(2)).strip()
            puntos[m.group(1)] = titulo[:70]
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    mem = comun.leer_json(ruta, None)
    avisos = []
    if mem is not None:
        nuevos = [(n, t) for n, t in puntos.items() if n not in set(mem.get("vistos", []))]
        if nuevos:
            nuevos.sort(key=lambda x: int(x[0]))
            resto = len(nuevos) - 5
            lista = "; ".join(f"{n}: {t}" for n, t in nuevos[:5])
            avisos.append(f"Hay {len(nuevos)} punto(s) nuevo(s) esperando tu sí: {lista}" + (f" (y {resto} más)" if resto > 0 else "") + ".")
    comun.guardar_json(ruta, {"vistos": sorted(puntos, key=int), "actualizado": comun.iso()})
    return {"ok": True, "metrica": len(puntos),
            "detalle": f"{len(puntos)} puntos pendientes y {hechos} hechos", "avisos": avisos}
