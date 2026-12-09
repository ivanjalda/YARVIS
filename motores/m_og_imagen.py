"""Motor: comprueba que la imagen para compartir (og:image) de la portada existe."""
from motores import util_t3, webs, webs2

NOMBRE = "og_imagen"
FUNCION = "Comprueba que la imagen que se ve al compartir la portada en redes (og:image) existe y responde"
METRICA = "webs con la imagen de compartir rota"
CADA_HORAS = 24
IGNORAR = (0, 401, 403, 429)  # sin red o bloqueo a robots: no es prueba de imagen rota


def analizar(n, html):
    img = (webs.Pagina(html).metas.get("og:image") or "").strip()
    if not img:
        return {}  # que falte lo avisa el motor «compartir»
    u = webs2.absoluta(webs.portada(n), img)
    if not u:
        return {}
    c, _, _ = util_t3.cabs(u, "HEAD")
    if c in (400, 405, 501):
        c, _, _ = util_t3.cabs(u, "GET")
    if c in IGNORAR or 200 <= c < 400:
        return {}
    return {"og_imagen": f"La imagen para compartir (og:image) no responde (error {c}): {u}"}


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
