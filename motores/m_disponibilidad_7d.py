"""Motor: porcentaje de comprobaciones de webs_vivas con todas las webs respondiendo en 7 días (sin red)."""
import datetime as _dt
import os

from motores import comun, util_negocio, util_t6e

NOMBRE = "disponibilidad_7d"
FUNCION = "Calcula en qué porcentaje de las comprobaciones de los últimos 7 días respondieron todas las webs y avisa si baja del 95 %"
METRICA = "porcentaje de comprobaciones correctas en 7 días (0 = aún sin datos)"
CADA_HORAS = 24
DIAS = 7
UMBRAL = 95.0
MINIMO = 6


def _entradas():
    res = []
    for archivo in ("webs_vivas.json", "webs_vivas_datos.json"):
        o = comun.leer_json(os.path.join(comun.ESTADO, archivo), None)
        if isinstance(o, dict) and isinstance(o.get("historial"), list):
            res += o["historial"]
    return res


def run(ctx):
    ahora = comun.ahora()
    desde = ahora - _dt.timedelta(days=DIAS)
    mem = util_negocio.memoria(NOMBRE) or {}
    pasadas = {t: m for t, m in (mem.get("pasadas") or {}).items() if util_t6e.es_numero(m)}
    for h in _entradas():
        if isinstance(h, dict) and h.get("ok") is True and util_t6e.es_numero(h.get("metrica")) and isinstance(h.get("t"), str):
            pasadas[h["t"]] = h["metrica"]
    # solo valen las pasadas con fecha de los últimos 7 días (así la memoria no crece sin fin)
    pasadas = {t: m for t, m in pasadas.items() if comun.desde_iso(t) is not None and comun.desde_iso(t) >= desde}
    if len(pasadas) < MINIMO:
        if pasadas:
            util_negocio.guardar(NOMBRE, dict(mem, pasadas=pasadas), ctx)
        return {"ok": True, "metrica": 0, "avisos": [],
                "detalle": f"Todavía no hay comprobaciones suficientes de webs_vivas ({len(pasadas)} de {MINIMO})"}
    mejor = max(pasadas.values())
    buenas = sum(1 for m in pasadas.values() if m >= mejor)
    pct = 100.0 * buenas / len(pasadas)
    problemas = {}
    if pct < UMBRAL:
        problemas["webs|disponibilidad"] = (f"En los últimos {DIAS} días las webs han respondido todas a la vez en el {pct:.0f} % "
                                            f"de las comprobaciones (lo bueno es {UMBRAL:.0f} % o más); conviene mirar cuáles se caen.")
    return util_t6e.resultado_juntos(
        NOMBRE, problemas, {"webs"}, ctx,
        f"{pct:.1f} % de {len(pasadas)} comprobaciones con todas las webs respondiendo en {DIAS} días (límite {UMBRAL:.0f} %)",
        int(round(pct)), "Disponibilidad:", extra={"pasadas": pasadas})
