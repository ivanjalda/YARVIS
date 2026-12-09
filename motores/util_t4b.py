"""Ayudas de la tanda 4b de motores de webs (solo librería estándar). No es un motor (no empieza por m_)."""
import re
import urllib.parse

from motores import webs, webs2


def url_en(n, html):
    """Dirección de la versión /en/ si la portada enlaza a ella (enlace normal o link alternate); si no, None."""
    base = webs.portada(n)
    cand = [h for h, _, _ in webs2.enlaces(html)]
    cand += [l.get("href", "") for l in webs2.etiquetas(html, "link") if "alternate" in (l.get("rel") or "").lower()]
    for h in cand:
        u = webs2.absoluta(base, h)
        if not u or not webs2.del_sitio(u, n["dominio"]):
            continue
        ruta = urllib.parse.urlsplit(u).path
        if ruta == "/en" or ruta.startswith("/en/"):
            return base + "en/"
    return None


def pagina_en(n, html):
    """(url, respuesta) de /en/ si existe el enlace y la página carga; (None, None) si no hay enlace;
    (url, None) si hay enlace pero no cargó (no se marca nada: puede ser un fallo pasajero)."""
    u = url_en(n, html)
    if not u:
        return None, None
    r = webs.fetch(u)
    return u, (r if webs.cargada(r) else None)


def lang_de(html):
    m = re.search(r"(?is)<html\b([^>]*)>", html or "")
    return webs2.atributos(m.group(1)).get("lang", "").strip().lower() if m else ""


def titulo_de(html):
    return " ".join(webs.Pagina(html).title.split())
