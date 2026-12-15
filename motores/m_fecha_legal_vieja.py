"""Motor: aviso legal o privacidad con fecha de actualización antigua."""
import re

from motores import comun, util_t6c, util_t7d

NOMBRE = "fecha_legal_vieja"
FUNCION = "Avisa si el aviso legal o la privacidad enlazados dicen «actualizado», «updated» o «última» con un año anterior al año pasado"
METRICA = "webs con páginas legales de fecha antigua"
CADA_HORAS = 24
ENLACE = re.compile(r"(?i)aviso|legal|privacidad|privacy|terms|t[eé]rminos|terminos|condiciones|cookies")
FECHA = re.compile(r"(?i)(?:actualizad|updated|[úu]ltima).{0,60}?\b(20\d\d)\b")


def anio_actualizacion(texto):
    """Año más reciente que acompaña a «actualizado/updated/última», o None."""
    anios = [int(m.group(1)) for m in FECHA.finditer(util_t7d.visible(texto))]
    return max(anios) if anios else None


def analizar(n, html):
    paginas, completo = util_t7d.paginas_enlazadas(n, html, ENLACE, 4)
    if not completo:
        return None  # no se pudo leer alguna página legal: ante la duda no se marca
    limite = comun.ahora().year - 1
    p = {}
    for u, texto in paginas:
        a = anio_actualizacion(texto)
        if a is not None and a < limite:
            ruta = util_t6c.clave_url(u, 40)
            p["fecha_legal|" + ruta] = f"La página legal {ruta} dice que se actualizó en {a}; conviene revisarla."
    return p


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
