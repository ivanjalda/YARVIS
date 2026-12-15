"""Motor: informa si la portada casi no usa imágenes webp o avif."""
import re

from motores import util_t7b, webs2

NOMBRE = "imagenes_modernas"
FUNCION = "Si la portada tiene más de 10 imágenes propias y menos del 10 % son webp o avif, lo comenta"
METRICA = "webs con casi todas las imágenes en formato antiguo"
CADA_HORAS = 24
MIN_IMG = 10
MODERNA = re.compile(r"(?i)\.(?:webp|avif)(?:[?#]|$)")
PICTURE = re.compile(r"(?is)<picture\b.*?</picture>")


def analizar(n, html):
    h = util_t7b.limpio(html)
    total = modernas = 0
    en_picture = set()
    for m in PICTURE.finditer(h):
        bloque = m.group(0)
        moderno = bool(re.search(r"(?i)image/(?:webp|avif)|\.(?:webp|avif)", bloque))
        for a in webs2.etiquetas(bloque, "img"):
            en_picture.add(id(a))
        for a in webs2.etiquetas(bloque, "img"):
            u = a.get("src") or a.get("data-src") or ""
            if util_t7b.propia(n, u) and not re.search(r"(?i)\.svg(?:[?#]|$)", u):
                total += 1
                modernas += 1 if moderno or MODERNA.search(u) else 0
    fuera = PICTURE.sub(" ", h)
    for a in webs2.etiquetas(fuera, "img"):
        u = a.get("src") or a.get("data-src") or ""
        if not u or u.startswith("data:") or re.search(r"(?i)\.svg(?:[?#]|$)", u):
            continue
        if not util_t7b.propia(n, u):
            continue
        total += 1
        modernas += 1 if MODERNA.search(u) or MODERNA.search(a.get("srcset") or "") else 0
    if total > MIN_IMG and modernas < 0.10 * total:
        return {"imagenes_modernas": f"La portada tiene {total} imágenes propias y solo {modernas} en webp o avif; pasarlas a webp las haría pesar menos."}
    return {}


def run(ctx):
    return util_t7b.corr(NOMBRE, analizar, ctx)
