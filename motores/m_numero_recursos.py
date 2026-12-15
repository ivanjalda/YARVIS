"""Motor: cuenta los recursos que carga la portada."""
from motores import util_t7b, webs2

NOMBRE = "numero_recursos"
FUNCION = "Cuenta las imágenes, scripts y hojas de estilo de la portada y avisa si pasan de 150"
METRICA = "webs cuya portada carga demasiados recursos"
CADA_HORAS = 24
MAXIMO = 150


def analizar(n, html):
    h = util_t7b.limpio(html)
    imgs = len(webs2.etiquetas(h, "img"))
    js = sum(1 for s in webs2.etiquetas(h, "script") if s.get("src"))
    css = sum(1 for l in webs2.etiquetas(h, "link") if "stylesheet" in (l.get("rel") or "").lower())
    total = imgs + js + css
    if total > MAXIMO:
        return {"numero_recursos": f"La portada carga {total} recursos ({imgs} imágenes, {js} scripts, {css} hojas de estilo); con {MAXIMO} o menos va más ligera."}
    return {}


def run(ctx):
    return util_t7b.corr(NOMBRE, analizar, ctx)
