"""Motor: vigila las filas de la cola de noche/plan.md que están «a medias» y avisa si pasan de 3 días."""
from motores import comun, util_negocio, util_t6a

NOMBRE = "cola_a_medias"
FUNCION = "Cuenta las tareas «a medias» de la tabla Cola de plan.md y avisa de las que llevan más de 3 días así"
METRICA = "tareas de la cola «a medias»"
CADA_HORAS = 12
DIAS = 3


def run(ctx):
    texto = util_t6a.leer_noche(ctx, "noche/plan.md")
    if texto is None:
        return util_t6a.sin_red("noche/plan.md")
    filas = util_t6a.filas_cola(texto)
    medias = [f for f in filas if "a medias" in util_t6a.norm(f["estado"])]
    ahora = comun.ahora()
    previas = (util_negocio.memoria(NOMBRE) or {}).get("vistas", {}) or {}
    vistas, avisos = {}, []
    for f in medias:
        reg = previas.get(f["id"])
        tarea = f["tarea"][:60]
        if not (isinstance(reg, dict) and reg.get("tarea") == tarea and comun.desde_iso(reg.get("desde", ""))):
            reg = {"tarea": tarea, "desde": comun.iso(ahora), "avisado": False}
        reg = dict(reg)
        desde = comun.desde_iso(reg["desde"])
        if not reg.get("avisado") and (ahora - desde).total_seconds() > DIAS * 86400:
            reg["avisado"] = True
            avisos.append(f"La tarea {f['id']} de la cola («{tarea}») lleva más de {DIAS} días «a medias»; conviene terminarla o cerrarla.")
        vistas[f["id"]] = reg
    util_negocio.guardar(NOMBRE, {"vistas": vistas}, ctx)
    if medias:
        det = f"{len(medias)} de {len(filas)} tareas de la cola están a medias: " + ", ".join(f["id"] for f in medias[:20])
    elif filas:
        det = f"Ninguna de las {len(filas)} tareas de la cola está a medias"
    else:
        det = "Todavía no hay tabla Cola con tareas en plan.md"
    return {"ok": True, "metrica": len(medias), "detalle": det[:400], "avisos": avisos}
