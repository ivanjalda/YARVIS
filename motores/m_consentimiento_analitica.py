"""Motor: si la portada carga analítica, debe haber señal de consentimiento de cookies."""
import re

from motores import util_t3, webs, webs2

NOMBRE = "consentimiento_analitica"
FUNCION = "Comprueba que si la portada carga analítica (Google, Plausible, Facebook, Umami…) hay un aviso o gestión de cookies/consentimiento"
METRICA = "webs con analítica sin señal de consentimiento"
CADA_HORAS = 24
ANALITICA = re.compile(r"(?i)gtag|googletagmanager|plausible|analytics|fbq|umami")
CONSENT = re.compile(r"(?i)cookie|consent|consentimiento|aceptar|accept")


def analizar(n, html):
    src, lineas = webs2.scripts(html)
    es_analitica = lambda s: bool(ANALITICA.search(s) or re.search(r"(?i)analitica", s))  # noqa: E731
    if not (any(es_analitica(s) for s in src) or any(ANALITICA.search(t) for t in lineas)):
        return {}
    if CONSENT.search(html):
        return {}
    base = webs.portada(n)
    propios = []
    for s in src:
        u = webs2.absoluta(base, s)
        if u and webs2.del_sitio(u, n["dominio"]) and not es_analitica(s) and u not in propios:
            propios.append(u)
    leidos = 0
    for u in propios[:6]:
        r = webs.fetch(u)
        if webs.cargada(r):
            leidos += 1
            if CONSENT.search(r["texto"]):
                return {}
    if leidos < len(propios[:6]):
        return {}  # algún script propio no se pudo leer: ante la duda, no se marca
    return {"consentimiento": "La portada carga analítica y no veo ninguna señal de consentimiento de cookies."}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
