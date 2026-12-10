"""Motor: mide el tamaño de la carpeta de estados de los motores (sin red)."""
import os

from motores import comun, util_t6e

NOMBRE = "estado_tamano"
FUNCION = "Mide cuánto pesa la carpeta motores/estado y avisa si pasa de 20 MB, para recortar historiales a tiempo"
METRICA = "MB que pesa la carpeta de estados (0 = aún sin datos)"
CADA_HORAS = 24
LIMITE_MB = 20


def tamanos():
    """[(bytes, ruta relativa)] de todos los archivos de comun.ESTADO."""
    res = []
    for carpeta, _, archivos in os.walk(comun.ESTADO):
        for a in archivos:
            ruta = os.path.join(carpeta, a)
            try:
                if not os.path.islink(ruta):
                    res.append((os.path.getsize(ruta), os.path.relpath(ruta, comun.ESTADO)))
            except OSError:
                continue
    return res


def run(ctx):
    if not os.path.isdir(comun.ESTADO):
        return {"ok": True, "metrica": 0, "detalle": "Todavía no hay carpeta de estados que medir", "avisos": []}
    lista = tamanos()
    if not lista:
        return {"ok": True, "metrica": 0, "detalle": "La carpeta de estados todavía está vacía", "avisos": []}
    mb = sum(b for b, _ in lista) / 1048576
    problemas = {}
    det = f"Los estados pesan {mb:.1f} MB en {len(lista)} archivos (límite {LIMITE_MB} MB)"
    if mb > LIMITE_MB:
        problemas["estado|grande"] = (f"La carpeta de estados de los motores pesa {mb:.1f} MB (el límite cómodo es {LIMITE_MB} MB); "
                                      "conviene recortar los historiales.")
        det += ". Los más grandes: " + ", ".join(f"{r} ({b / 1048576:.1f} MB)" for b, r in sorted(lista, reverse=True)[:3])
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"estado"}, ctx, det, round(mb, 1), "Estados:")
