"""Motor: comprueba que la portada y la versión /en/ no tienen exactamente el mismo título."""
from motores import util_t4b, webs, webs2

NOMBRE = "titulos_duplicados"
FUNCION = "Comprueba que el título de la portada y el de la versión en inglés (/en/) no son idénticos"
METRICA = "webs con el mismo título en español e inglés"
CADA_HORAS = 24


def comprobar(n):
    r = webs.fetch(webs.portada(n))
    if not webs.cargada(r):
        return {"cargo": False}
    p = {}
    u, en = util_t4b.pagina_en(n, r["texto"])
    if u and en:
        a, b = util_t4b.titulo_de(r["texto"]), util_t4b.titulo_de(en["texto"])
        if a and b and a.casefold() == b.casefold():
            p["titulo_igual"] = "La portada y la versión /en/ tienen el mismo título; cada idioma debería tener el suyo."
    return {"cargo": True, "problemas": p}


def run(ctx):
    return webs2.correr(NOMBRE, comprobar, ctx)
