"""Motor: mira las cabeceras de seguridad de cada web (HSTS, nosniff, referrer, marcos). Solo informa."""
from motores import util_t3, webs, webs2

NOMBRE = "cabeceras_seguridad"
FUNCION = "Mira las cabeceras de seguridad de cada portada (HSTS, X-Content-Type-Options, Referrer-Policy, marcos); solo informa"
METRICA = "webs a las que les falta alguna cabecera de seguridad"
CADA_HORAS = 24


def faltan(cab):
    f = {}
    if "strict-transport-security" not in cab:
        f["hsts"] = "Falta la cabecera HSTS (obliga al navegador a usar https)."
    if "nosniff" not in cab.get("x-content-type-options", "").lower():
        f["nosniff"] = "Falta X-Content-Type-Options: nosniff."
    if "referrer-policy" not in cab:
        f["referrer"] = "Falta la cabecera Referrer-Policy."
    if "x-frame-options" not in cab and "frame-ancestors" not in cab.get("content-security-policy", "").lower():
        f["marcos"] = "Falta protección contra marcos ajenos (X-Frame-Options o frame-ancestors)."
    return f


def run(ctx):
    def comprobar(n):
        c, cab, _ = util_t3.cabs(webs.portada(n), "GET")
        if c != 200:
            return {"cargo": False}
        f = faltan(cab)
        if f and cab.get("server", "").lower().startswith("github"):
            # GitHub Pages no deja poner cabeceras: un solo aviso en vez de cuatro
            f = {"gh_pages": "Faltan cabeceras de seguridad (" + ", ".join(sorted(f)) + "); GitHub Pages no deja ponerlas, hace falta Cloudflare delante."}
        return {"cargo": True, "problemas": {k: v + " (solo informo)" for k, v in f.items()}}
    return webs2.correr(NOMBRE, comprobar, ctx)
