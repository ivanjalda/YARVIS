"""Motor: comprueba que cada web responde 200 por HTTPS y mide el tiempo."""
import os
import time

from motores import comun, negocios

NOMBRE = "webs_vivas"
FUNCION = "Comprueba que cada dominio responde 200 por HTTPS, mide el tiempo y avisa si una web cae o vuelve"
METRICA = "webs que responden"
CADA_HORAS = 1


def _probar(dominio):
    """(codigo, milisegundos). Reintenta una vez para no avisar por un fallo puntual."""
    for _ in range(2):
        t0 = time.time()
        c, _ = comun.http_json("https://" + dominio + "/", espera=20)
        ms = int((time.time() - t0) * 1000)
        if c == 200:
            return c, ms
    return c, ms


def run(ctx):
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    antes = (comun.leer_json(ruta, {}) or {}).get("caidas", {})
    caidas, tiempos, total = {}, [], 0
    for n in negocios.NEGOCIOS:
        d = n.get("dominio")
        if not d:
            continue
        total += 1
        c, ms = _probar(d)
        if c == 200:
            tiempos.append(ms)
        else:
            caidas[d] = c
    if total and len(caidas) == total and all(v == 0 for v in caidas.values()):
        return {"ok": False, "metrica": 0, "detalle": "Ninguna web responde y sin conexión: no puedo comprobar desde aquí", "avisos": []}
    avisos = []
    nuevas = sorted(d for d in caidas if d not in antes)
    vueltas = sorted(d for d in antes if d not in caidas)
    if nuevas:
        avisos.append("Web caída: " + ", ".join(f"{d} ({'sin respuesta' if caidas[d] == 0 else 'error ' + str(caidas[d])})" for d in nuevas))
    if vueltas:
        avisos.append("Web recuperada: " + ", ".join(vueltas))
    if not ctx.get("seco"):
        comun.guardar_json(ruta, {"caidas": caidas, "ultima": comun.iso()})
    media = int(sum(tiempos) / len(tiempos)) if tiempos else 0
    return {"ok": True, "metrica": total - len(caidas),
            "detalle": f"{total - len(caidas)} de {total} webs responden; tiempo medio {media} ms"
                       + (f"; caídas: {', '.join(sorted(caidas))}" if caidas else ""),
            "avisos": avisos}
