"""Motor: avisa si en YARVIS no hay ningún cambio de una persona o de Claude desde hace más de 4 horas."""
from motores import comun, util_t6a

NOMBRE = "silencio_commits"
FUNCION = "Cuenta las horas desde el último cambio de una persona o de Claude en YARVIS (sin contar robots) y avisa si pasan de 4"
METRICA = "horas desde el último cambio de una persona o de Claude"
CADA_HORAS = 2
LIMITE_H = 4


def run(ctx):
    repo = util_t6a.repo_yarvis(ctx)
    lista, _ = util_t6a.commits(repo)
    if lista is None:
        return util_t6a.sin_red("los cambios de YARVIS")
    pref = util_t6a.prefijo_yarvis(ctx)
    ahora = comun.ahora()
    fechas = [c["fecha"] for c in lista if c["fecha"] is not None]
    if not fechas:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay cambios de YARVIS que mirar", "avisos": []}
    humanos = [c["fecha"] for c in lista if c["fecha"] is not None and not util_t6a.es_bot(c)]
    if humanos:
        horas, minimo = util_t6a.horas_desde(max(humanos), ahora), False
    else:  # solo robots en los últimos cambios: al menos ha pasado lo que tarda el más antiguo
        horas, minimo = util_t6a.horas_desde(min(fechas), ahora), True
    problemas = {}
    if horas > LIMITE_H:
        problemas[pref + "|silencio"] = (f"Hace {'más de ' if minimo else ''}{int(horas)} horas que no hay ningún cambio de una persona "
                                         "ni de Claude; conviene retomar el trabajo.")
    det = f"Último cambio de una persona o de Claude en YARVIS: hace {'más de ' if minimo else ''}{horas:.1f} h"
    if horas > LIMITE_H:
        det += f" (aviso a partir de {LIMITE_H} h)"
    return util_t6a.cerrar(NOMBRE, problemas, {pref}, ctx, {pref: "YARVIS"}, det, round(horas, 1))
