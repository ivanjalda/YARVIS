"""Motor: avisa si noche/plan.md o noche/autorizaciones.md crecen demasiado."""
from motores import util_t6a

NOMBRE = "plan_tamano"
FUNCION = "Mide en KB plan.md (límite 300) y autorizaciones.md (límite 150) y avisa si crecen demasiado para archivar lo viejo"
METRICA = "archivos de la noche que pasan de su límite de tamaño"
CADA_HORAS = 24
ARCHIVOS = (("plan.md", "noche/plan.md", 300), ("autorizaciones.md", "noche/autorizaciones.md", 150))


def run(ctx):
    leidos, problemas, partes, sin_leer = set(), {}, [], []
    for corto, ruta, limite in ARCHIVOS:
        texto = util_t6a.leer_noche(ctx, ruta)
        if texto is None:
            sin_leer.append(corto)
            continue
        leidos.add(corto)
        kb = len(texto.encode("utf-8")) / 1024
        partes.append(f"{corto} {kb:.0f} KB (límite {limite})")
        if kb > limite:
            problemas[f"{corto}|grande"] = (f"pesa {kb:.0f} KB y el límite cómodo es {limite} KB; "
                                            "conviene archivar lo viejo en otro archivo.")
    if not leidos:
        return util_t6a.sin_red("los archivos de la noche")
    det = "; ".join(partes) + (f"; sin leer: {', '.join(sin_leer)}" if sin_leer else "")
    nombres = {c: r for c, r, _ in ARCHIVOS}
    return util_t6a.cerrar(NOMBRE, problemas, leidos, ctx, nombres, det, len(problemas))
