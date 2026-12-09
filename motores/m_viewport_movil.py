"""Motor: comprueba que la portada declara el viewport para móvil."""
import re

from motores import util_t3, webs

NOMBRE = "viewport_movil"
FUNCION = "Comprueba que la portada tiene la etiqueta viewport con width=device-width para que ocupe toda la pantalla del móvil"
METRICA = "webs sin viewport para móvil"
CADA_HORAS = 24


def analizar(n, html):
    v = (webs.Pagina(html).metas.get("viewport") or "").lower()
    if re.search(r"width\s*=\s*device-width", v):
        return {}
    if not v:
        return {"viewport": "Falta la etiqueta viewport: en el móvil la web no ocupa toda la pantalla."}
    return {"viewport": "La etiqueta viewport no tiene width=device-width: en el móvil la web no ocupa toda la pantalla."}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
