"""Motor: secciones de testimonios o reseñas en la portada, para que una persona compruebe que son reales."""
import re

from motores import util_t7d, webs2

NOMBRE = "testimonios_revisar"
FUNCION = "Avisa de que la portada tiene testimonios, reseñas u opiniones para que una persona compruebe que son reales (solo informa)"
METRICA = "webs con testimonios o reseñas que revisar"
CADA_HORAS = 24
CLASE = re.compile(r"(?<![a-z])(?:testimonial|review|opinion|rese[ñn]a)")
ESTRELLAS = re.compile(r"★\s*★\s*★\s*★\s*★")


def analizar(n, html):
    limpio = util_t7d.limpio(html)
    hay = False
    for m in re.finditer(r"(?is)<[a-z][^>]*>", limpio):
        a = webs2.atributos(m.group(0))
        if CLASE.search(((a.get("class") or "") + " " + (a.get("id") or "")).lower()):
            hay = True
            break
    if not hay and ESTRELLAS.search(util_t7d.visible(html)):
        hay = True
    if not hay:
        return {}
    return {"testimonios": "La portada tiene testimonios o reseñas: conviene que una persona compruebe que son de clientes reales (solo informo)."}


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
