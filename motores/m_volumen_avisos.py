"""Motor: cuenta los avisos enviados en 24 h y pide agruparlos si son demasiados (sin red)."""
import datetime as _dt
import os

from motores import comun, util_t4

NOMBRE = "volumen_avisos"
FUNCION = "Cuenta los avisos de Telegram de las últimas 24 h y, si pasan de 25, pide agruparlos"
METRICA = "avisos enviados en las últimas 24 h"
CADA_HORAS = 6
LIMITE = 25


def run(ctx):
    ruta = os.path.join(comun.ESTADO, "_avisos.json")
    if not os.path.exists(ruta):
        return {"ok": True, "metrica": 0, "detalle": "Todavía no se ha enviado ningún aviso", "avisos": []}
    reg = comun.leer_json(ruta, None)
    if not isinstance(reg, dict):
        return {"ok": False, "metrica": None, "detalle": "No pude leer el registro de avisos (_avisos.json); no cambio nada", "avisos": []}
    desde = comun.ahora() - _dt.timedelta(hours=24)
    n = sum(1 for v in reg.values() if (comun.desde_iso(v) or desde) > desde)
    problemas = {}
    if n > LIMITE:
        problemas["avisos|mucho"] = (f"Hoy han salido {n} avisos en 24 h. Para que Telegram solo hable cuando aporta, "
                                     "conviene agrupar mensajes en uno solo.")
    r = util_t4.resultado_simple(NOMBRE, problemas, {"avisos"}, ctx, {"avisos": "Avisos"},
                                 f"{n} avisos en las últimas 24 h (límite {LIMITE})", n)
    r["avisos"] = [a.replace("Arreglado en Avisos, antes: ", "Los avisos vuelven a un ritmo tranquilo; antes: ") for a in r["avisos"]]
    return r
