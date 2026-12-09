"""Motor: revisa los enlaces a otras webs de la portada y avisa de los que ya no existen (404/410)."""
from motores import util_t3, webs, webs2

NOMBRE = "enlaces_externos"
FUNCION = "Revisa hasta 10 enlaces de la portada que llevan a otras webs y avisa de los que ya no existen (error 404 o 410)"
METRICA = "webs con enlaces externos rotos"
CADA_HORAS = 24
MAXIMO = 10
REDES = ("instagram.com", "facebook.com", "fb.com", "tiktok.com", "x.com", "twitter.com", "linkedin.com",
         "youtube.com", "youtu.be", "pinterest.com", "t.me", "wa.me")


def es_red(h):
    return any(h == r or h.endswith("." + r) for r in REDES)


def externos(n, html):
    vistos, sal = set(), []
    for href, _, _ in webs2.enlaces(html):
        u = webs2.absoluta(webs.portada(n), href)
        if not u or webs2.del_sitio(u, n["dominio"]):
            continue
        h = webs2.host(u)
        if not h or es_red(h) or u in vistos:
            continue
        vistos.add(u)
        sal.append(u)
    return sal[:MAXIMO]


def analizar(n, html):
    p = {}
    for u in externos(n, html):
        c, _, _ = util_t3.cabs(u, "HEAD")
        if c in (400, 403, 405, 501):
            c, _, _ = util_t3.cabs(u, "GET")
        if c in (404, 410):
            p["ext:" + u.replace("|", "%7C")] = f"El enlace a otra web {u} ya no existe (error {c})."
    return p


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
