"""Ayudas de la tanda 7b de motores de rendimiento de webs (solo librería estándar, solo lectura).

No es un motor (no empieza por m_). Todo pasa por webs.fetch / util_t3.cabs (las pruebas los simulan).
"""
import contextlib
import re
import urllib.request

from motores import util_t3, util_t4b, util_t5b, util_t6c, util_t6d, webs, webs2

MB = 1024 * 1024


def limpio(html):
    """HTML sin comentarios (las etiquetas comentadas no cuentan)."""
    return util_t6d.sin_comentarios(html)


@contextlib.contextmanager
def aceptar_compresion():
    """Durante el bloque, las peticiones de urllib dicen que aceptan gzip y br (para mirar content-encoding)."""
    viejo = urllib.request._opener
    op = urllib.request.build_opener()
    op.addheaders = [("User-agent", webs.UA), ("Accept-Encoding", "gzip, br")]
    urllib.request.install_opener(op)
    try:
        yield
    finally:
        urllib.request._opener = viejo


def propia(n, href):
    """Dirección absoluta si 'href' es del propio sitio; si no, None."""
    u = webs2.absoluta(webs.portada(n), href)
    return u if u and webs2.del_sitio(u, n["dominio"]) else None


def css_y_js(n, html):
    """Direcciones propias (sin repetir) de hojas de estilo y scripts con src."""
    h = limpio(html)
    sal = []
    for l in webs2.etiquetas(h, "link"):
        if "stylesheet" in (l.get("rel") or "").lower():
            u = propia(n, l.get("href", ""))
            if u and u not in sal:
                sal.append(u)
    for s in webs2.etiquetas(h, "script"):
        u = propia(n, s.get("src", ""))
        if u and u not in sal:
            sal.append(u)
    return sal


def url_en(n, html):
    return util_t4b.url_en(n, html)


corr = util_t6c.correr_portada
scripts_propios = util_t5b.scripts_propios
cabs = util_t3.cabs
