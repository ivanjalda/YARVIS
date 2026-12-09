"""Motor: comprueba el idioma declarado en <html lang> de la portada y de /en/."""
from motores import util_t4b, webs, webs2

NOMBRE = "lang_html"
FUNCION = "Comprueba que la etiqueta html tiene lang (es o en en la portada; en en la versión /en/)"
METRICA = "webs con el idioma de la página mal declarado"
CADA_HORAS = 24


def comprobar(n):
    r = webs.fetch(webs.portada(n))
    if not webs.cargada(r):
        return {"cargo": False}
    p = {}
    lang = util_t4b.lang_de(r["texto"])
    if not lang:
        p["lang"] = "Falta el idioma en la etiqueta html (lang) de la portada."
    elif not lang.startswith(("es", "en")):
        p["lang"] = f"El idioma de la portada (lang=\"{lang}\") no es español ni inglés."
    u, en = util_t4b.pagina_en(n, r["texto"])
    if u and en:
        le = util_t4b.lang_de(en["texto"])
        if not le:
            p["lang_en"] = "Falta el idioma en la etiqueta html (lang) de la versión /en/."
        elif not le.startswith("en"):
            p["lang_en"] = f"La versión /en/ declara lang=\"{le}\" y debería ser inglés (en)."
    return {"cargo": True, "problemas": p}


def run(ctx):
    return webs2.correr(NOMBRE, comprobar, ctx)
