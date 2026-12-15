"""Motor: textos de urgencia artificial en la portada (solo informa)."""
import re

from motores import util_t7d, webs2

NOMBRE = "urgencia_falsa"
FUNCION = "Avisa de textos de urgencia como «solo quedan», «only X left», «oferta termina en» o cuentas atrás para que una persona compruebe que son reales (solo informa)"
METRICA = "webs con textos de urgencia que revisar"
CADA_HORAS = 24
TEXTO = re.compile(r"(?i)\bs[oó]lo\s+quedan\b|\bonly\s+\d+\s+(?:\w+\s+){0,2}left\b|\boferta\s+termina\s+en\b|\boffer\s+ends\s+in\b|\bsale\s+ends\s+in\b")
CUENTA = re.compile(r"(?i)\b(?:hours|horas)\b")
# Solo palabras que indican de verdad una cuenta atrás o un plazo (antes bastaba «oferta», «sale» o «termina»,
# y cualquier página con un temporizador normal, p. ej. comprobar el inicio de sesión cada 0,5 s, salía marcada)
CONTEXTO = re.compile(r"(?i)countdown|cuenta\s+atr[aá]s|deadline|\b(?:offer|sale|deal)\s+ends\b|\b(?:ends|expires)\s+in\b|\boferta\s+termina\b|\btermina\s+en\b|\bexpira\s+en\b")


def analizar(n, html):
    p = {}
    m = TEXTO.search(util_t7d.visible(html))
    if m:
        p["urgencia_texto"] = f"La portada dice «{m.group(0)}…»: conviene comprobar que la urgencia es real (solo informo)."
    _, lineas = webs2.scripts(html)
    if any("setinterval" in s.lower() and CUENTA.search(s) and CONTEXTO.search(s) for s in lineas):
        p["urgencia_cuenta"] = "La portada tiene una cuenta atrás con JavaScript: conviene comprobar que el plazo es real (solo informo)."
    return p


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
