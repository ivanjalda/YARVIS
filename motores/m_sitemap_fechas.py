"""Motor: comprueba que el sitemap.xml no tiene todas sus fechas (lastmod) antiguas."""
import datetime as dt
import re

from motores import comun, webs, webs2

NOMBRE = "sitemap_fechas"
FUNCION = "Mira las fechas (lastmod) del sitemap.xml y avisa si la más reciente tiene más de 14 días (la web no se actualiza)"
METRICA = "webs con el sitemap sin fechas recientes"
CADA_HORAS = 24
DIAS = 14
LASTMOD = re.compile(r"(?is)<lastmod>\s*(\d{4})-(\d{2})-(\d{2})")
LOC = re.compile(r"(?is)<loc>\s*([^<\s]+)\s*</loc>")


def fechas(xml):
    sal = []
    for a, m, d in LASTMOD.findall(xml or ""):
        try:
            sal.append(dt.date(int(a), int(m), int(d)))
        except ValueError:
            pass
    return sal


def comprobar(n):
    r = webs.fetch(f"https://{n['dominio']}/sitemap.xml")
    if r["codigo"] == 0:
        return {"cargo": False}
    if r["codigo"] != 200:
        return {"cargo": True, "problemas": {}}  # que falte el sitemap lo avisa otro motor
    xml = r["texto"]
    todas = fechas(xml)
    if "<sitemapindex" in xml.lower():
        for sub in LOC.findall(xml)[:5]:
            u = webs2.absoluta(webs.portada(n), sub)
            if u and webs2.del_sitio(u, n["dominio"]):
                s = webs.fetch(u)
                if webs.cargada(s):
                    todas += fechas(s["texto"])
    if not todas:
        return {"cargo": True, "problemas": {}}
    reciente = max(todas)
    dias = (comun.ahora().date() - reciente).days
    if dias > DIAS:
        return {"cargo": True, "problemas": {"sitemap_fechas": f"La fecha más reciente del sitemap es de hace {dias} días ({reciente.isoformat()}); parece que la web no se actualiza."}}
    return {"cargo": True, "problemas": {}}


def run(ctx):
    return webs2.correr(NOMBRE, comprobar, ctx)
