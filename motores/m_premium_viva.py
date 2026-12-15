"""Motor: las páginas de Premium, planes o suscripción enlazadas en la portada existen."""
import re

from motores import util_t6c, webs, webs2

NOMBRE = "premium_viva"
FUNCION = "Comprueba que los enlaces de la portada a Premium, planes o suscripción (de la propia web) no dan error 404"
METRICA = "enlaces de Premium o planes que dan 404"
CADA_HORAS = 24
MAXIMO = 6
PALABRAS = re.compile(r"(?i)premium|planes|\bplans?\b|pricing|suscrip|subscri|membres")
IMAGEN = re.compile(r"(?i)\.(?:png|jpe?g|gif|webp|svg|ico|pdf|css|js)(?:\?|$)")


def analizar(n, html):
    base = webs.portada(n)
    vistas, candidatas = set(), []
    for href, texto, _ in webs2.enlaces(html):
        if href.startswith("\\"):  # enlace escrito dentro de un texto de JavaScript (href=\"...\"): no es un enlace real de la página
            continue
        if not (PALABRAS.search(href) or PALABRAS.search(texto)) or IMAGEN.search(href):
            continue
        u = webs2.absoluta(base, href)
        if not u or not webs2.del_sitio(u, n["dominio"]):
            continue
        clave = u.split("?")[0].rstrip("/")
        if clave == base.rstrip("/") or clave in vistas:
            continue
        vistas.add(clave)
        candidatas.append(u)
    p = {}
    for u in candidatas[:MAXIMO]:
        if webs.fetch(u)["codigo"] in (404, 410):
            p["premium:" + util_t6c.clave_url(u, 50)] = f"El enlace a Premium o planes {util_t6c.clave_url(u, 60)} da error 404; conviene arreglarlo para que el cliente llegue."
    return p


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
