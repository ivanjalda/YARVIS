"""Ayudas de la tanda 7d de motores de contenido honesto y legal en las webs (solo librería estándar).

No es un motor (no empieza por m_). Todo es de solo lectura y pasa por webs.fetch (comun.http_json).
Regla: ante la duda no se marca. Si una página que hacía falta mirar no se pudo leer, el análisis devuelve None
y esa web se trata como «sin leer» (la memoria anterior se conserva).
"""
import re
import urllib.parse

from motores import util_t5b, util_t6c, webs, webs2

LEGAL = re.compile(r"(?i)legal|privacidad|privacy|terms|t[eé]rminos|terminos|condiciones|aviso|disclosure|disclaimer|afiliad|affiliate|cookies")
MAXIMO = 6


def limpio(html):
    """HTML sin scripts, estilos ni plantillas (lo que ve el cliente, con sus etiquetas)."""
    return re.sub(r"(?is)<(script|style|noscript|template)\b.*?</\1>", " ", html or "")


def visible(html):
    return util_t6c.sin_entidades(webs2.quitar_etiquetas(html))


def correr_portada(nombre, analizar, ctx):
    """analizar(n, html) -> {codigo: texto} o None (no se pudo saber: la web cuenta como sin leer)."""
    def comprobar(n):
        r = webs.fetch(webs.portada(n))
        if not webs.cargada(r):
            return {"cargo": False}
        res = analizar(n, r["texto"])
        if res is None:
            return {"cargo": False}
        return {"cargo": True, "problemas": res}
    return util_t6c.correr(nombre, comprobar, ctx)


def urls_enlazadas(n, html, patron):
    """Direcciones de la propia web (sin repetir) cuyo enlace o texto encaja con 'patron'."""
    base = webs.portada(n)
    vistos, urls = {base.rstrip("/")}, []
    for href, texto, _ in webs2.enlaces(limpio(html)):
        if not (patron.search(href) or patron.search(texto)):
            continue
        u = webs2.absoluta(base, href)
        if not u or not webs2.del_sitio(u, n["dominio"]):
            continue
        u = u.split("#")[0]
        clave = u.split("?")[0].rstrip("/")
        if clave in vistos:
            continue
        vistos.add(clave)
        urls.append(u)
    return urls


def paginas_enlazadas(n, html, patron, maximo=MAXIMO):
    """([(url, texto)] de las páginas leídas, completo). completo es False si alguna no cargó o sobran enlaces."""
    urls = urls_enlazadas(n, html, patron)
    res = webs.paralelo(webs.fetch, urls[:maximo])
    paginas, completo = [], len(urls) <= maximo
    for u, r in zip(urls, res):
        if isinstance(r, dict) and "_error" not in r and webs.cargada(r):
            paginas.append((u, r["texto"]))
        else:
            completo = False
    return paginas, completo


def buscar(n, html, regex, patron_enlace=LEGAL, maximo=MAXIMO):
    """Busca 'regex' en el HTML completo (con scripts), en las páginas enlazadas que encajan y en sus scripts propios.
    Devuelve (encontrado, completo)."""
    if regex.search(util_t6c.sin_entidades(html)):
        return True, True
    paginas, completo = paginas_enlazadas(n, html, patron_enlace, maximo)
    if any(regex.search(util_t6c.sin_entidades(t)) for _, t in paginas):
        return True, True
    textos, todos = util_t5b.scripts_propios(n, html)
    if any(regex.search(util_t6c.sin_entidades(t)) for t in textos):
        return True, True
    return False, completo and todos


# ---------- enlaces de afiliado ----------
_SOCIAL = re.compile(r"(?i)(?:^|\.)(?:instagram|facebook|tiktok|youtube|youtu|twitter|x|linkedin|github|pinterest|t|wa|paypal|stripe)\.(?:com|be|me|co)$")
_AFIL_HOST = re.compile(r"(?i)(?:^|\.)(?:awin1\.com|awin\.com|impact\.com|sjv\.io|pxf\.io|evyy\.net|clickbank\.net|shareasale\.com|linksynergy\.com|rakuten\.[a-z.]+)$")
_AMAZON = re.compile(r"(?i)(?:^|\.)amazon\.[a-z.]+$")
_PARAM_TAG = re.compile(r"(?i)[?&]tag=[^&#\s]+")
_PARAM_REF = re.compile(r"(?i)[?&](?:ref|aff)=[^&#\s]+")


def enlaces_afiliado(n, html):
    """[(host, href, atributos)] de los enlaces de afiliado de la portada (sin repetir)."""
    sal, vistos = [], set()
    for href, _, attrs in webs2.enlaces(limpio(html)):
        h = util_t6c.sin_entidades(href).strip()
        u = webs2.absoluta(webs.portada(n), h)
        if not u or u in vistos:
            continue
        host = webs2.host(u)
        propio = webs2.del_sitio(u, n["dominio"])
        es = False
        if _AMAZON.search(host) and _PARAM_TAG.search(u):
            es = True
        elif not propio and _AFIL_HOST.search(host):
            es = True
        elif not propio and host and not _SOCIAL.search(host) and _PARAM_REF.search(u):
            es = True
        if es:
            vistos.add(u)
            sal.append((host, u, attrs))
    return sal


def sin_rel(attrs):
    toks = set((attrs.get("rel") or "").lower().split())
    return not (toks & {"sponsored", "nofollow"})


def clave_corta(texto):
    return urllib.parse.quote(texto or "", safe="")[:40]
