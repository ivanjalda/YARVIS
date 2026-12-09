"""Motor: comprueba que la portada muestra un correo o una forma de contacto."""
import re

from motores import util_t3, webs, webs2

NOMBRE = "contacto_visible"
FUNCION = "Comprueba que la portada muestra un correo, teléfono, formulario o enlace de contacto"
METRICA = "webs sin contacto visible en la portada"
CADA_HORAS = 24

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}")
IMAGEN = re.compile(r"(?i)\.(?:png|jpe?g|gif|webp|svg)$")
ENLACE = re.compile(r"(?i)contact|escr[ií]benos|cont[aá]ctanos|ayuda|help|support|soporte|write us|get in touch|whatsapp|wa\.me")


def analizar(n, html):
    p = webs.Pagina(html)
    visible = p.texto_visible(con_pie=True)
    correos = [e for e in EMAIL.findall(visible + " " + html) if not IMAGEN.search(e)]
    if correos or re.search(r"(?i)href\s*=\s*[\"']\s*(?:mailto|tel):", html):
        return {}
    for href, txt, _ in webs2.enlaces(html):
        if ENLACE.search(href) or ENLACE.search(txt):
            return {}
    if re.search(r"(?is)<form\b[^>]*>.*?(?:type\s*=\s*[\"']?email|<textarea)", html):
        return {}
    return {"sin_contacto": "La portada no muestra ningún correo ni enlace o formulario de contacto."}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
