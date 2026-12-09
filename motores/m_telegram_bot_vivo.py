"""Motor: comprueba que la clave del bot de Telegram de YARVIS sigue valiendo (getMe; nunca muestra la clave)."""
from motores import comun, util_negocio

NOMBRE = "telegram_bot_vivo"
FUNCION = "Pregunta a Telegram si el bot de YARVIS sigue vivo y avisa si su clave caduca"
METRICA = "1 si el bot responde, 0 si la clave no vale"
CADA_HORAS = 6
CLAVE = "bot|caducada"


def run(ctx):
    token = comun.env("TELEGRAM_BOT_TOKEN")
    if not token:
        return {"ok": True, "metrica": None, "detalle": "sin clave aquí", "avisos": []}
    c, d = comun.http_json(f"https://api.telegram.org/bot{token}/getMe")
    if c == 0:
        return {"ok": False, "metrica": None, "detalle": "No pude hablar con Telegram (sin conexión); no cambio nada", "avisos": []}
    if c == 200 and isinstance(d, dict) and d.get("ok"):
        caducada = False
    elif c == 401:
        caducada = True
    else:
        return {"ok": False, "metrica": None, "detalle": f"Telegram respondió con el código {c}; no cambio nada", "avisos": []}
    mem = util_negocio.memoria(NOMBRE) or {}
    antes = bool(mem.get("caducada"))
    avisos = []
    if caducada and not antes:
        avisos.append("la clave del bot de YARVIS ha caducado")
    if antes and not caducada:
        avisos.append("la clave del bot de YARVIS vuelve a funcionar")
    util_negocio.guardar(NOMBRE, {"caducada": caducada}, ctx)
    return {"ok": True, "metrica": 0 if caducada else 1,
            "detalle": "La clave del bot de YARVIS ha caducado" if caducada else "El bot de YARVIS responde bien",
            "avisos": avisos}
