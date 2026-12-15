"""Motor: la portada enlaza al menos un perfil social propio."""
from motores import util_t5b, util_t6c, util_t7a

NOMBRE = "redes_enlazadas"
FUNCION = "Comprueba que la portada enlaza al menos un perfil de redes sociales (Instagram, TikTok, Facebook, YouTube, Pinterest, X, Threads o LinkedIn)"
METRICA = "webs sin ningún perfil social enlazado en la portada"
CADA_HORAS = 24


def hay_perfil(html):
    for m in util_t7a.URL_SOCIAL.finditer(html or ""):
        p = util_t7a.perfil(m.group(0))
        if p and p[0] != "t.me" and not p[2]:
            return True
    return False


def analizar(n, html):
    if hay_perfil(html):
        return {}
    textos, todos = util_t5b.scripts_propios(n, html)
    if any(hay_perfil(t) for t in textos) or not todos:
        return {}
    return {"sin_redes": "La portada no enlaza ningún perfil de redes sociales; conviene añadir los de la marca."}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
