"""Motor: avisa de los puntos pendientes de noche/autorizaciones.md que se marcan como urgentes."""
from motores import util_t6a

NOMBRE = "autorizaciones_urgentes"
FUNCION = "Cuenta los puntos pendientes de autorizaciones.md cuyo texto dice «urgente» y avisa solo de los nuevos"
METRICA = "puntos pendientes marcados como urgentes"
CADA_HORAS = 6


def run(ctx):
    texto = util_t6a.leer_noche(ctx, "noche/autorizaciones.md")
    if texto is None:
        return util_t6a.sin_red("noche/autorizaciones.md")
    pref = util_t6a.prefijo_yarvis(ctx)
    puntos, _ = util_t6a.puntos_autorizaciones(texto)
    urgentes = [p for p in puntos if "urgente" in util_t6a.norm(p["texto"])]
    problemas = {f"{pref}|urg{p['num']}": f"El punto {p['num']} «{p['titulo']}» está marcado como urgente y espera tu sí." for p in urgentes}
    det = f"{len(urgentes)} de {len(puntos)} puntos pendientes son urgentes"
    if urgentes:
        det += " (puntos " + ", ".join(p["num"] for p in urgentes[:15]) + ")"
    return util_t6a.cerrar(NOMBRE, problemas, {pref}, ctx, {pref: "autorizaciones"}, det, len(problemas), solo_nuevas=True)
