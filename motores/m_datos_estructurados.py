"""Motor: comprueba que la portada tiene datos estructurados (ld+json) legibles."""
import json

from motores import util_t3, webs

NOMBRE = "datos_estructurados"
FUNCION = "Comprueba que la portada tiene datos estructurados para Google (ld+json) y que se pueden leer sin errores"
METRICA = "webs con datos estructurados ausentes o rotos"
CADA_HORAS = 24


def analizar(n, html):
    bloques = webs.Pagina(html).ldjson
    if not bloques:
        return {"ldjson": "Faltan los datos estructurados (ld+json) en la portada."}
    malos = 0
    for t in bloques:
        try:
            json.loads(t)
        except Exception:  # noqa: BLE001
            malos += 1
    if malos:
        return {"ldjson_roto": f"{malos} de {len(bloques)} bloques de datos estructurados (ld+json) tienen errores y Google no los lee."}
    return {}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
