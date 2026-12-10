"""Motor: avisa de los motores cuya última métrica es más de 3 veces su valor habitual (sin red)."""
from motores import util_t6e

NOMBRE = "metrica_anomala"
FUNCION = "Lee los estados de los motores y avisa si la métrica de la última pasada es más de 3 veces la mediana de su historial"
METRICA = "motores con la métrica disparada (más de 3 veces lo habitual)"
CADA_HORAS = 12
VECES = 3
MINIMO = 5


def run(ctx):
    est = util_t6e.estados()
    juzgados, raros = set(), {}
    for n, e in est.items():
        if n == NOMBRE:
            continue
        j = util_t6e.ultima_y_previas(e, MINIMO)
        if j is None:
            continue
        juzgados.add(n)
        ultimo, previas = j
        med = util_t6e.mediana(previas)
        if med > 0 and ultimo > VECES * med:
            raros[n] = (ultimo, med)
    if not est:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay estados de motores que leer", "avisos": []}
    problemas = {f"{n}|anomala": (f"«{n}» ha medido {util_t6e.fmt(u)} y lo habitual es {util_t6e.fmt(m)} (más de {VECES} veces); "
                                  "conviene mirar qué ha cambiado.") for n, (u, m) in raros.items()}
    det = f"{len(raros)} de {len(juzgados)} motores con la métrica más de {VECES} veces lo habitual"
    if raros:
        mayores = sorted(raros.items(), key=lambda x: -(x[1][0] / x[1][1]))[:5]
        det += ": " + ", ".join(f"{n} ({util_t6e.fmt(u)} frente a {util_t6e.fmt(m)})" for n, (u, m) in mayores)
    return util_t6e.resultado_juntos(NOMBRE, problemas, juzgados, ctx, det, len(raros), "Métricas disparadas:")
