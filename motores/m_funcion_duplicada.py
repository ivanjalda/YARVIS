"""Motor: avisa de dos motores cuya función está escrita casi igual (regla: nada de duplicados)."""
import ast
import difflib
import glob
import os

from motores import comun, util_t6e

NOMBRE = "funcion_duplicada"
FUNCION = "Compara lo que dice hacer cada motor y avisa de los pares con una función casi igual (solo informa)"
METRICA = "pares de motores con función casi igual"
CADA_HORAS = 24
RATIO = 0.85


def _funcion_de(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            arbol = ast.parse(f.read())
    except Exception:  # noqa: BLE001
        return None
    for nodo in arbol.body:
        if isinstance(nodo, ast.Assign) and any(getattr(t, "id", "") == "FUNCION" for t in nodo.targets):
            v = nodo.value
            if isinstance(v, ast.Constant) and isinstance(v.value, str):
                return " ".join(v.value.lower().split())
    return None


def run(ctx):
    funciones = {}
    for ruta in sorted(glob.glob(os.path.join(comun.RAIZ, "motores", "m_*.py"))):
        texto = _funcion_de(ruta)
        if texto:
            funciones[os.path.basename(ruta)[2:-3]] = texto
    if len(funciones) < 2:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay motores suficientes que comparar", "avisos": []}
    nombres = sorted(funciones)
    problemas, pares = {}, []
    for i, a in enumerate(nombres):
        for b in nombres[i + 1:]:
            r = difflib.SequenceMatcher(None, funciones[a], funciones[b]).ratio()
            if r >= RATIO:
                problemas[f"yarvis|dup:{a}+{b}"] = (f"Los motores {a} y {b} describen una función casi igual "
                                                    f"({int(r * 100)} % parecida); conviene dejar solo una.")
                pares.append(f"{a}+{b}")
    det = f"{len(nombres)} motores comparados, {len(pares)} pares casi iguales"
    if pares:
        det += ": " + ", ".join(pares[:8])
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"yarvis"}, ctx, det, len(pares), "Hay motores con la misma función:")
