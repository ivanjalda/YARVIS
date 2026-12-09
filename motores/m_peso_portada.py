"""Motor: avisa si el HTML de la portada pesa demasiado."""
from motores import util_t3

NOMBRE = "peso_portada"
FUNCION = "Avisa si el HTML de la portada pesa más de 500 KB (se abre lento en el móvil)"
METRICA = "webs con la portada demasiado pesada"
CADA_HORAS = 24
LIMITE = 500 * 1024


def analizar(n, html):
    if len(html) > LIMITE:
        return {"peso": f"La portada pesa {len(html) // 1024} KB de HTML (más de 500 KB); se abre lenta en el móvil."}
    return {}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
