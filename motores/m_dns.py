"""Motor: comprueba que cada dominio resuelve en DNS."""
import os
import socket

from motores import comun, negocios

NOMBRE = "dns"
FUNCION = "Comprueba que cada dominio resuelve en DNS y avisa si deja de resolver o vuelve"
METRICA = "dominios que resuelven"
CADA_HORAS = 6


def _resuelve(dominio):
    try:
        return bool(socket.getaddrinfo(dominio, 443))
    except Exception:
        return False


def run(ctx):
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    antes = (comun.leer_json(ruta, {}) or {}).get("fallan", [])
    fallan, total = [], 0
    for n in negocios.NEGOCIOS:
        d = n.get("dominio")
        if not d:
            continue
        total += 1
        if not (_resuelve(d) or _resuelve(d)):
            fallan.append(d)
    if total and len(fallan) == total:
        return {"ok": False, "metrica": 0, "detalle": "Ningún dominio resuelve: parece que no hay conexión desde aquí", "avisos": []}
    avisos = []
    nuevos = sorted(d for d in fallan if d not in antes)
    vueltos = sorted(d for d in antes if d not in fallan)
    if nuevos:
        avisos.append("Dominio que deja de resolver (DNS): " + ", ".join(nuevos))
    if vueltos:
        avisos.append("Dominio que vuelve a resolver: " + ", ".join(vueltos))
    if not ctx.get("seco"):
        comun.guardar_json(ruta, {"fallan": sorted(fallan), "ultima": comun.iso()})
    return {"ok": True, "metrica": total - len(fallan),
            "detalle": f"{total - len(fallan)} de {total} dominios resuelven" + (f"; fallan: {', '.join(sorted(fallan))}" if fallan else ""),
            "avisos": avisos}
