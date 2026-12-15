"""Motor: botones y enlaces sin texto ni nombre accesible en la portada."""
import re

from motores import util_t7d, webs2

NOMBRE = "botones_sin_texto"
FUNCION = "Cuenta los botones y enlaces de la portada sin texto visible, sin aria-label y sin title, y avisa si son más de 5 (accesibilidad)"
METRICA = "webs con más de 5 botones o enlaces sin nombre"
CADA_HORAS = 24
ELEMENTO = re.compile(r"(?is)<(button|a)\b([^>]*)>(.*?)</\1>")
NOMBRADO = re.compile(r"""(?is)aria-label(?:ledby)?\s*=\s*["'][^"']+|\btitle\s*=\s*["'][^"']+|\balt\s*=\s*["'][^"']+|<title\b[^>]*>[^<]*\S""")
MINIMO = 5


def sin_nombre(attrs, dentro):
    if any((attrs.get(k) or "").strip() for k in ("aria-label", "aria-labelledby", "title")):
        return False
    if (attrs.get("aria-hidden") or "").lower() == "true" or "hidden" in attrs or (attrs.get("tabindex") or "") == "-1":
        return False
    if webs2.quitar_etiquetas(dentro).strip() or NOMBRADO.search(dentro):
        return False
    return True


def analizar(n, html):
    cuenta = 0
    for m in ELEMENTO.finditer(util_t7d.limpio(html)):
        a = webs2.atributos(m.group(2))
        if m.group(1).lower() == "a" and not (a.get("href") or "").strip():
            continue
        if sin_nombre(a, m.group(3)):
            cuenta += 1
    if cuenta <= MINIMO:
        return {}
    return {"botones": f"La portada tiene {cuenta} botones o enlaces sin texto, aria-label ni title; ponerles nombre ayuda a quien usa lector de pantalla."}


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
