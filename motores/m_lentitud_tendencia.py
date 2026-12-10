"""Motor: avisa si la velocidad de las webs empeora a más del doble de lo habitual (sin red)."""
import os

from motores import comun, util_t6e

NOMBRE = "lentitud_tendencia"
FUNCION = "Mira el estado del motor de velocidad y avisa si su última medida es más del doble de lo habitual (mediana)"
METRICA = "1 si la velocidad ha empeorado más del doble, 0 si va normal o aún no hay datos"
CADA_HORAS = 24
VECES = 2


def run(ctx):
    est = comun.leer_json(os.path.join(comun.ESTADO, "velocidad.json"), None)
    if not isinstance(est, dict):
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay estado del motor de velocidad que leer", "avisos": []}
    j = util_t6e.ultima_y_previas(est)
    if j is None:
        return {"ok": True, "metrica": 0, "avisos": [],
                "detalle": "Todavía no hay historial suficiente de velocidad (hacen falta 6 pasadas correctas)"}
    ultimo, previas = j
    med = util_t6e.mediana(previas)
    mal = med > 0 and ultimo > VECES * med
    problemas = {}
    if mal:
        problemas["velocidad|lentitud"] = (f"Las webs lentas han pasado a {util_t6e.fmt(ultimo)} y lo habitual es {util_t6e.fmt(med)} "
                                           f"(más del doble); conviene mirar qué ha cambiado.")
    det = f"Última medida {util_t6e.fmt(ultimo)} frente a una mediana de {util_t6e.fmt(med)} en {len(previas)} pasadas"
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"velocidad"}, ctx, det, 1 if mal else 0, "Velocidad:")
