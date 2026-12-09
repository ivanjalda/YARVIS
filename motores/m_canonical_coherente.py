"""Motor: comprueba que el canonical y los hreflang apuntan al dominio propio y no a github.io."""
from motores import util_t3, webs, webs2

NOMBRE = "canonical_coherente"
FUNCION = "Comprueba que el canonical y los hreflang de la portada apuntan al dominio propio y no a github.io ni a otra web"
METRICA = "webs con canonical que no apunta a su dominio"
CADA_HORAS = 24


def analizar(n, html):
    p = webs.Pagina(html)
    base = webs.portada(n)
    prob = {}
    for l in p.links:
        rel = (l.get("rel") or "").lower()
        href = (l.get("href") or "").strip()
        if not href:
            continue
        if "canonical" in rel:
            u = webs2.absoluta(base, href)
            h = webs2.host(u) if u else ""
            if u and not webs.mismo_sitio(h, n["dominio"]):
                donde = "github.io" if h.endswith("github.io") else h
                prob["canonical"] = f"El canonical apunta a {donde} y no a {n['dominio']}."
        elif "alternate" in rel and l.get("hreflang"):
            u = webs2.absoluta(base, href)
            h = webs2.host(u) if u else ""
            if u and not webs.mismo_sitio(h, n["dominio"]) and "hreflang" not in prob:
                donde = "github.io" if h.endswith("github.io") else h
                prob["hreflang"] = f"Un hreflang ({l.get('hreflang')}) apunta a {donde} y no a {n['dominio']}."
    return prob


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
