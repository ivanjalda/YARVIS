"""Motor: cuenta las familias de Google Fonts que pide la portada."""
import re
import urllib.parse

from motores import util_t7b

NOMBRE = "fuentes_externas"
FUNCION = "Cuenta las familias de Google Fonts que pide la portada y avisa si son más de 4"
METRICA = "webs que piden demasiadas fuentes de Google"
CADA_HORAS = 24
MAXIMO = 4
URL = re.compile(r"(?i)fonts\.googleapis\.com/[^\s\"'<>)]*")


def familias(html):
    sal = set()
    texto = (html or "").replace("&amp;", "&").replace("\\u0026", "&")
    for m in URL.finditer(texto):
        q = urllib.parse.urlsplit("https://" + m.group(0)).query
        for par in q.split("&"):
            if par.lower().startswith("family="):
                for f in urllib.parse.unquote(par[7:]).replace("+", " ").split("|"):
                    nombre = f.split(":")[0].strip().lower()
                    if nombre:
                        sal.add(nombre)
    return sal


def analizar(n, html):
    fam = familias(util_t7b.limpio(html))
    if len(fam) > MAXIMO:
        return {"fuentes_externas": f"La portada pide {len(fam)} familias de Google Fonts (lo ideal son {MAXIMO} o menos); con menos fuentes carga más rápido."}
    return {}


def run(ctx):
    return util_t7b.corr(NOMBRE, analizar, ctx)
