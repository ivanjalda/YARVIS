"""Motor: suma el tiempo de los motores de las últimas 2 horas y avisa si se acerca al límite del proceso."""
from motores import comun, util_t6e

NOMBRE = "pasada_tiempo_total"
FUNCION = "Suma los segundos de los motores ejecutados en las últimas 2 h y avisa si pasan de 40 minutos (el límite es 55)"
METRICA = "minutos de motores en las últimas 2 h"
CADA_HORAS = 2
VENTANA_H = 2
LIMITE_MIN = 40


def run(ctx):
    ahora = comun.ahora()
    total, n = 0.0, 0
    for nombre, est in util_t6e.estados().items():
        ultima = comun.desde_iso(str(est.get("ultima", "")))
        seg = est.get("segundos")
        if ultima is None or not util_t6e.es_numero(seg):
            continue
        if 0 <= (ahora - ultima).total_seconds() <= VENTANA_H * 3600:
            total += float(seg)
            n += 1
    if n == 0:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay motores ejecutados en las últimas 2 horas que sumar", "avisos": []}
    minutos = round(total / 60, 1)
    problemas = {}
    if minutos > LIMITE_MIN:
        problemas["yarvis|tiempo"] = (f"Los motores suman {minutos:g} minutos en las últimas 2 horas "
                                      f"(el límite del proceso es 55); conviene aligerar los más lentos.")
    det = f"{n} motores sumaron {minutos:g} minutos en las últimas 2 h (aviso a partir de {LIMITE_MIN})"
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"yarvis"}, ctx, det, minutos, "Pasada de motores larga:")
