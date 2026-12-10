"""Motor: avisa de formularios con campo de correo que no enseñan la política de privacidad."""
import re

from motores import util_t6d, webs2

NOMBRE = "formularios_privacidad"
FUNCION = "Mira si los formularios de la portada con campo de correo tienen cerca un enlace o texto de privacidad"
METRICA = "webs con formularios de correo sin privacidad"
CADA_HORAS = 24
PRIV = re.compile(r"(?i)privacidad|privacy|pol[ií]tica|polic(?:y|ies)|protecci[oó]n de datos|data protection"
                  r"|rgpd|gdpr|datos personales|personal data|consentimiento|consent|t[eé]rminos|terms")
CORREO = re.compile(r"(?i)e-?mail|correo")
INYECTA = re.compile(r"innerHTML|insertAdjacent|appendChild|createElement|document\.write|textContent|\.append\(")
FORM = re.compile(r"(?is)<form\b[^>]*>.*?</form>")


def _con_correo(form):
    entradas = webs2.etiquetas(form, "input")
    if any((e.get("type") or "").lower() == "password" for e in entradas):
        return False  # es un acceso (login), no una suscripción
    for e in entradas:
        t = (e.get("type") or "").lower()
        if t == "hidden":
            continue
        if t == "email" or CORREO.search(" ".join(e.get(k, "") for k in ("name", "id", "placeholder", "autocomplete"))):
            return True
    return False


def sin_privacidad(html):
    """Número de formularios con correo sin texto de privacidad dentro ni justo al lado."""
    limpio = util_t6d.sin_scripts(html)
    n = 0
    for m in FORM.finditer(limpio):
        if not _con_correo(m.group(0)):
            continue
        cerca = limpio[max(0, m.start() - 200):m.start()] + m.group(0) + limpio[m.end():m.end() + 500]
        if not PRIV.search(cerca):
            n += 1
    return n


def analizar(n, html):
    faltan = sin_privacidad(html)
    if not faltan:
        return {}
    textos, todos = util_t6d.textos_scripts(n, html)
    if not todos or any(PRIV.search(t) and INYECTA.search(t) for t in textos):
        return {}  # un script puede añadir el aviso de privacidad: ante la duda no se marca
    return {"form_privacidad": f"{faltan} formulario(s) con campo de correo sin enlace a la política de privacidad cerca."}


def run(ctx):
    return util_t6d.correr_web(NOMBRE, analizar, ctx)
