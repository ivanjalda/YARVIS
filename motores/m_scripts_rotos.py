"""Motor: comprueba que los scripts y hojas de estilo propios de la portada no dan error 4xx."""
import hashlib

from motores import util_t3, webs, webs2

NOMBRE = "scripts_rotos"
FUNCION = "Comprueba los scripts (.js) y hojas de estilo (.css) propios de la portada y avisa de los que dan error 4xx"
METRICA = "scripts u hojas de estilo propios rotos"
CADA_HORAS = 24
MAXIMO = 30


def recursos(n, html):
    base = webs.portada(n)
    urls = []
    src, _ = webs2.scripts(html)
    hrefs = [a.get("href", "") for a in webs2.etiquetas(html, "link") if "stylesheet" in (a.get("rel") or "").lower()]
    for h in src + hrefs:
        u = webs2.absoluta(base, h)
        if u and webs2.del_sitio(u, n["dominio"]) and u not in urls:
            urls.append(u)
    return urls[:MAXIMO]


def analizar(n, html):
    prob = {}
    for u in recursos(n, html):
        c = webs2.codigo_de(u)
        if 400 <= c < 500:
            tipo = "La hoja de estilo" if u.split("?")[0].endswith(".css") else "El script"
            prob["rec_" + hashlib.sha1(u.encode("utf-8")).hexdigest()[:8]] = f"{tipo} {u.split(n['dominio'], 1)[-1][:60]} da error {c} (no existe)."
    return prob, len(prob)


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx, suma=True)
