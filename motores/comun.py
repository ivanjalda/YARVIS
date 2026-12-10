"""Herramientas comunes para los motores de YARVIS (solo librería estándar).

Cada motor es un archivo motores/m_<nombre>.py con:
    NOMBRE = "nombre_corto"          # único
    FUNCION = "qué hace, en una línea"
    METRICA = "qué número mide"
    CADA_HORAS = 1                    # cada cuántas horas se ejecuta
    def run(ctx): ... return {"ok": True, "metrica": 0, "detalle": "texto corto", "avisos": []}

Reglas: nada de pagos, precios, Stripe en escritura, borrar datos ni publicar fuera.
Los avisos de Telegram se mandan solo una vez cada 24 h por texto (sin repetir).
Nunca se usa getUpdates aquí (el bot lo lee motor.py).
"""
import datetime as _dt
import hashlib
import json
import os
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADO = os.path.join(RAIZ, "motores", "estado")
UA = "yarvis-motores"


def ahora():
    return _dt.datetime.now(_dt.timezone.utc)


def iso(d=None):
    return (d or ahora()).strftime("%Y-%m-%dT%H:%M:%SZ")


def desde_iso(texto):
    try:
        return _dt.datetime.strptime(texto, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=_dt.timezone.utc)
    except Exception:
        return None


def env(nombre, defecto=""):
    return os.environ.get(nombre, defecto).strip()


def leer_json(ruta, defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def guardar_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1, sort_keys=True)
    os.replace(tmp, ruta)


def http_json(url, cabeceras=None, datos=None, metodo=None, espera=30):
    """Devuelve (codigo, json_o_texto). Nunca lanza por errores HTTP."""
    h = {"User-Agent": UA}
    h.update(cabeceras or {})
    cuerpo = None
    if datos is not None:
        cuerpo = json.dumps(datos).encode("utf-8")
        h.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=cuerpo, headers=h, method=metodo or ("POST" if cuerpo else "GET"))
    try:
        with urllib.request.urlopen(req, timeout=espera) as r:
            raw = r.read().decode("utf-8", "replace")
            codigo = r.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace") if e.fp else ""
        codigo = e.code
    except Exception as e:  # red caída, tiempo agotado…
        return 0, str(e)
    try:
        return codigo, json.loads(raw)
    except Exception:
        return codigo, raw


# Durante una pasada real (ejecutar.py) se reutilizan las lecturas repetidas de GitHub y,
# si se agota el cupo por hora, se deja de preguntar: esos motores se repiten en la pasada siguiente.
CACHE_ACTIVA = False
_CACHE = {}
CUPO_AGOTADO = False


def _es_cupo(c, d):
    texto = json.dumps(d) if isinstance(d, (dict, list)) else str(d)
    return c in (403, 429) and "rate limit" in texto.lower()


def gh(ruta, metodo="GET", datos=None):
    """API de GitHub con GH_TOKEN (solo lectura salvo que el motor diga otra cosa)."""
    global CUPO_AGOTADO
    lectura = (metodo or "GET") == "GET" and datos is None
    if lectura and CACHE_ACTIVA and ruta in _CACHE:
        return _CACHE[ruta]
    if CUPO_AGOTADO:
        return 0, "cupo de GitHub agotado en esta pasada"
    token = env("GH_TOKEN")
    cab = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        cab["Authorization"] = "Bearer " + token
    c, d = http_json("https://api.github.com" + ruta, cab, datos, metodo)
    if _es_cupo(c, d):
        CUPO_AGOTADO = True
        return 0, "cupo de GitHub agotado en esta pasada"
    if lectura and CACHE_ACTIVA and c in (200, 404):
        _CACHE[ruta] = (c, d)
    return c, d


def raw(repo, ruta, rama="main"):
    """Texto de un archivo de un repositorio (o None)."""
    token = env("GH_TOKEN")
    if token:
        # Primero el archivo en crudo (no gasta cupo de la API); si no, por la API
        c, d = http_json(f"https://raw.githubusercontent.com/{repo}/{rama}/{ruta}",
                         {"Authorization": "token " + token})
        if c == 200:
            return d if isinstance(d, str) else json.dumps(d)
        c, d = gh(f"/repos/{repo}/contents/{ruta}?ref={rama}")
        if c == 200 and isinstance(d, dict) and d.get("content"):
            import base64
            return base64.b64decode(d["content"]).decode("utf-8", "replace")
    c, d = http_json(f"https://raw.githubusercontent.com/{repo}/{rama}/{ruta}")
    if c == 200:
        return d if isinstance(d, str) else json.dumps(d)
    return None


def _ya_avisado(texto, horas=24):
    ruta = os.path.join(ESTADO, "_avisos.json")
    reg = leer_json(ruta, {}) or {}
    clave = hashlib.sha1(texto.encode("utf-8")).hexdigest()
    limite = ahora() - _dt.timedelta(hours=48)
    reg = {k: v for k, v in reg.items() if (desde_iso(v) or limite) > limite}
    previo = desde_iso(reg.get(clave, ""))
    if previo and ahora() - previo < _dt.timedelta(hours=horas):
        return True
    reg[clave] = iso()
    guardar_json(ruta, reg)
    return False


def avisar(texto, seco=False):
    """Manda un aviso al dueño por Telegram, una sola vez cada 24 h por texto."""
    texto = (texto or "").strip()
    if not texto:
        return False
    if seco:
        print("[seco] aviso:", texto[:200])
        return False
    if _ya_avisado(texto):
        print("aviso repetido, no se manda:", texto[:80])
        return False
    token, chat = env("TELEGRAM_BOT_TOKEN"), env("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("sin Telegram:", texto[:120])
        return False
    c, _ = http_json(f"https://api.telegram.org/bot{token}/sendMessage",
                     datos={"chat_id": chat, "text": texto[:3800], "disable_web_page_preview": True})
    return c == 200
