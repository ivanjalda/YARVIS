"""Ayudas de la tanda 6e de motores de autocontrol (solo librería estándar, solo lectura).

No es un motor (no empieza por m_). Estos motores leen sobre todo los estados que dejan los demás
motores en comun.ESTADO (<nombre>.json con historial, segundos, ultima, metrica, cada_horas) y archivos locales.
"""
import glob
import os
import statistics

from motores import comun, util_t4


def es_numero(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def fmt(x):
    return f"{x:g}" if es_numero(x) else str(x)


def estados():
    """{nombre_motor: estado} de los estados guardados (sin _datos, resumen ni archivos que empiezan por _)."""
    res = {}
    for ruta in sorted(glob.glob(os.path.join(comun.ESTADO, "*.json"))):
        base = os.path.basename(ruta)[:-5]
        if base.startswith("_") or base.endswith("_datos") or base == "resumen":
            continue
        est = comun.leer_json(ruta, None)
        if isinstance(est, dict):
            res[str(est.get("nombre") or base)] = est
    return res


def mediana(valores):
    return statistics.median(valores) if valores else 0


def ultima_y_previas(est, minimo_previas=5):
    """(métrica de la última pasada, [métricas de las pasadas correctas anteriores]) o None si no se puede juzgar.
    Solo cuenta si la última entrada del historial es una pasada correcta con número."""
    hist = est.get("historial") if isinstance(est, dict) else None
    if not isinstance(hist, list) or not hist:
        return None

    def valida(h):
        return isinstance(h, dict) and h.get("ok") is True and es_numero(h.get("metrica"))
    if not valida(hist[-1]):
        return None
    previas = [h["metrica"] for h in hist[:-1] if valida(h)]
    if len(previas) < minimo_previas:
        return None
    return hist[-1]["metrica"], previas


def juntar(intro, textos, maximo=5):
    """Un solo mensaje con varios textos (hasta 'maximo') y un 'Y N más' si sobran."""
    cuerpo = " ".join(textos[:maximo])
    if len(textos) > maximo:
        cuerpo += f" Y {len(textos) - maximo} más; mira el resumen de YARVIS."
    return (intro + " " + cuerpo).strip()


def resultado_juntos(nombre, problemas, leidos, ctx, detalle, metrica, intro, extra=None):
    """Compara con la memoria (línea base la primera vez) y devuelve como máximo un aviso de lo nuevo
    y uno de lo arreglado."""
    nuevas, arregladas, antes, _ = util_t4.cambios(nombre, problemas, leidos, ctx, extra)
    avisos = []
    if nuevas:
        avisos.append(juntar(intro, [problemas[k] for k in nuevas]))
    if arregladas:
        avisos.append(juntar("Arreglado, antes:", [antes.get(k) or k.split("|", 1)[-1] for k in arregladas]))
    return {"ok": True, "metrica": metrica, "detalle": util_t4.recortar(detalle), "avisos": avisos}
