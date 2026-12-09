"""Motor: comprueba la descripción (meta description) de la portada."""
import re

from motores import util_t3, webs, webs2

NOMBRE = "meta_descripcion"
FUNCION = "Comprueba que la portada tiene descripción para Google (meta description) de entre 50 y 170 caracteres"
METRICA = "webs con la descripción ausente o de longitud mala"
CADA_HORAS = 24


def analizar(n, html):
    meta = webs.Pagina(html).metas.get("description")
    if meta is None:
        _, lineas = webs2.scripts(html)
        if any(re.search(r"(?i)description", t) and re.search(r"(?i)meta", t) for t in lineas):
            return {}  # puede crearla un script: ante la duda no se marca
        return {"meta_descripcion": "La portada no tiene descripción para Google (meta description)."}
    largo = len(" ".join(meta.split()))
    if largo < 50:
        return {"meta_descripcion": f"La descripción de la portada es muy corta ({largo} caracteres; lo bueno es de 50 a 170)."}
    if largo > 170:
        return {"meta_descripcion": f"La descripción de la portada es muy larga ({largo} caracteres; lo bueno es de 50 a 170)."}
    return {}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
