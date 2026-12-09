"""Revisa que www.<dominio> funcione."""
from motores import webs, webs2

NOMBRE = "www_redireccion"
FUNCION = "Comprueba que www.<dominio> responde o redirige al dominio principal, sin errores de certificado"
METRICA = "webs con www roto"
CADA_HORAS = 24


def revisar(n):
    dom = n["dominio"]
    if not webs.cargada(webs.fetch(webs.portada(n))):  # control: si la web principal no carga, no juzgamos
        return {"cargo": False}
    if dom.startswith("www."):
        return {"cargo": True, "problemas": {}}
    f = webs2.seguir(f"https://www.{dom}/")
    p = {}
    if f["codigo"] == 0:
        p["www"] = f"www.{dom} {webs2.explicar_error(f['error'])}."
    elif f["codigo"] >= 400:
        p["www"] = f"www.{dom} da error {f['codigo']}."
    elif not webs.mismo_sitio(webs2.host(f["url"]), dom):
        p["www"] = f"www.{dom} redirige a otro sitio ({webs2.host(f['url'])})."
    return {"cargo": True, "problemas": p}


def run(ctx):
    return webs2.correr(NOMBRE, revisar, ctx)
