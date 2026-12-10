"""Motor: avisa si la carpeta interna .git de una web se puede leer desde fuera (urgente)."""
import re

from motores import util_t6d, webs

NOMBRE = "git_expuesto"
FUNCION = "Comprueba que /.git/HEAD y /.git/config de cada web no se pueden leer desde fuera (si se leen, hay que taparlo ya)"
METRICA = "webs con la carpeta .git abierta"
CADA_HORAS = 24
HEAD = re.compile(r"^\s*(?:ref:\s*\S+|[0-9a-f]{40})\s*$")
CONFIG = re.compile(r"(?m)^\s*\[core\]")


def _abierto(n, ruta, patron):
    r = webs.fetch(webs.portada(n) + ruta)
    texto = r["texto"] or ""
    if r["codigo"] != 200 or not texto.strip() or util_t6d.es_html(texto):
        return False
    return bool(patron.search(texto))


def analizar(n, html):
    p = {}
    if _abierto(n, ".git/HEAD", HEAD):
        p["git_head"] = "Urgente: se puede leer /.git/HEAD desde fuera; conviene taparlo hoy para proteger el código y las claves."
    if _abierto(n, ".git/config", CONFIG):
        p["git_config"] = "Urgente: se puede leer /.git/config desde fuera; conviene taparlo hoy para proteger el código y las claves."
    return p


def run(ctx):
    return util_t6d.correr_web(NOMBRE, analizar, ctx)
