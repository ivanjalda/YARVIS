"""Motor 5: qué puntos de la cola afectan a cada negocio."""
from yarvis_motores import comun
from yarvis_motores.m04_cola import clasificar

NUMERO = 5
NOMBRE = "cola_por_negocio"
FUNCION = "Reparte los puntos de la cola entre los 16 negocios (directos y generales) y marca los negocios sin atención"


def run(ctx):
    filas = comun.filas_cola(ctx.local("noche/plan.md"))
    if not filas:
        return {"ok": False, "metrica": 0, "resumen": "Sin tabla de cola", "datos": {}, "avisos": []}
    por = {n: {"directos": [], "generales": [], "abiertos": 0} for n in comun.NOMBRES}
    for f in filas:
        cab = f["negocio"] + " " + f["repo"]
        nombrados = comun.reconocer(cab)
        general = "varios" in f["repo"].lower() or not nombrados
        c = clasificar(f["estado"])
        for n in (comun.NOMBRES if general and not nombrados else nombrados):
            clave = "generales" if general and not nombrados else "directos"
            por[n][clave].append(f["punto"])
            if c in ("pendiente", "en_curso", "a_medias"):
                por[n]["abiertos"] += 1
    sin_directos = [n for n, v in por.items() if not v["directos"]]
    mas = sorted(por.items(), key=lambda kv: -kv[1]["abiertos"])[:3]
    return {"ok": True, "metrica": len(sin_directos),
            "resumen": f"{len(sin_directos)} negocios sin punto propio en la cola; más cargados: " + ", ".join(f"{n} ({v['abiertos']})" for n, v in mas),
            "datos": {"por_negocio": por}, "avisos": [], "riesgo": {n: 1 for n in sin_directos}, "aprendido": {}}
