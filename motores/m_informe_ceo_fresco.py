"""Motor: comprueba que estado/INFORME.md del CEO se ha actualizado hace menos de 3 horas."""
from motores import comun, util_t3, util_t4

NOMBRE = "informe_ceo_fresco"
FUNCION = "Comprueba que el informe del CEO (estado/INFORME.md) se actualizó hace menos de 3 h; avisa si se queda viejo y si vuelve"
METRICA = "horas desde la última actualización del informe del CEO"
CADA_HORAS = 1
REPO = "ivanjalda/CEO-Community16"
RUTA = "estado/INFORME.md"
MAX_HORAS = 3


def run(ctx):
    f = util_t3.fecha_commit(REPO, RUTA)
    if f is None:
        return {"ok": False, "metrica": None, "detalle": f"No pude leer la fecha de {RUTA} en {REPO.split('/')[-1]}; no cambio nada", "avisos": []}
    horas = (comun.ahora() - f).total_seconds() / 3600
    problemas = {}
    if horas > MAX_HORAS:
        problemas["informe|viejo"] = f"El informe del CEO lleva {int(horas)} horas sin actualizarse; conviene mirar si el CEO sigue trabajando."
    r = util_t4.resultado_simple(
        NOMBRE, problemas, {"informe"}, ctx, {"informe": "Informe del CEO"},
        f"Informe del CEO actualizado hace {horas:.1f} h" + (" (viejo)" if problemas else ""), round(horas, 1))
    r["avisos"] = [a.replace("Arreglado en Informe del CEO, antes: ", "El informe del CEO vuelve a estar al día; antes: ") for a in r["avisos"]]
    return r
