"""Motor: comprueba que la versión /en/ responde con rapidez."""
import time

from motores import util_t7b, webs

NOMBRE = "tiempo_en"
FUNCION = "Si la portada enlaza /en/, comprueba que esa página responde en menos de 4 segundos (avisa si tarda dos pasadas seguidas)"
METRICA = "webs cuya versión /en/ tarda más de 4 segundos"
CADA_HORAS = 12
LIMITE = 4.0
_reloj = time.monotonic
_pasada = {}
_previas = {}


def analizar(n, html):
    dom = n["dominio"]
    u = util_t7b.url_en(n, html)
    if not u:
        _pasada[dom] = "sin_en"
        return {}
    t0 = _reloj()
    r = webs.fetch(u)
    seg = _reloj() - t0
    if not webs.cargada(r):
        _pasada[dom] = "sin_leer"  # no cargó: no suma ni resta
        return {}
    lenta = seg > LIMITE
    _pasada[dom] = "lenta" if lenta else "rapida"
    if lenta and _previas.get(dom, 0) >= 1:
        return {"tiempo_en": f"La versión en inglés ({u}) tarda {seg:.1f} s en responder (más de 4 s dos pasadas seguidas)."}
    return {}


def run(ctx):
    global _previas
    _pasada.clear()
    _previas = dict(webs.memoria(NOMBRE).get("lentas") or {})
    r = util_t7b.corr(NOMBRE, analizar, ctx)
    if r.get("ok") and not ctx.get("seco", False):
        nuevas = dict(_previas)
        for dom, est in _pasada.items():
            if est == "lenta":
                nuevas[dom] = _previas.get(dom, 0) + 1
            elif est in ("rapida", "sin_en"):
                nuevas.pop(dom, None)
        mem = webs.memoria(NOMBRE)
        mem["lentas"] = nuevas
        webs.guardar(NOMBRE, mem, False)
    return r
