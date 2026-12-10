"""Motor: regla del dueño, el contacto de cada web es el correo de su propia marca."""
import re

from motores import util_t6c, webs, webs2

NOMBRE = "correo_contacto_marca"
FUNCION = "Avisa si la portada o su página de contacto o legal muestran el correo general community16jalda@gmail.com en lugar del correo de la marca"
METRICA = "webs que muestran el correo general como contacto"
CADA_HORAS = 24
CORREO = "community16jalda@gmail.com"
CODIGO = re.compile(re.escape(CORREO) + "|" + re.escape(CORREO.replace("@", "%40")), re.I)
ENLACE = re.compile(r"(?i)contact|escr[ií]benos|aviso|legal|privacidad|privacy|terms|t[eé]rminos|condiciones|imprint")
MAX_PAGINAS = 4


def contiene(html):
    return bool(CODIGO.search(html or "") or CODIGO.search(util_t6c.sin_entidades(html)))


def comprobar(n):
    base = webs.portada(n)
    r = webs.fetch(base)
    if not webs.cargada(r):
        return {"cargo": False}
    donde = []
    if contiene(r["texto"]):
        donde.append("la portada")
    vistas = {base.rstrip("/")}
    for href, texto, _ in webs2.enlaces(r["texto"]):
        if len(vistas) > MAX_PAGINAS:
            break
        u = webs2.absoluta(base, href)
        if not u or not webs2.del_sitio(u, n["dominio"]) or not (ENLACE.search(href) or ENLACE.search(texto)):
            continue
        clave = u.split("#")[0].split("?")[0].rstrip("/")
        if clave in vistas:
            continue
        vistas.add(clave)
        pg = webs.fetch(u)
        if webs.cargada(pg) and contiene(pg["texto"]):
            donde.append(util_t6c.clave_url(u, 40))
    if not donde:
        return {"cargo": True, "problemas": {}}
    return {"cargo": True, "problemas": {"correo_marca": f"Se ve el correo general {CORREO} en {', '.join(donde)}; la regla es poner el correo de la propia marca."}}


def run(ctx):
    return util_t6c.correr(NOMBRE, comprobar, ctx)
