"""Motor: detecta motores que alternan entre bien y mal (sin red)."""
import glob
import os

from motores import comun, util_t4

NOMBRE = "motores_intermitentes"
FUNCION = "Avisa de los motores cuyas últimas 10 ejecuciones alternan entre bien y fallo 3 o más veces"
METRICA = "motores intermitentes"
CADA_HORAS = 12
ULTIMAS = 10
CAMBIOS = 3


def cambios_de(hist):
    oks = [bool(h.get("ok")) for h in hist[-ULTIMAS:] if isinstance(h, dict)]
    return sum(1 for a, b in zip(oks, oks[1:]) if a != b)


def run(ctx):
    leidos, malos = {}, {}
    for ruta in sorted(glob.glob(os.path.join(comun.ESTADO, "*.json"))):
        base = os.path.basename(ruta)[:-5]
        if base.startswith("_") or base.endswith("_datos") or base == "resumen":
            continue
        est = comun.leer_json(ruta, None)
        if not isinstance(est, dict) or not isinstance(est.get("historial"), list):
            continue
        nombre = str(est.get("nombre") or base)
        n = cambios_de(est["historial"])
        leidos[nombre] = n
        if n >= CAMBIOS:
            malos[nombre] = n
    if not leidos:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay historiales de motores que leer", "avisos": []}
    problemas = {f"{n}|intermitente": f"{n} va y viene: ha alternado entre bien y fallo {c} veces en sus últimas {ULTIMAS} ejecuciones."
                 for n, c in malos.items()}
    det = f"{len(malos)} de {len(leidos)} motores intermitentes"
    if malos:
        det += ": " + ", ".join(f"{n} ({c} cambios)" for n, c in sorted(malos.items()))
    return util_t4.resultado_simple(NOMBRE, problemas, set(leidos), ctx, {}, det, len(malos))
