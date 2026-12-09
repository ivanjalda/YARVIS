"""Motor: comprueba que los enlaces a Telegram (t.me) de la portada existen."""
from motores import util_t3, webs, webs2

NOMBRE = "enlaces_telegram"
FUNCION = "Comprueba que los enlaces a canales o bots de Telegram (t.me) de la portada no dan error 404"
METRICA = "webs con enlaces de Telegram rotos"
CADA_HORAS = 24
MAXIMO = 5


def analizar(n, html):
    vistos = []
    for href, _, _ in webs2.enlaces(html):
        u = webs2.absoluta(webs.portada(n), href)
        if u and (webs2.host(u) in ("t.me", "www.t.me")) and u not in vistos:
            vistos.append(u)
    p = {}
    for u in vistos[:MAXIMO]:
        c, _, _ = util_t3.cabs(u, "GET")
        if c == 404:
            p["tg:" + u.replace("|", "%7C")] = f"El enlace de Telegram {u} no existe (error 404)."
    return p


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
