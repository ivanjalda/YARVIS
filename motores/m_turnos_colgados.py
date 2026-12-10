"""Motor: avisa de los turnos de YARVIS que empezaron («en curso») y nadie cerró en 2 horas."""
from motores import comun, util_t6a

NOMBRE = "turnos_colgados"
FUNCION = "Mira los últimos 100 cambios de YARVIS y avisa de los turnos «en curso» que no se cerraron (publicados/revisado) en 2 h"
METRICA = "turnos en curso sin cerrar tras 2 h"
CADA_HORAS = 2
HORAS = 2


def run(ctx):
    repo = util_t6a.repo_yarvis(ctx)
    lista, _ = util_t6a.commits(repo)
    if lista is None:
        return util_t6a.sin_red("los cambios de YARVIS")
    ahora = comun.ahora()
    pref = util_t6a.prefijo_yarvis(ctx)
    inicios, cierres = [], []
    for c in lista:
        t = util_t6a.turno_de(c["msg"])
        if not t or c["fecha"] is None:
            continue
        hhmm, resto = t
        if "publicad" in resto or "revisad" in resto:
            cierres.append((hhmm, c["fecha"]))
        elif "en curso" in resto:
            inicios.append((hhmm, c))
    problemas, cerrados, colgados = {}, set(), []
    for hhmm, c in inicios:
        clave = f"{pref}|turno{hhmm.replace(':', '')}_{c['sha']}"
        limite = c["fecha"] + util_t6a.hace(HORAS)
        if any(h == hhmm and c["fecha"] <= f <= limite for h, f in cierres):
            cerrados.add(clave)
        elif ahora > limite:
            cuerpo = " ".join(c["msg"].split("\n")[0].split(":", 2)[-1].split())[:70]
            problemas[clave] = (f"El turno de las {hhmm} («{cuerpo}») lleva más de {HORAS} horas en curso "
                                "sin cerrarse; conviene revisar que terminó bien.")
            colgados.append(hhmm)
    if not inicios:
        det = "Sin turnos «en curso» en los últimos cambios de YARVIS"
    else:
        det = f"{len(inicios)} turnos en curso mirados en YARVIS, {len(problemas)} sin cerrar"
        if colgados:
            det += ": " + ", ".join(sorted(colgados))
    return util_t6a.cerrar(NOMBRE, problemas, {pref}, ctx, {pref: "YARVIS"}, det, len(problemas),
                           arreglo_valido=lambda k: k in cerrados)
