"""Revisa las etiquetas para compartir en redes de cada portada."""
from motores import webs, webs2

NOMBRE = "compartir"
FUNCION = "Comprueba og:title, og:description, og:image y twitter:card en cada portada"
METRICA = "webs con etiquetas de compartir incompletas"
CADA_HORAS = 24

ETIQUETAS = [("og:title", "el título"), ("og:description", "la descripción"),
             ("og:image", "la imagen"), ("twitter:card", "el tipo de tarjeta de X")]


def fallos_de(html):
    p = webs.Pagina(html)
    f = {}
    for clave, que in ETIQUETAS:
        v = (p.metas.get(clave) or "").strip()
        if not v:
            f[clave] = f"Falta {clave} ({que} al compartir)."
    img = (p.metas.get("og:image") or "").strip()
    if img and not img.lower().startswith(("http://", "https://")):
        f["og:image"] = "og:image no es una dirección completa (las redes no la verán)."
    return f


def revisar(n):
    r = webs.fetch(webs.portada(n))
    if not webs.cargada(r):
        return {"cargo": False}
    return {"cargo": True, "problemas": fallos_de(r["texto"])}


def run(ctx):
    return webs2.correr(NOMBRE, revisar, ctx)
