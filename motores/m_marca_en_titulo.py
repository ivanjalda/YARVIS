"""Motor: el título de la portada nombra la marca."""
import re

from motores import util_t6c, util_t7a, webs

NOMBRE = "marca_en_titulo"
FUNCION = "Comprueba que el título de la portada contiene el nombre de la marca (o su dominio sin .com)"
METRICA = "webs con la marca ausente del título de la portada"
CADA_HORAS = 24


def analizar(n, html):
    titulo = " ".join(webs.Pagina(html).title.split())
    claves = util_t7a.claves_marca(n)
    if not titulo:
        if re.search(r"(?i)document\.title", html or ""):
            return {}  # un script puede ponerlo
        return {"titulo_marca": "La portada no tiene título; conviene que lleve el nombre de la marca."}
    t = util_t7a.compacto(titulo)
    if any(k in t for k in claves) or not claves:
        return {}
    if re.search(r"(?i)document\.title", html or ""):
        return {}
    return {"titulo_marca": f"El título de la portada («{titulo[:60]}») no nombra a la marca {n['nombre']}."}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
