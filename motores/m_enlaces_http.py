"""Motor: avisa de enlaces de la portada hacia otras webs que usan http:// en vez de https://."""
from motores import util_t6d, webs, webs2

NOMBRE = "enlaces_http"
FUNCION = "Cuenta los enlaces de la portada a otras webs que empiezan por http:// (sin cifrar) y avisa si son más de 2"
METRICA = "webs con enlaces externos http://"
CADA_HORAS = 24
MAXIMO = 2
LOCAL = ("localhost", "127.0.0.1", "0.0.0.0")


def http_externos(n, html):
    vistos, sal = set(), []
    for href, _, _ in webs2.enlaces(util_t6d.sin_scripts(html)):
        if not href.lower().startswith("http://"):
            continue
        u = webs2.absoluta(webs.portada(n), href)
        h = webs2.host(u) if u else ""
        if not h or h in LOCAL or webs2.del_sitio(u, n["dominio"]) or u in vistos:
            continue
        vistos.add(u)
        sal.append(u)
    return sal


def analizar(n, html):
    lista = http_externos(n, html)
    if len(lista) <= MAXIMO:
        return {}
    ej = webs2.host(lista[0])
    return {"enlaces_http": f"{len(lista)} enlaces a otras webs usan http:// en vez de https:// (por ejemplo {ej}); conviene ponerles https://."}


def run(ctx):
    return util_t6d.correr_web(NOMBRE, analizar, ctx)
