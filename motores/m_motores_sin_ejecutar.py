"""Motor: avisa de los motores que llevan más de 3 veces su intervalo sin ejecutarse (sin red)."""
import glob
import os

from motores import comun, util_t6e

NOMBRE = "motores_sin_ejecutar"
FUNCION = "Mira cuándo se ejecutó cada motor por última vez y avisa si lleva más de 3 veces su intervalo (mínimo 6 horas) sin hacerlo"
METRICA = "motores sin ejecutarse a su hora"
CADA_HORAS = 6
VECES = 3
MINIMO_H = 6


def _existentes():
    """Nombres de los motores que hay en motores/ (vacío si no se puede saber)."""
    return {os.path.basename(r)[2:-3] for r in glob.glob(os.path.join(comun.RAIZ, "motores", "m_*.py"))}


def run(ctx):
    est = util_t6e.estados()
    if not est:
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay estados de motores que leer", "avisos": []}
    existentes = _existentes()
    ahora = comun.ahora()
    leidos, parados = set(), {}
    for n, e in est.items():
        if n == NOMBRE or (existentes and n not in existentes):
            continue  # un motor que ya no existe no cuenta
        ultima = comun.desde_iso(e.get("ultima", ""))
        cada = e.get("cada_horas")
        if ultima is None or not util_t6e.es_numero(cada) or cada <= 0:
            continue
        leidos.add(n)
        horas = (ahora - ultima).total_seconds() / 3600
        if horas > max(VECES * cada, MINIMO_H):
            parados[n] = (horas, cada)
    problemas = {f"{n}|parado": (f"«{n}» lleva {int(h)} horas sin ejecutarse y le tocaba cada {util_t6e.fmt(c)}; "
                                 "conviene mirar que su proceso siga activo.") for n, (h, c) in parados.items()}
    det = f"{len(parados)} de {len(leidos)} motores sin ejecutarse a su hora"
    if parados:
        det += ": " + ", ".join(f"{n} ({int(h)} h)" for n, (h, _) in sorted(parados.items(), key=lambda x: -x[1][0])[:8])
    return util_t6e.resultado_juntos(NOMBRE, problemas, leidos, ctx, det, len(parados), "Motores parados:")
