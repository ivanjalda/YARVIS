"""Motor: si la web ofrece suscripción de pago, dice cómo cancelar."""
import re

from motores import util_t7d

NOMBRE = "cancelar_suscripcion"
FUNCION = "Comprueba que, si la portada ofrece una suscripción de pago (premium con precio al mes), dice cómo cancelar («cancela cuando quieras», «cancel anytime»)"
METRICA = "webs con suscripción de pago y sin aviso de cancelación"
CADA_HORAS = 24
PREMIUM = re.compile(r"(?i)premium")
PRECIO_MES = re.compile(r"(?i)(?:[€$]\s?\d+(?:[.,]\d+)?|\d+(?:[.,]\d+)?\s?[€$]|\d+(?:[.,]\d+)?\s?(?:eur|usd|euros?|dollars?))\s*(?:/|por|al|per|a)?\s*(?:mes\b|month\b|mo\b)")
CANCELAR = re.compile(r"(?i)cancel|darte de baja|dar de baja|baja de la suscripci")
ENLACE = re.compile(r"(?i)legal|terms|t[eé]rminos|terminos|condiciones|premium|suscrip|subscri|precio|pricing|plan|faq|preguntas|ayuda|help")


def analizar(n, html):
    t = util_t7d.visible(html)
    if not (PREMIUM.search(t) and PRECIO_MES.search(t)):
        return {}
    encontrado, completo = util_t7d.buscar(n, html, CANCELAR, ENLACE)
    if encontrado:
        return {}
    if not completo:
        return None
    return {"cancelar": "La portada ofrece una suscripción de pago pero no dice cómo cancelar (por ejemplo «cancela cuando quieras»)."}


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
