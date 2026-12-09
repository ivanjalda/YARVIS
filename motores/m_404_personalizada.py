"""Motor: comprueba que cada web tiene su propia página 404 y no la de GitHub."""
from motores import util_t3, webs, webs2

NOMBRE = "404_personalizada"
FUNCION = "Pide una página que no existe en cada web y avisa si no tiene página 404 propia o responde 200"
METRICA = "webs sin página 404 propia"
CADA_HORAS = 24
RUTA = "pagina-que-no-existe-yarvis-404"
GENERICA = ("does not contain the requested file", "there isn't a github pages site here", "site not found",
            "404 not found", "page not found - github pages")


def juzgar(codigo, html):
    """None si está bien; si no, (codigo_problema, texto)."""
    if codigo == 200:
        return "soft404", "Una página que no existe responde 200 en vez de 404 (Google puede indexarla)."
    if codigo != 404:
        return None
    minus = (html or "").lower()
    p = webs.Pagina(html)
    if any(g in minus for g in GENERICA) and (len(webs2.quitar_etiquetas(html)) < 900 or "github" in minus):
        return "sin404", "No tiene página 404 propia: sale la de GitHub (añade un 404.html con el diseño de la web)."
    if len(html.strip()) < 300 and not p.anchors:
        return "sin404", "Su página 404 está casi vacía y no ofrece volver al inicio."
    return None


def run(ctx):
    def comprobar(n):
        r = webs.fetch(f"https://{n['dominio']}/{RUTA}")
        if r["codigo"] == 0:
            return {"cargo": False}
        j = juzgar(r["codigo"], r["texto"])
        return {"cargo": True, "problemas": {j[0]: j[1]} if j else {}}
    return webs2.correr(NOMBRE, comprobar, ctx)
