"""Motor: ventas de las últimas 24 h y suscripciones activas en Stripe (SOLO LECTURA)."""
import datetime as _dt

from motores import comun, util_negocio as u

NOMBRE = "ventas_stripe"
FUNCION = "Lee en Stripe (solo lectura) los cobros de 24 h y las suscripciones activas; avisa de cada venta nueva sin datos del cliente"
METRICA = "cobros en las últimas 24 h"
CADA_HORAS = 6

API = "https://api.stripe.com/v1"


def _get(url, clave):
    # Siempre GET y sin cuerpo: este motor nunca escribe en Stripe.
    return comun.http_json(url, {"Authorization": "Bearer " + clave}, None, "GET")


def _importe(cobro):
    try:
        return int(cobro.get("amount", 0)) / 100.0
    except Exception:
        return 0.0


def run(ctx):
    clave = comun.env("STRIPE_KEY")
    if not clave:
        return {"ok": True, "metrica": None, "detalle": "sin clave de lectura", "avisos": []}
    desde = int((comun.ahora() - _dt.timedelta(hours=24)).timestamp())
    c, d = _get(f"{API}/charges?created[gte]={desde}&limit=100", clave)
    if c != 200 or not isinstance(d, dict) or not isinstance(d.get("data"), list):
        return {"ok": False, "metrica": None, "detalle": "No pude leer los cobros de Stripe", "avisos": []}
    cobros = [x for x in d["data"] if isinstance(x, dict) and x.get("paid") and not x.get("refunded")]
    por_moneda = {}
    for x in cobros:
        m = str(x.get("currency", "?")).upper()
        por_moneda[m] = por_moneda.get(m, 0.0) + _importe(x)

    activas = None
    c2, d2 = _get(f"{API}/subscriptions?status=active&limit=100", clave)
    if c2 == 200 and isinstance(d2, dict) and isinstance(d2.get("data"), list):
        activas = len(d2["data"])
        if d2.get("has_more"):
            activas = str(activas) + "+"

    previo = u.memoria(NOMBRE)
    vistos = list((previo or {}).get("vistos", []))
    nuevos = [x for x in cobros if x.get("id") not in vistos]
    avisos = []
    if previo is not None:  # la primera vez solo se anota lo que ya había
        for x in nuevos[:5]:
            avisos.append(f"Venta nueva: {_importe(x):.2f} {str(x.get('currency', '?')).upper()}")
        if len(nuevos) > 5:
            avisos.append(f"Y {len(nuevos) - 5} ventas nuevas más")
    vistos = (vistos + [x.get("id") for x in nuevos if x.get("id")])[-500:]
    u.guardar(NOMBRE, {"vistos": vistos}, ctx)

    importes = ", ".join(f"{v:.2f} {k}" for k, v in sorted(por_moneda.items())) or "0"
    det = f"{len(cobros)} cobros en 24 h ({importes}); suscripciones activas: {activas if activas is not None else 'sin dato'}"
    return {"ok": True, "metrica": len(cobros), "detalle": det, "avisos": avisos}
