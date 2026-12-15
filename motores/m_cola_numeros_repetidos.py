"""Motor: avisa de números de fila repetidos en la tabla Cola de plan.md."""
from motores import util_t6a, util_t6e

NOMBRE = "cola_numeros_repetidos"
FUNCION = "Mira la tabla Cola de plan.md y avisa si algún número de fila aparece más de una vez"
METRICA = "números repetidos en la cola"
CADA_HORAS = 12


def run(ctx):
    texto = util_t6a.leer_noche(ctx, "noche/plan.md")
    if texto is None:
        return util_t6a.sin_red("noche/plan.md")
    filas = util_t6a.filas_cola(texto)
    if not filas:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay tabla Cola con filas en plan.md", "avisos": []}
    cuenta = {}
    for f in filas:
        cuenta[f["id"]] = cuenta.get(f["id"], 0) + 1
    rep = {k: n for k, n in cuenta.items() if n > 1}
    problemas = {f"yarvis|fila:{k}": f"El número {k} de la cola aparece {n} veces en plan.md; conviene numerarlas distinto."
                 for k, n in rep.items()}
    det = f"{len(filas)} filas en la cola, {len(rep)} números repetidos"
    if rep:
        det += ": " + ", ".join(sorted(rep)[:15])
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"yarvis"}, ctx, det, len(rep), "Números repetidos en la cola:")
