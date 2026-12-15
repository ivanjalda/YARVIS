"""Motor: la versión /en/ enlaza de vuelta a la versión en español."""
import re

from motores import util_t4b, util_t5b, util_t6c, webs, webs2

NOMBRE = "selector_idioma"
FUNCION = "Comprueba que la página /en/ tiene enlace de vuelta a la versión en español (selector de idioma)"
METRICA = "webs cuya versión /en/ no enlaza de vuelta al español"
CADA_HORAS = 24
RUTAS_ES = {"", "/", "/es", "/es/", "/index.html", "/es/index.html"}
TEXTOS_ES = {"es", "español", "espanol", "spanish", "castellano", "ver en español"}
EN_SCRIPT = re.compile(r"""(?i)hreflang\W{1,4}es\b|["']/es/?["']|href\s*[:=]\s*["'](?:/|\.\./?)["']""")


def vuelve(n, base_en, html):
    for l in webs2.etiquetas(html, "link"):
        if "alternate" in (l.get("rel") or "").lower() and (l.get("hreflang") or "").lower().split("-")[0] == "es":
            return True
    for href, texto, a in webs2.enlaces(html):
        if (a.get("hreflang") or "").lower().split("-")[0] == "es" or texto.strip().lower() in TEXTOS_ES:
            return True
        u = webs2.absoluta(base_en, href)
        if u and webs2.del_sitio(u, n["dominio"]):
            ruta = u.split("#")[0].split("?")[0]
            ruta = re.sub(r"(?i)^https?://[^/]+", "", ruta)
            if ruta in RUTAS_ES:
                return True
    return False


def analizar(n, html):
    u, en = util_t4b.pagina_en(n, html)
    if not u or not en:
        return {}
    if vuelve(n, u, en["texto"]):
        return {}
    encontrado, completo = util_t5b.buscar_en_todo(n, en["texto"], EN_SCRIPT)
    if encontrado or not completo:
        return {}
    return {"sin_vuelta_es": "La versión /en/ no tiene enlace de vuelta a la versión en español."}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
