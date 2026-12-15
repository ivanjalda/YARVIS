"""Ayudas de la tanda 7a de motores de marca e identidad de las webs (solo librería estándar, solo lectura).

No es un motor (no empieza por m_). Todo pasa por webs.fetch (comun.http_json).
"""
import re
import urllib.parse

from motores import util_t5b, util_t6a, webs, webs2

REDES = ("instagram.com", "tiktok.com", "facebook.com", "fb.com", "youtube.com", "youtu.be", "pinterest.com",
         "pinterest.es", "x.com", "twitter.com", "threads.net", "linkedin.com")
_DOM = "|".join(re.escape(d) for d in REDES + ("t.me",))
URL_SOCIAL = re.compile(r"(?i)https?://(?:www\.|m\.|es\.|[a-z]{2}\.)?(" + _DOM + r")/([^\s\"'<>)\\]*)")
COMPARTIR = re.compile(r"(?i)sharer|/share|share\?|share[_-]?(?:url|offsite)|sharearticle|intent/|pin/create|/dialog/|joinchat|addstickers|/\+")
LEGAL = re.compile(r"(?i)aviso[\s_-]*legal|legal|privacidad|privacy|terms|t[eé]rminos|condiciones|imprint")
IMAGEN = re.compile(r"(?i)\.(?:png|jpe?g|gif|webp|svg|ico|pdf)(?:\?|$)")


def compacto(t):
    return util_t6a.compacto(t)


def claves_marca(n):
    """Nombres compactos de la marca: nombre sin espacios y dominio sin la terminación (≥4 letras)."""
    dom = (n.get("dominio") or "").split(".")[0]
    return {k for k in (compacto(n.get("nombre", "")), compacto(dom)) if len(k) >= 4}


def partes_marca(n):
    """Claves de la marca más cada palabra del nombre de al menos 4 letras."""
    res = set(claves_marca(n))
    for p in re.split(r"[^a-z0-9]+", util_t6a.norm(n.get("nombre", ""))):
        if len(p) >= 4:
            res.add(p)
    return res


def perfil(url):
    """(red, usuario, es_enlace_de_compartir) de una dirección social o de t.me; None si no lo es."""
    m = URL_SOCIAL.match(url or "")
    if not m:
        return None
    red = m.group(1).lower()
    resto = m.group(2)
    comparte = bool(COMPARTIR.search("/" + resto)) or bool(COMPARTIR.search(url))
    ruta = re.split(r"[?#]", resto)[0].strip("/")
    segs = [s for s in ruta.split("/") if s]
    if red == "t.me" and segs and segs[0] == "s":
        segs = segs[1:]
    if segs and segs[0].lower() in ("c", "channel", "user", "company", "in", "profile", "pages", "people", "school"):
        segs = segs[1:]
    usuario = re.sub(r"[^\w.\-]", "", segs[0].lstrip("@")) if segs else ""
    return red, usuario, comparte


def perfiles_anclas(html):
    """[(red, usuario)] de los enlaces <a> de la portada que no son de compartir."""
    sal = []
    for href, _, _ in webs2.enlaces(html):
        p = perfil(href.strip())
        if p and not p[2] and (p[0], p[1]) not in sal:
            sal.append((p[0], p[1]))
    return sal


def legales(n, html, maximo=3):
    """Direcciones propias de aviso legal y privacidad enlazadas en la portada."""
    base = webs.portada(n)
    vistas, sal = set(), []
    for href, texto, _ in webs2.enlaces(html):
        if not (LEGAL.search(href) or LEGAL.search(texto)) or IMAGEN.search(href):
            continue
        u = webs2.absoluta(base, href)
        if not u or not webs2.del_sitio(u, n["dominio"]):
            continue
        clave = u.split("?")[0].rstrip("/")
        if clave == base.rstrip("/") or clave in vistas:
            continue
        vistas.add(clave)
        sal.append(u)
    sal.sort(key=lambda u: 0 if re.search(r"(?i)legal|terms|terminos", u) else 1)
    return sal[:maximo]


def buscar_en_portada_o_legal(n, html, regex):
    """(encontrado, completo): busca en la portada (con scripts) y en sus páginas legales.
    completo es False si algo no se pudo leer (entonces no conviene marcar fallo)."""
    enc, comp = util_t5b.buscar_en_todo(n, html, regex)
    if enc:
        return True, True
    for u in legales(n, html):
        r = webs.fetch(u)
        if not webs.cargada(r):
            comp = False
            continue
        e2, c2 = util_t5b.buscar_en_todo(n, r["texto"], regex)
        if e2:
            return True, True
        comp = comp and c2
    return False, comp


def segura(user):
    return (user or "").replace("|", "_")[:40]
