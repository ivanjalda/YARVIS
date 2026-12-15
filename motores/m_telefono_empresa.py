"""Motor: los teléfonos de EE. UU. de la portada son el de la empresa."""
import re
import urllib.parse

from motores import util_t6c, util_t7d

NOMBRE = "telefono_empresa"
FUNCION = "Avisa si la portada muestra un teléfono de EE. UU. (+1) distinto del de la empresa (+1 505 437 5675); solo informa"
METRICA = "webs con teléfonos +1 distintos del de la empresa"
CADA_HORAS = 24
EMPRESA = "15054375675"
TELEFONO = re.compile(r"(?<![\w+])\+\s?1[\s.\-]*\(?\d{3}\)?[\s.\-]*\d{3}[\s.\-]*\d{4}(?!\d)")


def analizar(n, html):
    texto = urllib.parse.unquote(util_t6c.sin_entidades(util_t7d.limpio(html)))
    p = {}
    for m in TELEFONO.finditer(texto):
        digitos = re.sub(r"\D", "", m.group(0))
        if digitos != EMPRESA:
            p["telefono_" + digitos] = f"La portada muestra el teléfono +{digitos[0]} {digitos[1:4]} {digitos[4:7]} {digitos[7:]}, distinto del de la empresa (+1 505 437 5675)."
    return p


def run(ctx):
    return util_t7d.correr_portada(NOMBRE, analizar, ctx)
