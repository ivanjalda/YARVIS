"""Motor: busca textos de relleno o de plantilla sin rellenar en el texto visible de la portada."""
import re

from motores import util_t3, webs

NOMBRE = "textos_de_relleno"
FUNCION = "Busca en el texto visible de la portada restos de relleno: lorem ipsum, TODO, FIXME, XXX, [precio], {{, undefined, NaN, null€"
METRICA = "webs con textos de relleno a la vista"
CADA_HORAS = 24

PATRONES = [
    ("lorem ipsum", re.compile(r"(?i)\blorem ipsum\b")),
    ("TODO", re.compile(r"\bTODO\b")),
    ("FIXME", re.compile(r"\bFIXME\b")),
    ("XXX", re.compile(r"\bXXX\b")),
    ("[precio]", re.compile(r"(?i)\[precio\]")),
    ("{{", re.compile(r"\{\{")),
    ("undefined", re.compile(r"\bundefined\b")),
    ("NaN", re.compile(r"\bNaN\b")),
    ("null€", re.compile(r"\bnull\s?€")),
]


def analizar(n, html):
    texto = webs.Pagina(html).texto_visible(True)  # sin <script>, <style>, <code>, <pre>…
    halladas = [nombre for nombre, rx in PATRONES if rx.search(texto)]
    if not halladas:
        return {}
    return {"relleno": "Hay textos de relleno a la vista: " + ", ".join(halladas) + "."}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
