"""Motor: avisa de enlaces que abren pestaña nueva hacia otra web sin la protección noopener."""
import re

from motores import util_t6d, webs, webs2

NOMBRE = "enlaces_noopener"
FUNCION = "Cuenta los enlaces de la portada con target=\"_blank\" hacia otra web sin rel=\"noopener\" o \"noreferrer\" y avisa si son más de 3"
METRICA = "webs con enlaces sin noopener"
CADA_HORAS = 24
MAXIMO = 3
PROTEGE = re.compile(r"(?i)noopener|noreferrer")


def sin_proteccion(n, html):
    base, lista = webs.portada(n), []
    for href, _, a in webs2.enlaces(util_t6d.sin_scripts(html)):
        if (a.get("target") or "").strip().lower() != "_blank":
            continue
        if set((a.get("rel") or "").lower().split()) & {"noopener", "noreferrer"}:
            continue
        u = webs2.absoluta(base, href)
        if u and webs2.host(u) and not webs2.del_sitio(u, n["dominio"]):
            lista.append(u)
    return lista


def analizar(n, html):
    lista = sin_proteccion(n, html)
    if len(lista) <= MAXIMO:
        return {}
    textos, todos = util_t6d.textos_scripts(n, html)
    if not todos or any(PROTEGE.search(t) for t in textos):
        return {}  # un script puede ponerles la protección: ante la duda no se marca
    return {"noopener": f"{len(lista)} enlaces a otras webs se abren en pestaña nueva sin la protección rel=\"noopener\"."}


def run(ctx):
    return util_t6d.correr_web(NOMBRE, analizar, ctx)
