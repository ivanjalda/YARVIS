"""Motor: comprueba que la portada en español y su versión /en/ se declaran entre sí con hreflang."""
from motores import util_t4b, webs, webs2

NOMBRE = "hreflang"
FUNCION = "Comprueba que la portada y su versión en inglés (/en/) dicen a Google que son la misma web en dos idiomas (hreflang es y en)"
METRICA = "webs con las marcas de idioma incompletas"
CADA_HORAS = 24


def idiomas(html):
    return {(l.get("hreflang") or "").lower().split("-")[0] for l in webs2.etiquetas(html, "link")
            if "alternate" in (l.get("rel") or "").lower() and l.get("hreflang")}


def comprobar(n):
    r = webs.fetch(webs.portada(n))
    if not webs.cargada(r):
        return {"cargo": False}
    u, en = util_t4b.pagina_en(n, r["texto"])
    p = {}
    if u and en:
        for donde, html, cod in (("la portada", r["texto"], "portada"), ("la versión /en/", en["texto"], "en")):
            falta = [i for i in ("es", "en") if i not in idiomas(html)]
            if falta:
                nombres = " y ".join({"es": "español", "en": "inglés"}[i] for i in falta)
                p["hreflang_" + cod] = f"En {donde} faltan las marcas de idioma (hreflang) de {nombres}."
    return {"cargo": True, "problemas": p}


def run(ctx):
    return webs2.correr(NOMBRE, comprobar, ctx)
