"""Motor: avisa de motores con saltos largos entre pasadas en la última semana (GitHub se saltó horarios)."""
from motores import comun, util_t6e

NOMBRE = "huecos_historial"
FUNCION = "Mira el historial de cada motor y avisa si en 7 días hubo un hueco mayor de 3 veces su horario (mínimo 6 h)"
METRICA = "motores con huecos en su historial"
CADA_HORAS = 12
DIAS = 7
VECES = 3
MINIMO_H = 6


def _hueco(est, ahora):
    """Mayor hueco (horas) entre pasadas consecutivas cuyo final cae en los últimos 7 días, y el límite del motor."""
    cada = est.get("cada_horas")
    if not util_t6e.es_numero(cada) or cada <= 0:
        return None
    desde = ahora - comun._dt.timedelta(days=DIAS)
    ts = []
    for h in est.get("historial") or []:
        t = comun.desde_iso(str(h.get("t", ""))) if isinstance(h, dict) else None
        if t is not None:
            ts.append(t)
    ts.sort()
    peor = 0.0
    for a, b in zip(ts, ts[1:]):
        if b >= desde:
            peor = max(peor, (b - a).total_seconds() / 3600)
    return peor, max(VECES * float(cada), MINIMO_H)


def run(ctx):
    ahora = comun.ahora()
    mirados, malos = 0, {}
    for nombre, est in util_t6e.estados().items():
        r = _hueco(est, ahora)
        if r is None:
            continue
        mirados += 1
        if r[0] > r[1]:
            malos[nombre] = r[0]
    if mirados == 0:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay historiales de motores que mirar", "avisos": []}
    problemas = {f"yarvis|hueco:{n}": f"{n} estuvo {int(h)} horas sin ejecutarse entre dos pasadas; GitHub se saltó horarios."
                 for n, h in malos.items()}
    peores = sorted(malos.items(), key=lambda x: -x[1])[:5]
    det = f"{mirados} motores mirados, {len(malos)} con huecos largos"
    if peores:
        det += ": " + ", ".join(f"{n} ({int(h)} h)" for n, h in peores)
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"yarvis"}, ctx, det, len(malos), "Motores con huecos entre pasadas:")
