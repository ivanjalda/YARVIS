"""Motor: comprueba que la portada no le dice a Google que no la muestre (noindex)."""
import re

from motores import util_t3, webs, webs2

NOMBRE = "noindex_portada"
FUNCION = "Comprueba que la portada no tiene la marca noindex (ni en el HTML ni en la cabecera): con ella la web no sale en Google"
METRICA = "webs con la portada bloqueada para Google"
CADA_HORAS = 24


def analizar(n, html):
    limpio = re.sub(r"(?is)<!--.*?-->|<(script|style|noscript|template)\b.*?</\1>", " ", html or "")
    for m in webs2.etiquetas(limpio, "meta"):
        if (m.get("name") or "").lower() in ("robots", "googlebot") and "noindex" in (m.get("content") or "").lower():
            return {"noindex": "GRAVE: la portada tiene la marca noindex en el HTML; la web no sale en Google."}
    c, cab, _ = util_t3.cabs(webs.portada(n), "HEAD")
    if c and "noindex" in (cab.get("x-robots-tag") or "").lower():
        return {"noindex": "GRAVE: la portada manda la cabecera X-Robots-Tag con noindex; la web no sale en Google."}
    return {}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
