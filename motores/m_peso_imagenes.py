"""Motor: busca imágenes de la portada que pesan más de 500 KB."""
import hashlib
import re

from motores import util_t3, webs, webs2

NOMBRE = "peso_imagenes"
FUNCION = "Mide las imágenes de la portada y avisa de las que pesan más de 500 KB"
METRICA = "imágenes de portada de más de 500 KB"
CADA_HORAS = 24
LIMITE = 500 * 1024
MAXIMO = 15


def imagenes(n, html):
    base = webs.portada(n)
    urls = []

    def poner(href):
        u = webs2.absoluta(base, href)
        if u and u not in urls:
            urls.append(u)
    for a in webs2.etiquetas(html, "img"):
        poner(a.get("src") or a.get("data-src") or "")
    for a in webs2.etiquetas(html, "source"):
        poner((a.get("srcset") or "").split(",")[0].strip().split(" ")[0])
    p = webs.Pagina(html)
    poner(p.metas.get("og:image", ""))
    return urls[:MAXIMO]


def analizar(n, html):
    prob = {}
    for u in imagenes(n, html):
        peso = util_t3.peso_url(u)
        if peso and peso > LIMITE:
            nombre = re.sub(r"\?.*$", "", u).rsplit("/", 1)[-1][:40] or u[:40]
            prob["img_" + hashlib.sha1(u.encode("utf-8")).hexdigest()[:8]] = f"La imagen {nombre} pesa {peso // 1024} KB (más de 500 KB): conviene comprimirla."
    return prob, len(prob)


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx, suma=True)
