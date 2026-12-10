"""Motor: cuenta los scripts externos que frenan la carga de la portada."""
import re

from motores import util_t6c, webs2

NOMBRE = "scripts_bloqueantes"
FUNCION = "Cuenta los scripts de otros dominios dentro de <head> sin async ni defer y avisa si hay más de 8 (frenan la carga)"
METRICA = "webs con muchos scripts externos que frenan la carga"
CADA_HORAS = 24
MAXIMO = 8
CABEZA = re.compile(r"(?is)<head\b.*?(?:</head>|<body\b|\Z)")
SCRIPT = re.compile(r"(?is)<script\b([^>]*)>")
VALORES = re.compile(r"\"[^\"]*\"|'[^']*'")


def bloqueantes(n, html):
    """Direcciones externas de scripts en <head> sin async, defer ni type=module."""
    sin_comentarios = re.sub(r"(?s)<!--.*?-->", " ", html or "")
    m = CABEZA.search(sin_comentarios)
    if not m:
        return []
    base = "https://" + n["dominio"] + "/"
    sal = []
    for s in SCRIPT.finditer(m.group(0)):
        crudo = s.group(1)
        sueltos = VALORES.sub(" ", crudo).lower()
        if re.search(r"\b(async|defer)\b", sueltos):
            continue
        a = webs2.atributos(crudo)
        if (a.get("type") or "").strip().lower() == "module":
            continue
        u = webs2.absoluta(base, a.get("src", ""))
        if u and not webs2.del_sitio(u, n["dominio"]):
            sal.append(u)
    return sal


def analizar(n, html):
    lista = bloqueantes(n, html)
    if len(lista) > MAXIMO:
        return {"scripts_bloqueantes": f"La cabecera de la portada carga {len(lista)} scripts de otros sitios sin async ni defer (lo ideal es {MAXIMO} o menos); añadirles defer acelera la web."}
    return {}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
