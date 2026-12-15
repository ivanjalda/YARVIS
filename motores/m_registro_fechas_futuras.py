"""Motor: avisa de líneas del registro de la noche con una fecha y hora que aún no han llegado."""
import datetime as dt
import re

from motores import comun, util_t6a, util_t6e

NOMBRE = "registro_fechas_futuras"
FUNCION = "Mira el registro de la noche y avisa de líneas con fecha y hora más de 30 min por delante de la hora de Madrid (relojes mal puestos)"
METRICA = "líneas del registro con fecha futura"
CADA_HORAS = 6
TOLERANCIA_MIN = 30
FECHA = re.compile(r"(?<!\d)(\d{1,2})/(\d{1,2})(?!\d|/)")
HORA = re.compile(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)")


def _seccion(texto):
    dentro, res = False, []
    for l in texto.splitlines():
        if l.startswith("## "):
            if dentro:
                break
            dentro = l.startswith("## Registro de la noche")
            continue
        if dentro:
            res.append(l)
    return res


def run(ctx):
    texto = util_t6a.leer_noche(ctx, "noche/plan.md")
    if texto is None:
        return util_t6a.sin_red("noche/plan.md")
    madrid = comun.ahora() + dt.timedelta(hours=1)
    futuras, mirados = {}, 0
    for l in _seccion(texto):
        if not re.match(r"^\s*[-*]\s", l):
            continue
        cab = l.split("·")[0] if "·" in l else l[:30]
        d, h = FECHA.search(cab), HORA.search(cab)
        if not (d and h):
            continue
        mirados += 1
        try:
            f = dt.datetime(madrid.year, int(d.group(2)), int(d.group(1)), int(h.group(1)), int(h.group(2)),
                            tzinfo=madrid.tzinfo)
        except ValueError:
            continue
        dif = f - madrid
        if dt.timedelta(minutes=TOLERANCIA_MIN) < dif <= dt.timedelta(days=180):
            etiqueta = f"{int(d.group(1)):02d}/{int(d.group(2)):02d} {int(h.group(1)):02d}:{h.group(2)}"
            futuras[f"yarvis|fut:{util_t6a.compacto(l)[:60]}"] = (
                f"Una línea del registro de la noche tiene la fecha {etiqueta}, más adelante que la hora de Madrid; revisa los relojes.")
    if mirados == 0:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay líneas con fecha y hora en el registro de la noche", "avisos": []}
    det = f"{mirados} líneas con fecha y hora en el registro, {len(futuras)} por delante de la hora de Madrid"
    if futuras:
        det += ": " + "; ".join(v.split("fecha ")[1].split(",")[0] for v in futuras.values())[:200]
    return util_t6e.resultado_juntos(NOMBRE, futuras, {"yarvis"}, ctx, det, len(futuras), "Fechas por delante en el registro:")
