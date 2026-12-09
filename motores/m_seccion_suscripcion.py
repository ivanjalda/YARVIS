"""Motor: regla del dueño, cada web tiene sección de suscripción (gratis y de pago)."""
import re

from motores import util_t3, util_t5b

NOMBRE = "seccion_suscripcion"
FUNCION = "Comprueba que cada web muestra su sección de suscripción (parte gratis y parte de pago), regla del dueño"
METRICA = "webs sin sección de suscripción a la vista"
CADA_HORAS = 24
PALABRAS = re.compile(r"(?i)premium|suscr|subscri|membres|plan pro|hazte|newsletter|bolet[ií]n")


def analizar(n, html):
    encontrado, completo = util_t5b.buscar_en_todo(n, html, PALABRAS)
    if encontrado or not completo:
        return {}
    return {"suscripcion": "No se ve sección de suscripción."}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
