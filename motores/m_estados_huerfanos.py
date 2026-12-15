"""Motor: avisa de estados guardados cuyo motor ya no existe."""
import glob
import os

from motores import comun, util_t6e

NOMBRE = "estados_huerfanos"
FUNCION = "Busca estados guardados de motores que ya no existen en la carpeta de motores (solo informa)"
METRICA = "estados sin motor"
CADA_HORAS = 24


def run(ctx):
    existen = {os.path.basename(r)[2:-3] for r in glob.glob(os.path.join(comun.RAIZ, "motores", "m_*.py"))}
    if not existen:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no encuentro la carpeta de motores para comparar", "avisos": []}
    huerfanos, total = [], 0
    for ruta in sorted(glob.glob(os.path.join(comun.ESTADO, "*.json"))):
        base = os.path.basename(ruta)[:-5]
        if base.startswith("_") or base.endswith("_datos") or base == "resumen":
            continue
        total += 1
        if base not in existen:
            huerfanos.append(base)
    problemas = {f"yarvis|huerfano:{h}": f"El estado «{h}» ya no tiene motor; se puede retirar." for h in huerfanos}
    det = f"{total} estados mirados, {len(huerfanos)} sin motor"
    if huerfanos:
        det += ": " + ", ".join(huerfanos[:10])
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"yarvis"}, ctx, det, len(huerfanos), "Estados de motores que ya no existen:")
