"""Motor: comprueba lo más básico del HTML de la portada."""
import re

from motores import util_t3, util_t6c, webs

NOMBRE = "html_basico"
FUNCION = "Comprueba que la portada empieza con <!DOCTYPE html> y declara su codificación de letras (meta charset)"
METRICA = "webs con la base del HTML incompleta"
CADA_HORAS = 24
DOCTYPE = re.compile(r"(?i)<!doctype\s+html")
CHARSET = re.compile(r"(?is)<meta\b[^>]*charset\s*=")


def analizar(n, html):
    p = {}
    if not DOCTYPE.search((html or "")[:3000]):
        p["doctype"] = "A la portada le falta <!DOCTYPE html> al principio."
    if not CHARSET.search(html or ""):
        c, cab, _ = util_t3.cabs(webs.portada(n), "HEAD")
        # la codificación también puede venir en la cabecera del servidor; si no se puede ver, no se marca
        if 200 <= c < 400 and "charset" not in cab.get("content-type", "").lower():
            p["charset"] = "A la portada le falta <meta charset> (la codificación de las letras y tildes)."
    return p


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
