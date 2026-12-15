"""Motor: si la portada tiene enlaces de pago, la web explica devoluciones o reembolsos."""
import re

from motores import util_t6c, util_t7d, webs2

NOMBRE = "reembolso_visible"
FUNCION = "Comprueba que, si la portada tiene enlaces de pago (Stripe, checkout, PayPal), la web tiene enlace o texto de devoluciones o reembolsos"
METRICA = "webs con pago y sin devoluciones a la vista"
CADA_HORAS = 24
PAGO = re.compile(r"(?i)buy\.stripe\.com|checkout\.stripe\.com|paypal\.(?:com|me)|checkout")
REEMBOLSO = re.compile(r"(?i)devoluci|reembols|refund|return\s+policy|money[\s-]?back|reintegro")
ENLACE = re.compile(r"(?i)legal|terms|t[eé]rminos|terminos|condiciones|devoluci|refund|return|reembols|pol[ií]tica|policy|env[ií]os|shipping|faq|preguntas|ayuda")


def hay_pago(n, html):
    for href, _, _ in webs2.enlaces(util_t7d.limpio(html)):
        if PAGO.search(util_t6c.sin_entidades(href)):
            return True
    return bool(re.search(r"(?i)buy\.stripe\.com|checkout\.stripe\.com", util_t6c.sin_entidades(html)))


def analizar(n, html):
    if not hay_pago(n, html):
        return {}
    encontrado, completo = util_t7d.buscar(n, html, REEMBOLSO, ENLACE)
    if encontrado:
        return {}
    if not completo:
        return None
    return {"reembolso": "La portada tiene enlaces de pago pero no se ve enlace ni texto de devoluciones o reembolsos."}


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
