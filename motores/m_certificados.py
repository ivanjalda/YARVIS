"""Motor: días que faltan para que caduque el certificado HTTPS de cada dominio."""
import os
import socket
import ssl
import time

from motores import comun, negocios

NOMBRE = "certificados"
FUNCION = "Mide los días que quedan de certificado HTTPS de cada dominio y avisa si quedan menos de 14"
METRICA = "días mínimos de certificado"
CADA_HORAS = 24

UMBRALES = (14, 7, 3)


def _dias(dominio):
    """Días hasta que caduque el certificado. Lanza excepción si no se puede leer."""
    ctx = ssl.create_default_context()
    with socket.create_connection((dominio, 443), timeout=10) as s:
        with ctx.wrap_socket(s, server_hostname=dominio) as t:
            cert = t.getpeercert()
    return int((ssl.cert_time_to_seconds(cert["notAfter"]) - time.time()) // 86400)


def _nivel(dias):
    n = 0
    for i, u in enumerate(UMBRALES, 1):
        if dias < u:
            n = i
    return n


def run(ctx):
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    antes = (comun.leer_json(ruta, {}) or {}).get("niveles", {})
    dias, errores, niveles = {}, {}, {}
    for n in negocios.NEGOCIOS:
        d = n.get("dominio")
        if not d:
            continue
        try:
            dias[d] = _dias(d)
            niveles[d] = _nivel(dias[d])
        except Exception as e:
            errores[d] = str(e)[:80]
    if not dias:
        return {"ok": False, "metrica": 0, "detalle": "No pude leer ningún certificado (sin conexión): " + (next(iter(errores.values()), "")), "avisos": []}
    avisos = []
    subidos = sorted(d for d in niveles if niveles[d] > antes.get(d, 0))
    renovados = sorted(d for d in niveles if niveles[d] == 0 and antes.get(d, 0) > 0)
    if subidos:
        avisos.append("Certificado HTTPS a punto de caducar: " + ", ".join(
            f"{d} ({'ya caducado' if dias[d] < 0 else 'quedan %d días' % dias[d]})" for d in subidos))
    if renovados:
        avisos.append("Certificado renovado: " + ", ".join(renovados))
    # lo que no se pudo leer ahora conserva su nivel anterior
    for d in errores:
        if d in antes:
            niveles[d] = antes[d]
    if not ctx.get("seco"):
        comun.guardar_json(ruta, {"niveles": niveles, "ultima": comun.iso()})
    minimo = min(dias.values())
    det = f"{len(dias)} certificados leídos; el que antes caduca tiene {minimo} días"
    if errores:
        det += f"; no se pudo leer: {', '.join(sorted(errores))}"
    return {"ok": True, "metrica": minimo, "detalle": det, "avisos": avisos}
