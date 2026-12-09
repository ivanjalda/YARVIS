"""Motor: si la portada enlaza un feed RSS/Atom, comprueba que funciona y tiene entradas."""
import re

from motores import util_t3, webs, webs2

NOMBRE = "rss_valido"
FUNCION = "Si la portada ofrece un feed RSS o Atom, comprueba que responde y tiene al menos una entrada"
METRICA = "webs con el feed RSS roto o vacío"
CADA_HORAS = 24
TIPO = re.compile(r"(?i)application/(rss|atom)\+xml")


def analizar(n, html):
    base = webs.portada(n)
    feeds = []
    for l in webs2.etiquetas(html, "link"):
        if "alternate" in (l.get("rel") or "").lower() and TIPO.search(l.get("type") or ""):
            u = webs2.absoluta(base, l.get("href", ""))
            if u and u not in feeds:
                feeds.append(u)
    p = {}
    for u in feeds[:3]:
        r = webs.fetch(u)
        c = r["codigo"]
        clave = "feed:" + u.replace("|", "%7C")
        if c == 0 or c >= 500 or c in (401, 403, 429):
            continue  # fallo pasajero o bloqueo: ante la duda no se marca
        if c != 200:
            p[clave] = f"El feed {u} no responde bien (error {c})."
            continue
        t = r["texto"].lower()
        if "<rss" not in t and "<feed" not in t:
            p[clave] = f"El feed {u} no parece un RSS o Atom válido."
        elif "<item" not in t and "<entry" not in t:
            p[clave] = f"El feed {u} está vacío (sin entradas)."
    return p


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
