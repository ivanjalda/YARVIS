"""Motor: vigila que el número de motores cargados no baje y celebra los hitos de 50 en 50 (sin red)."""
import os

from motores import comun, util_negocio, util_t6e

NOMBRE = "total_motores"
FUNCION = "Lee cuántos motores se han cargado, avisa si baja frente al máximo visto y celebra cada hito de 50 en 50 una sola vez"
METRICA = "motores cargados en la última pasada"
CADA_HORAS = 6
HITO = 50


def run(ctx):
    res = comun.leer_json(os.path.join(comun.ESTADO, "resumen.json"), None)
    total = res.get("total") if isinstance(res, dict) else None
    if not util_t6e.es_numero(total) or total < 0:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay resumen de motores que leer", "avisos": []}
    total = int(total)
    mem = util_negocio.memoria(NOMBRE)
    hitos_ahora = list(range(HITO, total + 1, HITO))
    if mem is None:  # primera vez: lo ya alcanzado es línea base, no se celebra
        maximo_antes, celebrados, hito_nuevo = total, set(hitos_ahora), None
    else:
        maximo_antes = int(mem.get("maximo", total)) if util_t6e.es_numero(mem.get("maximo", total)) else total
        celebrados = {int(h) for h in (mem.get("hitos") or []) if util_t6e.es_numero(h)}
        nuevos = [h for h in hitos_ahora if h not in celebrados]
        hito_nuevo = nuevos[-1] if nuevos else None
        celebrados |= set(nuevos)
    problemas = {}
    det = f"{total} motores cargados (máximo visto {max(maximo_antes, total)})"
    if total < maximo_antes:
        problemas["motores|baja"] = (f"Ahora hay {total} motores y antes llegó a haber {maximo_antes}; "
                                     "conviene mirar si alguno se ha roto o se ha borrado.")
        errores = (res.get("errores_carga") or []) if isinstance(res, dict) else []
        if errores:
            det += "; no cargan: " + "; ".join(str(e) for e in errores[:2])
    r = util_t6e.resultado_juntos(NOMBRE, problemas, {"motores"}, ctx, det, total, "Motores:",
                                  extra={"maximo": max(maximo_antes, total), "hitos": sorted(celebrados)})
    if hito_nuevo:
        r["avisos"].insert(0, f"¡Hito conseguido! Ya hay {hito_nuevo} motores trabajando para tus negocios.")
    return r
