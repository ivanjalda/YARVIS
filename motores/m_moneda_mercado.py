"""Motor: comprueba que la versión en inglés de cada web muestra precios en dólares. Solo informa."""
import re

from motores import util_t3, webs, webs2

NOMBRE = "moneda_mercado"
FUNCION = "Comprueba que la versión en inglés de cada web (mercado EE. UU.) muestra los precios en $ y no solo en € (solo informa)"
METRICA = "webs cuya versión en inglés solo muestra precios en euros"
CADA_HORAS = 24

EUR = re.compile(r"(?i)€\s?\d|\d\s?€|\d\s?EUR\b|\bEUR\s?\d")
USD = re.compile(r"(?i)\$\s?\d|\d\s?\$|\bUSD\s?\d|\d\s?USD\b")


def _version_en(n, html):
    base = webs.portada(n)
    p = webs.Pagina(html)
    for l in p.links:
        if "alternate" in (l.get("rel") or "").lower() and (l.get("hreflang") or "").lower().startswith("en"):
            u = webs2.absoluta(base, l.get("href", ""))
            if u and webs2.del_sitio(u, n["dominio"]):
                return u.rstrip("/") + "/" if u.rstrip("/") == base.rstrip("/") else u
    if (re.search(r"(?i)<html[^>]*\blang\s*=\s*[\"']?en", html or "")):
        return base
    for ruta in ("en/", "en"):
        r = webs.fetch(base + ruta)
        if webs.cargada(r):
            return base + ruta
    return None


def analizar(n, html):
    u = _version_en(n, html)
    if not u:
        return {}
    base = webs.portada(n)
    if u.rstrip("/") == base.rstrip("/"):
        texto_html = html
    else:
        r = webs.fetch(u)
        if not webs.cargada(r):
            return {}
        texto_html = r["texto"]
        if not re.search(r"(?i)<html[^>]*\blang\s*=\s*[\"']?en", texto_html):
            return {}  # el HTML que llega no está en inglés (la web cambia de idioma con JavaScript): no se puede juzgar
    t = webs.Pagina(texto_html).texto_visible(con_pie=True)
    if EUR.search(t) and not USD.search(t):
        return {"euros": "En la versión en inglés los precios salen en € y no hay ninguno en $ (solo informo)."}
    return {}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
