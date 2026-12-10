"""Motor: avisa de los puntos nuevos de noche/autorizaciones.md respecto a la pasada anterior."""
from motores import util_negocio, util_t6a

NOMBRE = "autorizaciones_nuevas"
FUNCION = "Compara los puntos numerados de autorizaciones.md con los ya vistos y manda un aviso corto con los títulos de los nuevos"
METRICA = "puntos nuevos de autorización desde la pasada anterior"
CADA_HORAS = 3
MAXIMO = 5


def run(ctx):
    texto = util_t6a.leer_noche(ctx, "noche/autorizaciones.md")
    if texto is None:
        return util_t6a.sin_red("noche/autorizaciones.md")
    puntos, _ = util_t6a.puntos_autorizaciones(texto)
    mem = util_negocio.memoria(NOMBRE)
    vistos = set(str(x) for x in (mem or {}).get("vistos", []))
    nuevos = [p for p in puntos if p["num"] not in vistos] if mem is not None else []
    avisos = []
    if nuevos:
        nuevos.sort(key=lambda p: int(p["num"]))
        titulos = ", ".join(f"**{p['titulo']}**" for p in nuevos[:MAXIMO])
        resto = len(nuevos) - MAXIMO
        avisos.append(f"Hay {len(nuevos)} punto(s) nuevo(s) esperando tu sí: {titulos}" + (f" y {resto} más" if resto > 0 else "") + ".")
    todos = vistos | {p["num"] for p in puntos}
    util_negocio.guardar(NOMBRE, {"vistos": sorted(todos, key=int)}, ctx)
    det = f"{len(puntos)} puntos pendientes en autorizaciones.md, {len(nuevos)} nuevos"
    if nuevos:
        det += ": " + ", ".join(p["num"] for p in nuevos[:10])
    elif mem is None:
        det += " (primera pasada: apunto lo que ya hay)"
    return {"ok": True, "metrica": len(nuevos), "detalle": det[:400], "avisos": avisos}
