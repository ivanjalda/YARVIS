"""Motor: comprueba que las imágenes de la portada declaran su tamaño (evita saltos al cargar)."""
import re

from motores import util_t6c, webs2

NOMBRE = "imagenes_sin_dimensiones"
FUNCION = "Comprueba que las imágenes de la portada traen width y height (atributo o style); sin ellos la página da saltos al cargar"
METRICA = "webs con muchas imágenes sin tamaño declarado"
CADA_HORAS = 24
MAX_IMG = 60
MIN_IMG = 5
UNO = re.compile(r"^\s*1(px)?\s*$")


def con_tamano(a):
    if a.get("width") and a.get("height"):
        return True
    st = (a.get("style") or "").lower()
    return bool(re.search(r"(?<![-\w])width\s*:", st) and re.search(r"(?<![-\w])height\s*:", st))


def analizar(n, html):
    cuenta = []
    for a in webs2.etiquetas(html, "img")[:MAX_IMG * 3]:
        src = (a.get("src") or a.get("data-src") or "").strip()
        if not src or src.lower().startswith("data:") or webs2.PLANTILLA.search(src):
            continue
        if UNO.match(a.get("width", "")) and UNO.match(a.get("height", "")):
            continue
        cuenta.append(a)
        if len(cuenta) >= MAX_IMG:
            break
    if len(cuenta) < MIN_IMG:
        return {}
    sin = sum(1 for a in cuenta if not con_tamano(a))
    if sin > 0.6 * len(cuenta):
        return {"imagenes_sin_dimensiones": f"{sin} de {len(cuenta)} imágenes de la portada no traen width y height; ponerlos evita saltos al cargar."}
    return {}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
