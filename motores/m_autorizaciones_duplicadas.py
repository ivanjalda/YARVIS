"""Motor: avisa de puntos pendientes de autorizaciones.md con el mismo título en negrita."""
from motores import util_t6a, util_t6e

NOMBRE = "autorizaciones_duplicadas"
FUNCION = "Busca en autorizaciones.md puntos pendientes que repiten el mismo título en negrita (solo informa)"
METRICA = "títulos repetidos en autorizaciones pendientes"
CADA_HORAS = 12


def run(ctx):
    texto = util_t6a.leer_noche(ctx, "noche/autorizaciones.md")
    if texto is None:
        return util_t6a.sin_red("noche/autorizaciones.md")
    puntos, _ = util_t6a.puntos_autorizaciones(texto)
    grupos = {}
    for p in puntos:
        if not p["texto"].lstrip().startswith("**"):
            continue
        clave = util_t6a.palabras(p["titulo"])
        if clave and p["titulo"] != "sin título":
            grupos.setdefault(clave, []).append(p)
    repetidos = {k: v for k, v in grupos.items() if len(v) > 1}
    problemas = {}
    for k, v in repetidos.items():
        nums = ", ".join(p["num"] for p in v)
        problemas[f"yarvis|dup:{k.replace(' ', '_')[:60]}"] = (
            f"Los puntos {nums} de autorizaciones tienen el mismo título «{v[0]['titulo']}»; conviene dejar uno solo.")
    det = f"{len(puntos)} puntos pendientes, {len(repetidos)} títulos repetidos"
    if repetidos:
        det += ": " + ", ".join(v[0]["titulo"] for v in repetidos.values())
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"yarvis"}, ctx, det, len(repetidos), "Puntos repetidos en autorizaciones:")
