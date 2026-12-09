"""Revisa que http redirija a https."""
from motores import webs, webs2

NOMBRE = "http_a_https"
FUNCION = "Comprueba que http://<dominio> redirige a https"
METRICA = "webs que no redirigen de http a https"
CADA_HORAS = 24


def revisar(n):
    dom = n["dominio"]
    if not webs.cargada(webs.fetch(webs.portada(n))):
        return {"cargo": False}
    f = webs2.seguir(f"http://{dom}/")
    p = {}
    if f["codigo"] == 0:
        p["http"] = f"http://{dom} {webs2.explicar_error(f['error'])}; debería redirigir a https."
    elif not f["url"].lower().startswith("https://"):
        p["http"] = f"http://{dom} se abre sin cifrar y no redirige a https."
    elif not webs.mismo_sitio(webs2.host(f["url"]), dom):
        p["http"] = f"http://{dom} redirige a otro sitio ({webs2.host(f['url'])})."
    elif f["codigo"] >= 400:
        p["http"] = f"http://{dom} redirige a https pero da error {f['codigo']}."
    return {"cargo": True, "problemas": p}


def run(ctx):
    return webs2.correr(NOMBRE, revisar, ctx)
