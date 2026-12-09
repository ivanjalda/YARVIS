"""Motor: busca recursos http:// dentro de páginas https (contenido mixto)."""
import hashlib
import re

from motores import util_t3, webs2

NOMBRE = "mixed_content"
FUNCION = "Busca imágenes, scripts, estilos o marcos que se cargan con http:// en portadas https (contenido mixto)"
METRICA = "recursos http:// en portadas https"
CADA_HORAS = 24
ETIQUETA = re.compile(r"(?is)<(img|script|iframe|source|video|audio|embed|object|link|form|track)\b([^>]*)>")
RECURSO_LINK = re.compile(r"(?i)stylesheet|icon|preload|manifest|modulepreload")
HTTP = re.compile(r"(?i)^\s*http://")
URL_CSS = re.compile(r"(?i)url\(\s*[\"']?(http://[^\"')\s]+)")


def encontrados(html):
    res = []
    for m in ETIQUETA.finditer(html or ""):
        tag, a = m.group(1).lower(), webs2.atributos(m.group(2))
        if tag == "link" and not RECURSO_LINK.search(a.get("rel", "")):
            continue
        claves = ("href",) if tag == "link" else ("action",) if tag == "form" else ("src", "data-src", "data", "poster")
        for k in claves:
            if HTTP.match(a.get(k, "")):
                res.append(a[k].strip())
        for parte in (a.get("srcset") or "").split(","):
            if HTTP.match(parte):
                res.append(parte.strip().split(" ")[0])
    for m in URL_CSS.finditer(html or ""):
        res.append(m.group(1))
    vistos = []
    for u in res:
        if u not in vistos:
            vistos.append(u)
    return vistos


def analizar(n, html):
    prob = {}
    lista = encontrados(html)
    for u in lista[:6]:
        prob["mixto_" + hashlib.sha1(u.encode("utf-8")).hexdigest()[:8]] = f"Carga {u[:70]} con http:// dentro de una página https (contenido mixto)."
    return prob, len(lista)


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx, suma=True)
