"""Motor: avisa de los negocios que no aparecen en ningún turno de YARVIS en 48 horas."""
from motores import comun, util_negocio, util_t6a

NOMBRE = "negocios_sin_turno"
FUNCION = "Busca cada negocio en los mensajes «Turno …» de los últimos cambios de YARVIS y avisa de los que llevan 48 h sin turno"
METRICA = "negocios sin ningún turno en 48 h"
CADA_HORAS = 12
HORAS = 48


def _variantes(nombres):
    """Por nombre de marca: formas con las que puede aparecer escrito (sin mayúsculas ni tildes)."""
    res = {}
    for n in nombres:
        p = util_t6a.palabras(n).split()
        v = {" ".join(p)}
        if len(p) > 1:
            if len(util_t6a.compacto(n)) >= 6:
                v.add(util_t6a.compacto(n))
            if len(p[0]) >= 5:
                v.add(p[0])  # «Nexus» vale por «Nexus Terminal»: ante la duda se da por mencionado
        res[n] = {x for x in v if x}
    return res


def run(ctx):
    repo = util_t6a.repo_yarvis(ctx)
    ahora = comun.ahora()
    desde = ahora - util_t6a.hace(HORAS)
    lista, completo = util_t6a.commits(repo, paginas=3, hasta=desde)
    if lista is None:
        return util_t6a.sin_red("los cambios de YARVIS")
    if not completo:
        return {"ok": True, "metrica": 0, "avisos": [],
                "detalle": "Los últimos cambios de YARVIS no llegan a cubrir 48 h; no saco conclusiones esta vez"}
    turnos = [c["msg"] for c in lista if c["fecha"] is not None and c["fecha"] >= desde and util_t6a.turno_de(c["msg"])]
    if not turnos:
        return {"ok": True, "metrica": 0, "avisos": [], "detalle": "Todavía no hay mensajes «Turno» en las últimas 48 h"}
    texto = [util_t6a.palabras(m) for m in turnos]
    junto = " ".join(texto)
    pegado = util_t6a.compacto(junto)
    sin_turnos = ("ceo-community16", "agente-tiendas")  # no son webs: no tienen turno
    lista_n = [n for n in util_negocio.repos() if util_negocio.corto(n["repo"]).lower() not in sin_turnos]
    var = _variantes([n["nombre"] for n in lista_n])
    problemas, nombres, leidos = {}, {}, set()
    for n in lista_n:
        k = util_negocio.corto(n["repo"])
        nombres[k] = n["nombre"]
        leidos.add(k)
        esta = any((f" {v} " in f" {junto} ") or (" " not in v and len(v) >= 6 and v in pegado) for v in var[n["nombre"]])
        if not esta:
            problemas[f"{k}|sinturno"] = f"No ha tenido ningún turno en las últimas {HORAS} horas; conviene darle su turno."
    det = f"{len(lista_n) - len(problemas)} de {len(lista_n)} negocios con turno en {HORAS} h"
    if problemas:
        det += "; sin turno: " + ", ".join(nombres[k.split("|")[0]] for k in sorted(problemas))
    return util_t6a.cerrar(NOMBRE, problemas, leidos, ctx, nombres, det, len(problemas))
