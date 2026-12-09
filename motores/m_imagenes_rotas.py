"""Busca imágenes rotas en la portada."""
import re

from motores import webs, webs2

NOMBRE = "imagenes_rotas"
FUNCION = "Comprueba las imágenes de la portada (src y og:image) y avisa de las que dan error 4xx o 5xx"
METRICA = "imágenes rotas en portadas"
CADA_HORAS = 24
MAXIMO = 40


def imagenes(html, base):
    """Lista de direcciones de imagen de la portada (sin repetir)."""
    pag = webs.Pagina(html)
    crudas = []
    for a in webs2.etiquetas(html, "img"):
        crudas += [a.get("src", ""), a.get("data-src", "")]
    for a in webs2.etiquetas(html, "source"):
        crudas.append((a.get("srcset") or "").split(",")[0].strip().split(" ")[0])
    for k in ("og:image", "og:image:url", "twitter:image", "twitter:image:src"):
        crudas.append(pag.metas.get(k, ""))
    vistas, sal = set(), []
    for c in crudas:
        u = webs2.absoluta(base, c)
        if u and u not in vistas:
            vistas.add(u)
            sal.append(u)
    return sal[:MAXIMO]


def rota(codigo, propia):
    if codigo in (404, 410):
        return True
    return propia and codigo >= 400 and codigo not in (401, 403, 429)


def revisar(n):
    base = webs.portada(n)
    r = webs.fetch(base)
    if not webs.cargada(r):
        return {"cargo": False}
    p, rotas = {}, 0
    for u in imagenes(r["texto"], base):
        c = webs2.codigo_de(u)
        if c and rota(c, webs2.del_sitio(u, n["dominio"])):
            rotas += 1
            p["img:" + u.replace("|", "%7C")] = f"La imagen {u} da error {c}."
    return {"cargo": True, "problemas": p, "cuenta": rotas}


def run(ctx):
    return webs2.correr(NOMBRE, revisar, ctx, suma=True)
