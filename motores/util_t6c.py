"""Ayudas de la tanda 6c de motores de webs (solo librería estándar). No es un motor (no empieza por m_)."""
import html as _html
import re

from motores import util_t3, webs2

LIMITE_DETALLE = 400


def recortar(texto, maximo=LIMITE_DETALLE):
    texto = texto or ""
    return texto if len(texto) <= maximo else texto[:maximo - 1] + "…"


def correr(nombre, comprobar, ctx, **kw):
    """Igual que webs2.correr, con el detalle recortado a 400 caracteres."""
    r = webs2.correr(nombre, comprobar, ctx, **kw)
    r["detalle"] = recortar(r.get("detalle", ""))
    return r


def correr_portada(nombre, analizar, ctx, **kw):
    """Igual que util_t3.correr_portada, con el detalle recortado a 400 caracteres."""
    r = util_t3.correr_portada(nombre, analizar, ctx, **kw)
    r["detalle"] = recortar(r.get("detalle", ""))
    return r


def metas(html):
    """{nombre_en_minusculas: contenido} de todos los <meta>, mirando name y property."""
    sal = {}
    for a in webs2.etiquetas(html, "meta"):
        for k in ("name", "property"):
            clave = (a.get(k) or "").strip().lower()
            if clave:
                sal.setdefault(clave, (a.get("content") or "").strip())
    return sal


def script_menciona(html, texto):
    """True si algún script en línea nombra 'texto' (puede crear esa etiqueta con JavaScript)."""
    _, lineas = webs2.scripts(html)
    t = texto.lower()
    return any(t in s.lower() for s in lineas)


def clave_url(url, maximo=70):
    """Parte corta de una dirección para usarla dentro de un código de problema (sin '|')."""
    resto = re.sub(r"(?i)^https?://[^/]+", "", url or "") or "/"
    return resto.replace("|", "%7C")[:maximo]


def sin_entidades(html):
    return _html.unescape(html or "")
