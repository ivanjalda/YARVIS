"""Motor: mira el último commit de cada repo y avisa de los negocios sin actividad en 24 o 48 horas."""
from motores import comun, util_t3

NOMBRE = "conversaciones_activas"
FUNCION = "Mira el último commit de cada repo y avisa de los negocios sin actividad en 24 h y en 48 h"
METRICA = "negocios sin actividad en las últimas 24 h"
CADA_HORAS = 6


def run(ctx):
    ahora = comun.ahora()

    def comprobar(n):
        f = util_t3.fecha_commit(n["repo"])
        if f is None:
            return {"cargo": False}
        horas = (ahora - f).total_seconds() / 3600
        p = {}
        if horas > 24:
            p["24h"] = "No tiene actividad (commits) en las últimas 24 h."
        if horas > 48:
            p["48h"] = f"Lleva más de 48 h sin actividad (último cambio hace {int(horas // 24)} días)."
        return {"cargo": True, "problemas": p}
    r = util_t3.correr_repos(NOMBRE, comprobar, ctx, que="repos")
    if r["ok"]:
        r["detalle"] = r["detalle"].replace("con problemas", "sin actividad en 24 h")
    return r
