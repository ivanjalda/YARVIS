"""Motor: comprueba que algunas direcciones del sitemap.xml de cada web siguen existiendo."""
import re

from motores import util_t3, util_t6c, webs, webs2

NOMBRE = "sitemap_urls_vivas"
FUNCION = "Prueba hasta 8 direcciones del sitemap.xml de cada web (las primeras y las últimas) y avisa si alguna ya no existe (error 404 o 410)"
METRICA = "webs con direcciones del sitemap que ya no existen"
CADA_HORAS = 24
MUERTAS = (404, 410)
LOC = re.compile(r"(?is)<loc>\s*([^<\s]+)\s*</loc>")


def elegir(urls, maximo=8):
    """Las primeras 5 y las últimas 3 (sin repetir)."""
    if len(urls) <= maximo:
        return list(urls)
    sal = list(urls[:5]) + [u for u in urls[-3:] if u not in urls[:5]]
    return sal[:maximo]


def direcciones(n, xml):
    """Direcciones del propio sitio listadas en el sitemap (si es un índice, mira el primer sitemap de dentro)."""
    base = webs.portada(n)
    locs = [webs2.absoluta(base, util_t6c.sin_entidades(x)) for x in LOC.findall(xml or "")]
    locs = [u for u in locs if u and webs2.del_sitio(u, n["dominio"])]
    if "<sitemapindex" in (xml or "").lower():
        for sub in locs[:1]:
            r = webs.fetch(sub)
            if webs.cargada(r):
                return direcciones(n, r["texto"].replace("<sitemapindex", "<x"))
        return []
    vistas, sal = set(), []
    for u in locs:
        if u not in vistas:
            vistas.add(u)
            sal.append(u)
    return sal


def codigo(url):
    c, _, _ = util_t3.cabs(url, "HEAD")
    if c in MUERTAS or c in (400, 405, 501):
        c, _, _ = util_t3.cabs(url, "GET")  # se confirma con GET antes de marcar
    return c


def comprobar(n):
    r = webs.fetch(f"https://{n['dominio']}/sitemap.xml")
    if r["codigo"] == 0:
        return {"cargo": False}
    if r["codigo"] != 200:
        return {"cargo": True, "problemas": {}}  # que falte el sitemap lo avisa otro motor
    p = {}
    for u in elegir(direcciones(n, r["texto"])):
        c = codigo(u)
        if c in MUERTAS:
            p["sitemap_url:" + util_t6c.clave_url(u)] = f"El sitemap lista {u}, que ya no existe (error {c}); conviene quitarla del sitemap o recuperar la página."
    return {"cargo": True, "problemas": p}


def run(ctx):
    return util_t6c.correr(NOMBRE, comprobar, ctx)
