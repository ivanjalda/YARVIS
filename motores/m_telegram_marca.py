"""Motor: los enlaces de Telegram de la portada se parecen a la marca."""
from motores import util_t6c, util_t7a

NOMBRE = "telegram_marca"
FUNCION = "Informa si un enlace t.me de la portada no se parece al nombre de la marca (puede ser de otro negocio)"
METRICA = "enlaces de Telegram que no se parecen a la marca"
CADA_HORAS = 24
MAXIMO = 5


def se_parece(n, usuario):
    u = util_t7a.compacto(usuario)
    claves = util_t7a.partes_marca(n)
    if any(k in u for k in claves):
        return True
    completas = util_t7a.claves_marca(n)
    return len(u) >= 5 and any(u in k for k in completas)


def analizar(n, html):
    p = {}
    for red, usuario in util_t7a.perfiles_anclas(html):
        if red != "t.me" or not usuario or se_parece(n, usuario):
            continue
        if len(p) >= MAXIMO:
            break
        p["tg:" + util_t7a.segura(usuario)] = (f"Para tu información: el Telegram t.me/{usuario} de la portada no se parece "
                                              f"al nombre de {n['nombre']}; conviene confirmar que es de esta marca.")
    return p


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
