"""Motor: lista los motores que tardan más de 60 segundos en ejecutarse (sin red)."""
import glob
import os

from motores import comun, util_t4

NOMBRE = "motores_lentos"
FUNCION = "Lee los estados de los motores y avisa de los que tardan más de 60 segundos"
METRICA = "motores que tardan más de 60 s"
CADA_HORAS = 6
SEGUNDOS = 60


def estados():
    """{nombre_motor: segundos} de los estados guardados que traen «segundos»."""
    res = {}
    for ruta in sorted(glob.glob(os.path.join(comun.ESTADO, "*.json"))):
        base = os.path.basename(ruta)[:-5]
        if base.startswith("_") or base.endswith("_datos") or base == "resumen":
            continue
        est = comun.leer_json(ruta, None)
        if isinstance(est, dict) and isinstance(est.get("segundos"), (int, float)) and not isinstance(est.get("segundos"), bool):
            res[str(est.get("nombre") or base)] = float(est["segundos"])
    return res


def run(ctx):
    seg = estados()
    if not seg:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay estados de motores con tiempos que leer", "avisos": []}
    lentos = {n: s for n, s in seg.items() if s > SEGUNDOS}
    problemas = {f"{n}|lento": f"{n} tarda {int(s)} segundos en ejecutarse; conviene aligerarlo." for n, s in lentos.items()}
    det = f"{len(lentos)} de {len(seg)} motores tardan más de {SEGUNDOS} s"
    if lentos:
        det += ": " + ", ".join(f"{n} ({int(s)} s)" for n, s in sorted(lentos.items(), key=lambda x: -x[1]))
    return util_t4.resultado_simple(NOMBRE, problemas, set(seg), ctx, {}, det, len(lentos))
