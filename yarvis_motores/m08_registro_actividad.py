"""Motor 8: líneas del «Registro de la noche» de plan.md por día y negocio."""
import datetime as dt
from yarvis_motores import comun

NUMERO = 8
NOMBRE = "registro_actividad"
FUNCION = "Cuenta las líneas del registro por día y negocio y aprende cuántas escribe cada día normalmente"


def run(ctx):
    lineas = comun.lineas_registro(ctx.local("noche/plan.md"))
    if not lineas:
        return {"ok": False, "metrica": 0, "resumen": "Sin registro en noche/plan.md", "datos": {}, "avisos": []}
    hoy = comun.ahora().date()
    por_dia, por_neg, sin_fecha = {}, {}, 0
    for l in lineas:
        f = comun.fecha_linea(l)
        if f is None:
            sin_fecha += 1
        else:
            d = f.isoformat()
            por_dia[d] = por_dia.get(d, 0) + 1
        for n in comun.reconocer(l, 90):
            por_neg[n] = por_neg.get(n, 0) + 1
    ultimos = sorted(por_dia.items())[-7:]
    media = (sum(v for _, v in ultimos) / len(ultimos)) if ultimos else 0
    mem = ctx.memoria(NOMBRE)
    base = mem.get("media_diaria", media)
    base = round(0.7 * base + 0.3 * media, 2)
    sin_actividad = [n for n in comun.NOMBRES if n not in por_neg]
    hoy_n = por_dia.get(hoy.isoformat(), 0)
    avisos = []
    ayer = (hoy - dt.timedelta(days=1)).isoformat()
    if base >= 3 and por_dia.get(ayer, 0) == 0 and hoy_n == 0:
        avisos.append(("registro_parado", "El registro de la noche no tiene ninguna línea fechada de ayer ni de hoy: puede que el trabajo se haya parado."))
    return {"ok": True, "metrica": len(lineas),
            "resumen": f"{len(lineas)} líneas en el registro ({hoy_n} fechadas hoy, {sin_fecha} sin fecha); media {media:.1f}/día; {len(sin_actividad)} negocios sin mención",
            "datos": {"por_dia": dict(ultimos), "por_negocio": por_neg, "sin_mencion": sin_actividad, "lineas_sin_fecha": sin_fecha},
            "avisos": avisos, "riesgo": {n: 1 for n in sin_actividad}, "aprendido": {"media_diaria": base}}
