"""Motor: comprueba que la versión /en/ de una web está de verdad en inglés."""
import re

from motores import util_t4b, util_t6c, webs

NOMBRE = "ingles_real_en"
FUNCION = "Comprueba que la versión /en/ de cada web (si existe) tiene su texto en inglés y no en español"
METRICA = "webs cuya versión /en/ está en español"
CADA_HORAS = 24
ES = {"de", "la", "el", "que", "y", "en", "los", "para"}
EN = {"the", "and", "to", "of", "for", "you"}
MIN_PALABRAS = 150


def contar(texto):
    """(palabras en total, palabras españolas frecuentes, palabras inglesas frecuentes)."""
    pal = re.findall(r"[a-záéíóúñü]+", (texto or "").lower())
    return len(pal), sum(1 for w in pal if w in ES), sum(1 for w in pal if w in EN)


def comprobar(n):
    r = webs.fetch(webs.portada(n))
    if not webs.cargada(r):
        return {"cargo": False}
    u, en = util_t4b.pagina_en(n, r["texto"])
    if not u or not en:
        return {"cargo": True, "problemas": {}}  # sin /en/ o sin cargar: no se marca
    total, es, ing = contar(webs.Pagina(en["texto"]).texto_visible(True))
    if total > MIN_PALABRAS and es >= 20 and es > 2 * ing:
        return {"cargo": True, "problemas": {"ingles_real_en": f"La versión en inglés ({u}) tiene el texto sobre todo en español ({es} palabras españolas frente a {ing} inglesas); conviene traducirla."}}
    return {"cargo": True, "problemas": {}}


def run(ctx):
    return util_t6c.correr(NOMBRE, comprobar, ctx)
