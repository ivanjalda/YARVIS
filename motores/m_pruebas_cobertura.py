"""Motor: comprueba que cada motor del repo tiene su prueba (lee archivos locales, sin red)."""
import glob
import os
import re

from motores import comun, util_t6e

NOMBRE = "pruebas_cobertura"
FUNCION = "Mira que cada motores/m_*.py aparezca en alguna prueba pruebas/test_motores_*.py y avisa de los que aún no tienen"
METRICA = "motores sin prueba"
CADA_HORAS = 24


def cubierto(nombre, texto):
    """Sale como cargar("m_x"), motor("x"), "m_x" o, para pruebas que recorren una lista de nombres, "x" suelto."""
    x = re.escape(nombre)
    return bool(re.search(r"""["']m_%s["']|motor\(\s*["']%s["']|["']%s["']""" % (x, x, x), texto))


def run(ctx):
    motores = sorted(os.path.basename(r)[2:-3] for r in glob.glob(os.path.join(comun.RAIZ, "motores", "m_*.py")))
    if not motores:
        return {"ok": True, "metrica": 0, "detalle": "No veo motores en esta carpeta; no hay nada que comprobar", "avisos": []}
    textos = []
    for ruta in sorted(glob.glob(os.path.join(comun.RAIZ, "pruebas", "test_motores_*.py"))):
        try:
            with open(ruta, encoding="utf-8") as f:
                textos.append(f.read())
        except OSError:
            continue
    if not textos:
        return {"ok": True, "metrica": 0, "detalle": "No veo la carpeta de pruebas aquí; no marco nada", "avisos": []}
    todo = "\n".join(textos)
    sin = [m for m in motores if not cubierto(m, todo)]
    problemas = {f"pruebas|{m}": f"El motor «{m}» todavía no tiene prueba; conviene escribirle una." for m in sin}
    det = f"{len(sin)} de {len(motores)} motores sin prueba"
    if sin:
        det += ": " + ", ".join(sin)
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"pruebas"}, ctx, det, len(sin), "Pruebas pendientes:")
