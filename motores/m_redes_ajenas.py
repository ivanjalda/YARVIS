"""Motor: regla de aislamiento, la portada no enlaza perfiles sociales de otra marca del dueño."""
from motores import util_t6c, util_t7a, webs

NOMBRE = "redes_ajenas"
FUNCION = "Avisa con urgencia si la portada enlaza un perfil social o un Telegram que parece de otra marca del dueño (cada negocio con su identidad)"
METRICA = "webs que enlazan perfiles de otra marca"
CADA_HORAS = 24


def analizar(n, html):
    propias = util_t7a.claves_marca(n)
    otras = {}
    for o in webs.negocios():
        if o["dominio"] == n["dominio"]:
            continue
        for k in util_t7a.claves_marca(o):
            if len(k) >= 5:
                otras.setdefault(k, o["nombre"])
    p = {}
    for red, usuario in util_t7a.perfiles_anclas(html):
        u = util_t7a.compacto(usuario)
        if len(u) < 4 or any(k in u for k in propias):
            continue
        for k, nombre in sorted(otras.items()):
            if k in u:
                cod = f"ajena:{red.split('.')[0]}/{util_t7a.segura(usuario)}"
                p[cod] = (f"Urgente: la portada enlaza {red}/{usuario}, que parece de {nombre}; "
                          f"cada marca debe enlazar solo sus propios perfiles.")
                break
    return p


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
