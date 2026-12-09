"""Motor: regla del dueño, cada web tiene un asistente virtual."""
import re

from motores import util_t3, util_t5b

NOMBRE = "asistente_web"
FUNCION = "Comprueba que cada web tiene su asistente virtual (chat de atención), regla del dueño"
METRICA = "webs sin asistente virtual a la vista"
CADA_HORAS = 24
RASTRO = re.compile(
    r"(?i)asistente|assistant|chatbot|chat-widget|chat_widget"
    r"|chat.{0,40}(bot[oó]n|button|btn|abrir|open)|(bot[oó]n|button|btn|abrir|open).{0,40}chat"
    r"|(id|class)\s*=\s*[\"'][^\"']*chat|[#.][\w-]*chat")


def analizar(n, html):
    encontrado, completo = util_t5b.buscar_en_todo(n, html, RASTRO)
    if encontrado or not completo:
        return {}
    return {"asistente": "No se ve el asistente virtual."}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
