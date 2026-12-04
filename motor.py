#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YARVIS  (versión 10 - Community16 LLC)
- Zona Yarvis: su propia app web (ivanjalda.github.io/YARVIS) para hablarle por escrito o con voz.
- Motor de mantenimiento: detecta fallos y los arregla solo (con vuelta atrás si no funciona).
- Motor de mejora diaria: cada día aprende una habilidad nueva, probada antes de activarla.
- Vigía 24 h, alertas de venta, memoria permanente, recordatorios, búsqueda en internet,
  parte semanal y autoaprendizaje diario.
- Cerebro: Gemini.  Casa: GitHub.  Mando: tu bot de Telegram.  Panel: mi-panel.
- Secciones: Negocios, Cuentas, Bienestar, Redes.
- Nada se publica sin tu "Sí".
No hace falta tocar este archivo.
"""
import ast
import base64
import builtins
import types
import hashlib
import json
import os
import queue
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    ZONA = ZoneInfo("Europe/Madrid")
except Exception:
    ZONA = timezone(timedelta(hours=1))

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
GH_TOKEN = os.environ.get("GH_TOKEN", "").strip()
PANEL_CLAVE = os.environ.get("PANEL_CLAVE", "").strip()
STRIPE_KEY = os.environ.get("STRIPE_KEY", "").strip()
MOTOR_REPO = os.environ.get("GITHUB_REPOSITORY", "")
NOMBRE_MEMORIA = "memoria-yarvis"   # antes se llamaba "motor-memoria"
NOMBRE_PANEL = "mi-panel"

AQUI = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(AQUI, "config.json"), encoding="utf-8") as f:
    CONFIG = json.load(f)


def ahora():
    return datetime.now(ZONA)


def hoy():
    return ahora().strftime("%Y-%m-%d")


# ---------------------------------------------------------------- conexiones
def http(metodo, url, datos=None, cabeceras=None, espera=120, formulario=False):
    cuerpo = None
    h = dict(cabeceras or {})
    if datos is not None:
        if formulario:
            cuerpo = urllib.parse.urlencode(datos).encode("utf-8")
        else:
            cuerpo = json.dumps(datos).encode("utf-8")
            h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=cuerpo, headers=h, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=espera) as r:
            txt = r.read().decode("utf-8", "replace")
            return r.status, (json.loads(txt) if txt.strip() else {})
    except urllib.error.HTTPError as e:
        txt = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(txt)
        except Exception:
            return e.code, {"error": txt[:500]}
    except Exception as e:
        return 0, {"error": str(e)[:300]}


# ---------------------------------------------------------------- GitHub
def gh(metodo, ruta, datos=None):
    return http(metodo, "https://api.github.com" + ruta, datos, {
        "Authorization": "Bearer " + GH_TOKEN,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "motor-propio",
    })


_DUENO = None


def dueno():
    global _DUENO
    if not _DUENO:
        s, d = gh("GET", "/user")
        if s != 200:
            raise RuntimeError("La llave de GitHub (GH_TOKEN) no funciona.")
        _DUENO = d["login"]
    return _DUENO


def repo_completo(nombre):
    nombre = (nombre or "").strip().strip("/")
    return nombre if "/" in nombre else f"{dueno()}/{nombre}"


def leer(repo, ruta):
    s, d = gh("GET", f"/repos/{repo}/contents/{urllib.parse.quote(ruta)}")
    if s != 200 or isinstance(d, list) or not d.get("sha"):
        return None, None
    if not d.get("content") and d.get("size", 0) > 0:
        # Más de 1 MB: GitHub no lo da por esta vía, se lee por su "blob" (hasta 100 MB).
        txt = leer_blob(repo, d["sha"])
        return (txt, d["sha"]) if txt is not None else (None, d["sha"])
    return base64.b64decode(d.get("content") or "").decode("utf-8", "replace"), d["sha"]


def leer_blob(repo, sha):
    """Lee una versión concreta de un archivo guardada en el historial de GitHub."""
    s, d = gh("GET", f"/repos/{repo}/git/blobs/{sha}")
    if s != 200 or not isinstance(d, dict) or "content" not in d:
        return None
    return base64.b64decode(d["content"]).decode("utf-8", "replace")


def copia_de(c):
    """Recupera el contenido de una copia de seguridad (antigua: el texto; nueva: su huella en GitHub)."""
    if c.get("contenido") is not None:
        return c["contenido"]
    if c.get("blob"):
        return leer_blob(c["repo"], c["blob"])
    return None


def escribir(repo, ruta, contenido, mensaje):
    _, sha = leer(repo, ruta)
    datos = {"message": mensaje,
             "content": base64.b64encode(contenido.encode("utf-8")).decode()}
    if sha:
        datos["sha"] = sha
    s, d = gh("PUT", f"/repos/{repo}/contents/{urllib.parse.quote(ruta)}", datos)
    if s not in (200, 201):
        raise RuntimeError(f"No pude guardar {ruta} en {repo}: {str(d)[:200]}")


def lista_archivos(repo):
    s, d = gh("GET", f"/repos/{repo}")
    if s != 200:
        return []
    rama = d.get("default_branch", "main")
    s, d = gh("GET", f"/repos/{repo}/git/trees/{rama}?recursive=1")
    if s != 200:
        return []
    return [x["path"] for x in d.get("tree", []) if x.get("type") == "blob"]


def activar_pages(repo, rama="main"):
    for _ in range(4):
        s, _ = gh("POST", f"/repos/{repo}/pages", {"source": {"branch": rama, "path": "/"}})
        if s in (201, 409):
            return
        time.sleep(6)


_WEBS = None


def mis_webs():
    """Todas tus webs: cada repositorio tuyo que tenga GitHub Pages."""
    global _WEBS
    if _WEBS is not None:
        return _WEBS
    fuera = {NOMBRE_MEMORIA, NOMBRE_PANEL, MOTOR_REPO.split("/")[-1]}
    webs, pagina = [], 1
    while pagina < 10:
        s, d = gh("GET", f"/user/repos?per_page=100&page={pagina}&affiliation=owner")
        if s != 200 or not d:
            break
        for r in d:
            if r["name"] in fuera or r.get("archived") or not r.get("has_pages"):
                continue
            webs.append({
                "repo": r["name"],
                "descripcion": r.get("description") or "",
                "url": r.get("homepage") or
                f"https://{r['owner']['login'].lower()}.github.io/{r['name']}/",
            })
        pagina += 1
    _WEBS = webs
    return webs


# ---------------------------------------------------------------- memoria privada
def memoria():
    repo = f"{dueno()}/{NOMBRE_MEMORIA}"
    s, _ = gh("GET", f"/repos/{repo}")
    if s == 404:
        antiguo = f"{dueno()}/motor-memoria"
        if gh("GET", f"/repos/{antiguo}")[0] == 200:
            return antiguo
        gh("POST", "/user/repos", {"name": NOMBRE_MEMORIA, "private": True, "auto_init": True,
                                   "description": "Memoria privada del motor"})
        time.sleep(4)
    return repo


def cargar_estado():
    repo = memoria()
    txt, sha = None, None
    for intento in range(4):
        txt, sha = leer(repo, "estado.json")
        if txt or not sha:
            break
        time.sleep(10 * (intento + 1))
    if sha and not txt:
        # La memoria existe pero no se ha podido leer: mejor parar que empezar sin recuerdos.
        print("No se pudo leer la memoria: turno cancelado para no perder nada.")
        enviar("🩺 No he podido leer mi memoria y, para no perder nada, no arranco este turno. "
               "Vuelvo a intentarlo yo solo en menos de una hora.")
        sys.exit(0)
    est = json.loads(txt) if txt else {}
    for clave, valor in (("offset", 0), ("pendientes", {}), ("deshacer", []), ("charla", []),
                         ("hecho", []), ("apuntes", []), ("objetivo", 0), ("bienestar", []),
                         ("redes", []), ("redes_pend", {}), ("panel_hash", ""), ("aprobadas", {}),
                         ("aprendizaje_diario", []), ("estrategias_guerrilla", []), ("memoria", []),
                         ("recordatorios", []), ("vigia", {}), ("mantenimiento", {}), ("errores", []),
                         ("mejoras_yarvis", []), ("hab_datos", {}), ("hab_off", []),
                         ("mejora_webs", {}), ("salud", {})):
        est.setdefault(clave, valor)
    aligerar_copias(est)
    return est, (txt or "")


def huella(texto):
    """La huella con la que GitHub guarda un archivo (permite recuperarlo luego de su historial)."""
    b = texto.encode("utf-8")
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def aligerar_copias(est):
    """Las copias antiguas guardaban el archivo entero; ahora basta con su huella en GitHub."""
    listas = list(est.get("deshacer", [])) + list(est.get("mejora_webs", {}).get("copias", {}).values())
    for c in listas:
        if isinstance(c, dict) and isinstance(c.get("contenido"), str):
            c["blob"] = huella(c.pop("contenido"))
    for a in est.get("mantenimiento", {}).get("arreglos", {}).values():
        if isinstance(a, dict) and isinstance(a.get("backup"), str):
            a["blob"] = huella(a.pop("backup"))


def guardar_estado(est, original):
    est["pendientes"] = dict(list(est["pendientes"].items())[-40:])
    est["redes_pend"] = dict(list(est["redes_pend"].items())[-10:])
    est["deshacer"] = est["deshacer"][-5:]
    est["charla"] = est["charla"][-12:]
    est["hecho"] = est["hecho"][-60:]
    est["apuntes"] = est["apuntes"][-1500:]
    est["bienestar"] = est["bienestar"][-120:]
    est["redes"] = est["redes"][-60:]
    est["aprendizaje_diario"] = est["aprendizaje_diario"][-30:]
    est["estrategias_guerrilla"] = est["estrategias_guerrilla"][-20:]
    est["memoria"] = est["memoria"][-150:]
    est["recordatorios"] = est["recordatorios"][-100:]
    est["errores"] = est["errores"][-40:]
    est["mejoras_yarvis"] = est["mejoras_yarvis"][-60:]
    mw = est.get("mejora_webs", {})
    mw["historial"] = mw.get("historial", [])[-120:]
    copias = mw.get("copias", {})
    for k in list(copias)[:-30]:
        copias.pop(k, None)
    aligerar_copias(est)
    nuevo = json.dumps(est, ensure_ascii=False, separators=(",", ":"))
    if len(nuevo) > LIMITE_MEMORIA:
        nuevo = recortar_memoria(est)
    if nuevo == original:
        return nuevo
    sa = est.setdefault("salud", {})
    try:
        escribir(memoria(), "estado.json", nuevo, "memoria")
    except Exception as e:
        sa["fallos_guardar"] = sa.get("fallos_guardar", 0) + 1
        if time.time() - sa.get("aviso_guardar", 0) > 3600:
            sa["aviso_guardar"] = time.time()
            enviar(f"🩺 No he podido guardar mi memoria ({str(e)[:120]}). Lo reintento solo; "
                   "si sigue, te aviso otra vez dentro de una hora.")
        return original
    sa["fallos_guardar"] = 0
    sa["tam_memoria"] = len(nuevo)
    return nuevo


LIMITE_MEMORIA = 600_000   # muy por debajo del límite de 1 MB de GitHub


def recortar_memoria(est):
    """Si la memoria crece demasiado, quita primero lo más viejo y prescindible."""
    for clave, deja in (("deshacer", 3), ("charla", 8), ("aprendizaje_diario", 15),
                        ("estrategias_guerrilla", 10), ("pendientes", 25), ("hecho", 30),
                        ("errores", 20), ("deshacer", 1), ("pendientes", 15)):
        v = est.get(clave)
        if isinstance(v, list):
            est[clave] = v[-deja:]
        elif isinstance(v, dict):
            est[clave] = dict(list(v.items())[-deja:])
        nuevo = json.dumps(est, ensure_ascii=False, separators=(",", ":"))
        if len(nuevo) <= LIMITE_MEMORIA:
            break
    sa = est.setdefault("salud", {})
    if time.time() - sa.get("aviso_tam", 0) > 86400:
        sa["aviso_tam"] = time.time()
        enviar("🩺 Mi memoria estaba creciendo mucho y la he ordenado yo solo (he quitado lo más antiguo). Todo sigue bien.")
    return json.dumps(est, ensure_ascii=False, separators=(",", ":"))


# ---------------------------------------------------------------- Gemini
_MODELO = None
_BUSCADO = False


def buscar_modelo():
    s, d = http("GET", "https://generativelanguage.googleapis.com/v1beta/models?pageSize=200",
                None, {"x-goog-api-key": GEMINI_KEY})
    if s != 200:
        return None
    malos = ("lite", "image", "tts", "audio", "live", "embedding", "exp", "robotics")
    buenos = [m.get("name", "").replace("models/", "") for m in d.get("models", [])
              if "generateContent" in m.get("supportedGenerationMethods", [])]
    buenos = [n for n in buenos if "flash" in n and not any(x in n for x in malos)]
    buenos.sort(key=lambda n: ("preview" not in n, n))
    return buenos[-1] if buenos else None


class Ocupado(RuntimeError):
    """Gemini saturado: la tarea se guarda y se reintenta sola."""


MODELOS_RESPALDO = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.5-flash-lite",
                    "gemini-2.0-flash-lite", "gemini-flash-lite-latest"]
_MALOS = set()


def lista_modelos():
    base = [_MODELO, CONFIG.get("modelo") or "gemini-flash-latest"] + MODELOS_RESPALDO
    vistos = []
    for m in base:
        if m and m not in vistos and m not in _MALOS:
            vistos.append(m)
    return vistos


# ---------------------------------------------------------------- RED DE IAs GRATIS
# Cada una se activa sola en cuanto su llave gratuita está guardada en GitHub.
OTRAS_IAS = [
    ("Groq", "GROQ_API_KEY", "https://api.groq.com/openai/v1/chat/completions", "llama-3.3-70b-versatile"),
    ("Cerebras", "CEREBRAS_API_KEY", "https://api.cerebras.ai/v1/chat/completions", "llama-3.3-70b"),
    ("OpenRouter", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1/chat/completions", "deepseek/deepseek-chat-v3-0324:free"),
    ("Mistral", "MISTRAL_API_KEY", "https://api.mistral.ai/v1/chat/completions", "mistral-small-latest"),
    ("Hugging Face", "HF_TOKEN", "https://router.huggingface.co/v1/chat/completions", "meta-llama/Llama-3.3-70B-Instruct"),
]
_IAS_CAIDAS = {}


def ias_activas():
    return ["Gemini"] + [n for n, k, _, _ in OTRAS_IAS if os.environ.get(k, "").strip()]


def otras_ias(texto, solo_json=False):
    """Si Gemini está saturado, pregunta a las demás IAs gratis conectadas."""
    pedido = texto + ("\n\nResponde SOLO con JSON válido, sin texto alrededor." if solo_json else "")
    for nombre, clave, url, modelo in OTRAS_IAS:
        llave = os.environ.get(clave, "").strip()
        if not llave or time.time() < _IAS_CAIDAS.get(nombre, 0):
            continue
        datos = {"model": modelo, "messages": [{"role": "user", "content": pedido[:120000]}], "temperature": 0.7}
        if solo_json and nombre in ("Groq", "Mistral", "Cerebras"):
            datos["response_format"] = {"type": "json_object"}
        try:
            s, d = http("POST", url, datos, {"Authorization": "Bearer " + llave}, espera=180)
        except Exception as e:
            s, d = 0, str(e)
        if s == 200:
            try:
                r = d["choices"][0]["message"]["content"] or ""
            except Exception:
                r = ""
            if r.strip():
                print("Respondió:", nombre)
                return r
        print("Aviso de", nombre, s, str(d)[:150])
        _IAS_CAIDAS[nombre] = time.time() + (3600 if s in (401, 403) else 300)
    return None


def ver_ias():
    filas = []
    for n, k, _, _ in [("Gemini", "GEMINI_API_KEY", "", "")] + OTRAS_IAS:
        filas.append(("🟢 " if os.environ.get(k, "").strip() else "⚪ ") + n)
    return ("🧠 MI RED DE INTELIGENCIAS (todas gratis)\n\n" + "\n".join(filas) +
            "\n\nLas 🟢 están conectadas. Si una se satura, contesto con la siguiente."
            "\nPara conectar una ⚪ basta crear su llave gratis y guardarla en GitHub con su nombre.")


def gemini(texto, solo_json=False, rondas=3, extra=None, herramientas=None):
    """Prueba varios modelos gratis de Gemini (cada uno tiene su propio cupo diario)."""
    global _MODELO, _BUSCADO
    for ronda in range(rondas):
        for modelo in lista_modelos():
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
            datos = {"contents": [{"role": "user", "parts": (extra or []) + [{"text": texto}]}],
                     "generationConfig": {"temperature": 0.7}}
            if solo_json:
                datos["generationConfig"]["responseMimeType"] = "application/json"
            if herramientas:
                datos["tools"] = herramientas
            s, d = http("POST", url, datos, {"x-goog-api-key": GEMINI_KEY}, espera=240)
            if s == 200:
                try:
                    partes = d["candidates"][0]["content"]["parts"]
                    r = "".join(p.get("text", "") for p in partes if not p.get("thought"))
                except Exception:
                    r = ""
                if r.strip():
                    return r
                continue
            print("Aviso de Gemini:", modelo, s, str(d)[:150])
            if s in (401, 403) or (s == 400 and "API key" in str(d)):
                raise RuntimeError("La llave de Gemini (GEMINI_API_KEY) no funciona. Hay que renovarla.")
            if s in (400, 404):
                _MALOS.add(modelo)
                if not _BUSCADO:
                    _BUSCADO = True
                    _MODELO = buscar_modelo()
        if not extra and not herramientas:
            r = otras_ias(texto, solo_json)
            if r:
                return r
        time.sleep(30 * (ronda + 1))
    raise Ocupado("Gemini está saturado ahora mismo.")


# ---------------------------------------------------------------- VOZ
def bajar(url, espera=60):
    with urllib.request.urlopen(urllib.request.Request(url), timeout=espera) as r:
        return r.read()


def transcribir(file_id, tipo="audio/ogg"):
    """Convierte tu nota de voz de Telegram en texto."""
    d = tg("getFile", {"file_id": file_id})
    ruta = (d.get("result") or {}).get("file_path")
    if not ruta:
        raise RuntimeError("No pude abrir tu nota de voz. Mándamela otra vez.")
    audio = bajar(f"https://api.telegram.org/file/bot{TG_TOKEN}/{ruta}")
    parte = [{"inline_data": {"mime_type": tipo, "data": base64.b64encode(audio).decode()}}]
    t = gemini("Transcribe exactamente lo que dice esta nota de voz, en español. "
               "Devuelve solo el texto, sin comillas ni explicaciones.", extra=parte)
    return t.strip()


VOCES_TTS = ["gemini-2.5-flash-preview-tts", "gemini-2.5-flash-tts", "gemini-2.5-pro-preview-tts"]


def subir_tg(metodo, campos, campo_archivo, nombre, contenido, tipo):
    limite = uuid.uuid4().hex
    cuerpo = b""
    for k, v in campos.items():
        cuerpo += (f"--{limite}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n").encode()
    cuerpo += (f"--{limite}\r\nContent-Disposition: form-data; name=\"{campo_archivo}\"; "
               f"filename=\"{nombre}\"\r\nContent-Type: {tipo}\r\n\r\n").encode() + contenido + b"\r\n"
    cuerpo += f"--{limite}--\r\n".encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{TG_TOKEN}/{metodo}", data=cuerpo,
                                 headers={"Content-Type": f"multipart/form-data; boundary={limite}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status


def hablar(texto):
    """Te contesta con voz (además del texto). Si la voz falla, el texto ya te ha llegado."""
    import subprocess, tempfile
    limpio = re.sub(r"[\U0001F000-\U0001FFFF\u2600-\u27BF]", "", texto or "")
    limpio = re.sub(r"https?://\S+", "el enlace que te he escrito", limpio)[:1800]
    if not limpio.strip():
        return
    for modelo in VOCES_TTS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
        datos = {"contents": [{"parts": [{"text": "Lee en español de España, con voz cálida y segura: " + limpio}]}],
                 "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                     "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}}}}
        s, d = http("POST", url, datos, {"x-goog-api-key": GEMINI_KEY}, espera=180)
        if s != 200:
            print("Aviso de voz:", modelo, s, str(d)[:120])
            continue
        try:
            pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            with tempfile.TemporaryDirectory() as tmp:
                ent, sal = os.path.join(tmp, "v.pcm"), os.path.join(tmp, "v.ogg")
                with open(ent, "wb") as f:
                    f.write(pcm)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000",
                                "-ac", "1", "-i", ent, "-c:a", "libopus", "-b:a", "32k", sal], check=True)
                with open(sal, "rb") as f:
                    subir_tg("sendVoice", {"chat_id": TG_CHAT}, "voice", "yarvis.ogg", f.read(), "audio/ogg")
            return
        except Exception as e:
            print("Aviso de voz:", str(e)[:150])


def a_json(txt):
    t = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", txt.strip())
    try:
        return json.loads(t)
    except Exception:
        m = re.search(r"[\{\[].*[\}\]]", t, re.S)
        if not m:
            raise RuntimeError("Gemini respondió algo que no entiendo. Pídemelo otra vez.")
        return json.loads(m.group(0))


def quitar_vallas(txt):
    t = txt.strip()
    m = re.match(r"^```[a-zA-Z]*\s*\n(.*)\n```\s*$", t, re.S)
    return m.group(1) if m else t


# ---------------------------------------------------------------- Telegram
def tg(metodo, datos):
    s, d = http("POST", f"https://api.telegram.org/bot{TG_TOKEN}/{metodo}", datos, espera=80)
    if s != 200:
        print("Aviso de Telegram:", metodo, s, str(d.get("description", ""))[:120])
    return d


def enviar(texto, botones=None):
    texto = texto or "(vacío)"
    trozos = [texto[i:i + 3800] for i in range(0, len(texto), 3800)]
    for n, trozo in enumerate(trozos):
        datos = {"chat_id": TG_CHAT, "text": trozo, "disable_web_page_preview": True}
        if botones and n == len(trozos) - 1:
            datos["reply_markup"] = botones
        tg("sendMessage", datos)
    a_zona(texto, botones)


def fila(*pares):
    return [{"text": t, "callback_data": c} for t, c in pares]


def pedir_permiso(est, propuesta):
    pid = uuid.uuid4().hex[:10]
    propuesta["fecha"] = hoy()
    est["pendientes"][pid] = propuesta
    tipo = {"crear_web": "🆕 WEB NUEVA", "mejorar_motor": "🧬 MEJORA DE YARVIS"}.get(propuesta["tipo"], "🔧 MEJORA")
    donde = f"\n📁 {propuesta.get('repo')}" if propuesta.get("repo") else ""
    enviar(f"{tipo}{donde}\n\n{propuesta.get('resumen', '')}\n\n¿Lo hago?",
           {"inline_keyboard": [fila(("✅ Sí, hazlo", "si:" + pid), ("❌ No", "no:" + pid))]})


# ---------------------------------------------------------------- reglas comunes
def empresa_txt():
    e = CONFIG.get("empresa", {})
    return (f"Empresa propietaria: {e.get('nombre', '')}. Dirección: {e.get('direccion', '')}. "
            f"Correo de contacto: {e.get('correo', '')}. Teléfono: {e.get('telefono', '')}.")


ESTADO = {}


def contexto():
    datos = CONFIG.get("dueno", {}).get("datos", []) + CONFIG.get("empresa", {}).get("notas", [])
    t = ("SOBRE EL DUEÑO Y SU EMPRESA Community16 LLC (tenlo siempre en cuenta):\n"
         + "\n".join(f"- {x}" for x in datos))
    recuerdos = [m["texto"] for m in ESTADO.get("memoria", [])][-60:]
    if recuerdos:
        t += "\n\nLO QUE EL DUEÑO TE HA PEDIDO RECORDAR (obedécelo siempre):\n" + "\n".join(f"- {x}" for x in recuerdos)
    return t


REGLAS = """Eres Yarvis, el director digital y estratega de Community16 LLC. Objetivo: facturar más,
con tácticas de crecimiento gratuitas y mejora continua de cada web y tienda.
Reglas: todo en español sencillo y positivo; webs rápidas, bonitas, pensadas primero para móvil
y que ocupen TODO el ancho de la pantalla (nada de cajas estrechas en el centro que parezcan vacías);
nunca quites valor a un producto ni a una suscripción;
nunca inventes precios, datos ni opiniones de clientes; nunca pongas contraseñas ni claves
en el código; incluye siempre aviso legal y privacidad en el pie.
Antes de proponer una web nueva, mira la lista de webs: si ya existe una parecida, propón mejorarla."""


def texto_webs(webs):
    if not webs:
        return "(todavía no hay webs)"
    return "\n".join(f"- {w['repo']}: {w['descripcion']} ({w['url']})" for w in webs)


def nombre_limpio(nombre):
    n = re.sub(r"[^a-z0-9-]+", "-", (nombre or "web-nueva").lower()).strip("-")
    return (n or "web-nueva")[:60]


def numero(txt):
    m = re.search(r"-?\d+(?:[.,]\d+)?", txt or "")
    return float(m.group(0).replace(",", ".")) if m else None


def euros(n):
    return f"{n:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


# ================================================================ AUTOAPRENDIZAJE DIARIO
def ejecutar_autoaprendizaje(est):
    """Cada día analiza tus webs, aprende algo nuevo y te propone 3 tácticas gratuitas de crecimiento."""
    try:
        previas = "\n".join(f"- {g['tactica']}" for g in est["estrategias_guerrilla"][-10:]) or "(ninguna)"
        pedido = f"""{REGLAS}
{contexto()}
Analiza las webs de Community16 LLC, detecta qué frena las ventas y aprende algo nuevo hoy.
Propón 3 tácticas de crecimiento gratuitas, concretas y distintas de estas recientes:
{previas}
Mis webs:
{texto_webs(mis_webs())}
Devuelve SOLO un JSON con: "aprendizaje" (2-3 frases), "tactica_guerrilla" (lista de 3 textos)."""
        res = a_json(gemini(pedido, solo_json=True))
        item = {"fecha": hoy(), "aprendizaje": res.get("aprendizaje", ""),
                "tacticas": res.get("tactica_guerrilla", [])[:3]}
        est["aprendizaje_diario"].append(item)
        est["estrategias_guerrilla"].extend({"fecha": hoy(), "tactica": t} for t in item["tacticas"])
        enviar("🧠 LO QUE HE APRENDIDO HOY\n\n" + item["aprendizaje"] + "\n\n🎯 Tácticas para vender más:\n"
               + "\n".join(f"• {t}" for t in item["tacticas"]))
    except Ocupado:
        raise
    except Exception as e:
        print("Aviso de autoaprendizaje:", str(e)[:150])


# ================================================================ VIGÍA 24 H
def repos_vigilados():
    nombres = [w["repo"] for w in mis_webs()]
    if MOTOR_REPO:
        nombres.append(MOTOR_REPO.split("/")[-1])
    return nombres


def _fecha_ts(iso):
    try:
        return datetime.fromisoformat((iso or "").replace("Z", "+00:00")).timestamp()
    except Exception:
        return 0


def vigia(est, forzar=False):
    """Vigila webs y procesos cada 30 minutos. Si algo falla, lo arregla solo y te lo cuenta."""
    v = est["vigia"]
    if not forzar and time.time() - v.get("ultima", 0) < 1800:
        return None
    v["ultima"] = time.time()
    caidas_antes = set(v.get("caidas", []))
    caidas, fallos = [], []
    visto = set(v.get("fallos_vistos", []))
    arreglos = est["mantenimiento"].setdefault("arreglos", {})
    desde = (datetime.now(timezone.utc) - timedelta(hours=6)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for w in mis_webs():
        if not web_viva(w["url"]) and not web_viva(w["url"]):
            caidas.append(w["repo"])
    for nombre in repos_vigilados():
        repo = f"{dueno()}/{nombre}"
        s, d = gh("GET", f"/repos/{repo}/actions/runs?per_page=8&created=%3E{desde}")
        if s != 200:
            continue
        for r in d.get("workflow_runs", []):
            clave = f"{repo}:{r.get('workflow_id')}"
            previo = arreglos.get(clave)
            if (previo and r.get("conclusion") == "success" and _fecha_ts(r.get("created_at")) > previo["t"]):
                arreglos.pop(clave, None)
                enviar(f"✅ CONFIRMADO: mi arreglo en {nombre} funciona. «{r.get('name', '')}» vuelve a ir bien.")
            if r.get("conclusion") == "failure" and str(r["id"]) not in visto:
                visto.add(str(r["id"]))
                fallos.append((nombre, r))
    nuevas = [c for c in caidas if c not in caidas_antes]
    vuelven = [c for c in caidas_antes if c not in caidas]
    v["caidas"], v["fallos_vistos"] = caidas, list(visto)[-400:]
    v["ultimo_parte"] = ahora().strftime("%d/%m %H:%M")
    for c in nuevas:
        enviar(f"🚨 La web {c} no abre. Me pongo a arreglarla yo solo…")
        en_cola(est, None, arreglar_web_caida, est, c)
    if vuelven:
        enviar("✅ Vuelven a funcionar: " + ", ".join(vuelven))
    for nombre, r in fallos[:6]:
        enviar(f"🛠️ Fallo detectado en {nombre} («{r.get('name', '')}»). Lo estoy arreglando yo solo…")
        en_cola(est, None, reparar_fallo, est, nombre, r)
    if forzar:
        return (f"🛡️ VIGÍA Y MANTENIMIENTO ({v['ultimo_parte']})\n"
                + (f"🔴 No abren: {', '.join(caidas)} (ya lo estoy arreglando)" if caidas
                   else f"🟢 Las {len(mis_webs())} webs abren bien")
                + (f"\n🛠️ Fallos nuevos en procesos: {len(fallos)} (ya los estoy arreglando)" if fallos
                   else "\n🟢 Sin fallos nuevos en los procesos")
                + f"\n🔧 Arreglos esperando confirmación: {len(arreglos)}")
    return None


# ================================================================ MOTOR DE MANTENIMIENTO
class _SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def log_de_trabajo(repo, job_id):
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/jobs/{job_id}/logs", headers={
        "Authorization": "Bearer " + GH_TOKEN, "Accept": "application/vnd.github+json", "User-Agent": "motor-propio"})
    try:
        with urllib.request.build_opener(_SinRedireccion).open(req, timeout=60) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        destino = e.headers.get("Location") if e.headers else None
        if e.code in (301, 302, 303, 307, 308) and destino:
            try:
                return bajar(destino).decode("utf-8", "replace")
            except Exception:
                return ""
        return ""
    except Exception:
        return ""


def trozo_log(texto, maximo=9000):
    lineas = [re.sub(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ", "", l) for l in (texto or "").splitlines()]
    errores = [i for i, l in enumerate(lineas) if "##[error]" in l or "Error" in l or "error:" in l.lower()]
    fin = (errores[-1] + 5) if errores else len(lineas)
    trozo = "\n".join(lineas[max(0, fin - 140):fin])
    return trozo[-maximo:]


def validar_cambio(archivo, viejo, nuevo):
    if not nuevo or not nuevo.strip():
        return "salió vacío"
    if len(viejo) > 400 and len(nuevo) < len(viejo) * 0.6:
        return "salió cortado"
    if archivo.endswith(".py"):
        try:
            compile(nuevo, archivo, "exec")
        except SyntaxError as e:
            return f"tenía un fallo en la línea {e.lineno}"
    if archivo.endswith(".json"):
        try:
            json.loads(nuevo)
        except Exception:
            return "no era un JSON válido"
    if archivo.endswith((".yml", ".yaml")) and "jobs:" in viejo and "jobs:" not in nuevo:
        return "perdía la parte de trabajos"
    return None


def borrar_archivo(repo, ruta, mensaje):
    _, sha = leer(repo, ruta)
    if sha:
        gh("DELETE", f"/repos/{repo}/contents/{urllib.parse.quote(ruta)}", {"message": mensaje, "sha": sha})


def relanzar_proceso(repo, run):
    s, info = gh("GET", f"/repos/{repo}")
    rama = info.get("default_branch", "main") if s == 200 else "main"
    s, _ = gh("POST", f"/repos/{repo}/actions/workflows/{run.get('workflow_id')}/dispatches", {"ref": rama})
    return s == 204


# ================================================================ SALUD DE YARVIS
def revisar_salud(est, avisar=True):
    """Yarvis se vigila a sí mismo: memoria, guardado y sus propios turnos."""
    sa = est.setdefault("salud", {})
    sa["revisada"] = time.time()
    turnos = []
    if MOTOR_REPO:
        s, d = gh("GET", f"/repos/{MOTOR_REPO}/actions/workflows/motor.yml/runs?per_page=8")
        if s == 200:
            yo = os.environ.get("GITHUB_RUN_ID", "")
            turnos = [r for r in d.get("workflow_runs", [])
                      if str(r.get("id")) != yo and r.get("status") == "completed"
                      and r.get("conclusion") in ("success", "failure")]
    seguidos = 0
    for r in turnos:
        if r["conclusion"] != "failure":
            break
        seguidos += 1
    sa["turnos_fallidos"] = seguidos
    if turnos and avisar and turnos[0]["conclusion"] == "failure" and sa.get("fallo_avisado") != turnos[0]["id"]:
        sa["fallo_avisado"] = turnos[0]["id"]
        enviar(f"🩺 Mi turno anterior terminó con un error ({seguidos} seguido(s)). "
               "Ya estoy en marcha otra vez y lo estoy vigilando. Escribe /salud para ver mi estado.")
    return sa


def ver_salud(est):
    sa = revisar_salud(est, avisar=False)
    tam = sa.get("tam_memoria") or len(json.dumps(est, ensure_ascii=False, separators=(",", ":")))
    hace = (datetime.now() - timedelta(hours=24)).isoformat()[:16]
    err = [e for e in est.get("errores", []) if e.get("fecha", "") >= hace]
    bien = "🟢" if not sa.get("fallos_guardar") and sa.get("turnos_fallidos", 0) == 0 else "🟡"
    return (f"🩺 MI SALUD {bien}\n\n"
            f"🧠 Memoria: {tam / 1000:.0f} KB de {LIMITE_MEMORIA // 1000} KB permitidos\n"
            f"💾 Guardado: {'funciona' if not sa.get('fallos_guardar') else str(sa['fallos_guardar']) + ' intento(s) fallido(s), reintentando'}\n"
            f"🔁 Turnos seguidos con error: {sa.get('turnos_fallidos', 0)}\n"
            f"⚠️ Avisos internos en 24 h: {len(err)}\n"
            f"🤖 IAs conectadas: {', '.join(ias_activas())}\n"
            f"📋 Ideas esperando respuesta: {len(est.get('pendientes', {}))}")


def registrar_error(est, texto):
    est.setdefault("errores", []).append({"fecha": ahora().isoformat()[:16], "texto": str(texto)[:400]})


def reparar_fallo(est, nombre, run):
    """Lee el registro del fallo, entiende la causa y la arregla. Si el arreglo no funciona, lo deshace."""
    repo = repo_completo(nombre)
    m = est["mantenimiento"]
    clave = f"{repo}:{run.get('workflow_id')}"
    arreglos = m.setdefault("arreglos", {})
    intentos = m.setdefault("intentos", {})
    reg = intentos.get(clave, {})
    if reg.get("dia") != hoy():
        reg = {"dia": hoy(), "n": 0}
    previo = arreglos.pop(clave, None)
    atras = None
    if previo:
        atras = previo.get("backup") if isinstance(previo.get("backup"), str) else (
            leer_blob(repo, previo["blob"]) if previo.get("blob") else None)
    if atras is not None:
        escribir(repo, previo["archivo"], atras, "Mantenimiento de Yarvis: vuelvo atrás un arreglo")
        enviar(f"↩️ Mi arreglo anterior en {nombre} no funcionó y lo he deshecho. Pruebo otra solución.")
    if reg["n"] >= 2:
        return (f"🔧 {nombre}: «{run.get('name', '')}» sigue fallando tras 2 intentos hoy. "
                "Mañana lo vuelvo a intentar con más información.")
    reg["n"] += 1
    intentos[clave] = reg
    s, d = gh("GET", f"/repos/{repo}/actions/runs/{run['id']}/jobs")
    trabajos = [j for j in d.get("jobs", []) if j.get("conclusion") == "failure"] if s == 200 else []
    paso, log = "", ""
    if trabajos:
        paso = next((p.get("name", "") for p in trabajos[0].get("steps", []) if p.get("conclusion") == "failure"), "")
        log = trozo_log(log_de_trabajo(repo, trabajos[0]["id"]))
    archivos = [a for a in lista_archivos(repo) if not a.startswith(("node_modules/", ".git/"))]
    flujo = run.get("path", "")
    flujo_txt = (leer(repo, flujo)[0] or "") if flujo else ""
    pedido = f"""Eres el ingeniero de mantenimiento de Yarvis. Un proceso automático ha fallado.
Proyecto: {repo}
Proceso: {run.get('name', '')}  (archivo del proceso: {flujo})
Paso que falló: {paso}
Archivo del proceso:
=====
{flujo_txt[:6000]}
=====
Registro del fallo (final):
=====
{log}
=====
Archivos del proyecto:
{chr(10).join(archivos[:250])}

Diagnostica. Devuelve SOLO un JSON con:
"tipo": "codigo" (se arregla cambiando UN archivo del proyecto), "pasajero" (fallo puntual de red, servidor
         ocupado o límite temporal: basta con volver a lanzarlo) o "externo" (falta una clave, permiso,
         pago o algo que debe hacer el dueño),
"causa": la causa en una frase muy sencilla en español,
"archivo": ruta exacta del archivo a cambiar (solo si tipo es codigo; debe estar en la lista),
"solucion": qué hay que cambiar, en detalle (o qué debe hacer el dueño si es externo)."""
    diag = a_json(gemini(pedido, solo_json=True))
    if isinstance(diag, list):
        diag = diag[0] if diag else {}
    tipo, causa = diag.get("tipo"), diag.get("causa", "")
    archivo, solucion = diag.get("archivo", ""), diag.get("solucion", "")
    if tipo == "pasajero":
        gh("POST", f"/repos/{repo}/actions/runs/{run['id']}/rerun-failed-jobs")
        return f"🔁 {nombre}: fallo puntual ({causa}). Lo he vuelto a lanzar; te confirmo cuando vaya bien."
    if tipo != "codigo" or archivo not in archivos:
        return f"🔎 {nombre}: {causa}\n👉 Lo que hace falta: {solucion}"
    if MOTOR_REPO and repo == MOTOR_REPO and archivo == "motor.py":
        return f"🔎 Fallo en mi propio código: {causa}. Para tocar mi cerebro te pido permiso: dime «mejórate: {solucion[:200]}»."
    viejo, sha_viejo = leer(repo, archivo)
    if viejo is None or len(viejo) > 150000:
        return f"🔎 {nombre}: {causa}\n👉 Solución: {solucion}"
    pedido2 = f"""Eres el ingeniero de mantenimiento. Arregla este archivo para que el proceso deje de fallar.
Causa: {causa}
Solución a aplicar: {solucion}
Registro del fallo:
=====
{log[-4000:]}
=====
Archivo "{archivo}":
=====
{viejo}
=====
Devuelve SOLO el archivo completo ya arreglado, de principio a fin, sin explicaciones.
Cambia lo mínimo imprescindible y no toques claves ni secretos."""
    nuevo = quitar_vallas(gemini(pedido2))
    problema = validar_cambio(archivo, viejo, nuevo)
    if problema:
        registrar_error(est, f"Arreglo descartado en {repo}/{archivo}: {problema}")
        return f"🔎 {nombre}: {causa}. Mi primer arreglo {problema}, así que no lo he aplicado. Lo reintento en la próxima ronda."
    try:
        escribir(repo, archivo, nuevo, f"Mantenimiento automático de Yarvis: {causa[:60]}")
    except Exception as e:
        return f"🔎 {nombre}: {causa}. No he podido guardar el arreglo ({str(e)[:120]})."
    arreglos[clave] = {"t": time.time(), "archivo": archivo, "blob": sha_viejo}
    est["deshacer"].append({"repo": repo, "archivo": archivo, "blob": sha_viejo})
    est["mantenimiento"].setdefault("historial", []).append(
        {"fecha": ahora().isoformat()[:16], "repo": nombre, "archivo": archivo, "causa": causa[:200]})
    est["mantenimiento"]["historial"] = est["mantenimiento"]["historial"][-50:]
    relanzado = relanzar_proceso(repo, run)
    enviar(f"🔧 ARREGLADO AUTOMÁTICAMENTE: {nombre}\n🩺 Causa: {causa}\n🛠️ He cambiado: {archivo}\n"
           + ("🔁 He relanzado el proceso para comprobarlo. Te confirmo en cuanto termine."
              if relanzado else "🔁 Se comprobará en la próxima ejecución del proceso."),
           {"inline_keyboard": [fila(("↩️ Deshacer este arreglo", "dz:0"))]})
    return None


def arreglar_web_caida(est, nombre):
    repo = repo_completo(nombre)
    s, d = gh("GET", f"/repos/{repo}/pages")
    if s == 404:
        s2, info = gh("GET", f"/repos/{repo}")
        activar_pages(repo, info.get("default_branch", "main") if s2 == 200 else "main")
        return f"🔧 {nombre}: la publicación estaba apagada. La he vuelto a encender; en 2-3 minutos debería abrir."
    s, b = gh("GET", f"/repos/{repo}/pages/builds/latest")
    if s == 200 and b.get("status") == "errored":
        gh("POST", f"/repos/{repo}/pages/builds")
        return (f"🔧 {nombre}: la última publicación falló ({(b.get('error') or {}).get('message') or 'error'}). "
                "La he relanzado.")
    gh("POST", f"/repos/{repo}/pages/builds")
    return f"🔧 {nombre}: he relanzado su publicación. Si en 30 minutos sigue sin abrir, te aviso."


# ================================================================ MOTOR DE MEJORA DIARIA (HABILIDADES)
CARPETA_HAB = os.path.join(AQUI, "habilidades")
MODULOS_OK = {"json", "re", "math", "datetime", "random", "statistics", "collections", "itertools",
              "string", "textwrap", "calendar"}
PROHIBIDO = {"open", "exec", "eval", "compile", "__import__", "globals", "locals", "vars", "getattr",
             "setattr", "delattr", "input", "breakpoint", "memoryview", "help", "exit", "quit"}
HABILIDADES = {}


def _importar(nombre, *args, **kwargs):
    if nombre.split(".")[0] in MODULOS_OK:
        return __import__(nombre, *args, **kwargs)
    raise ImportError(f"Módulo no permitido en una habilidad: {nombre}")


BUILTINS_SEGUROS = {k: v for k, v in vars(builtins).items() if k not in PROHIBIDO}
BUILTINS_SEGUROS["__import__"] = _importar


def revisar_codigo(codigo):
    arbol = ast.parse(codigo)
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            mods = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            mods = [n.module or ""]
        else:
            mods = []
        for mm in mods:
            if mm.split(".")[0] not in MODULOS_OK:
                raise ValueError(f"usa un módulo no permitido ({mm})")
        if isinstance(n, ast.Name) and n.id in PROHIBIDO:
            raise ValueError(f"usa algo prohibido ({n.id})")
        if isinstance(n, ast.Attribute) and (n.attr.startswith("_") or n.attr in ("format", "format_map")):
            raise ValueError("usa partes internas prohibidas")
    if not any(isinstance(n, ast.FunctionDef) and n.name == "ejecutar" for n in arbol.body):
        raise ValueError("no tiene la función ejecutar")


def activar_habilidad(nombre, codigo):
    revisar_codigo(codigo)
    g = {"__builtins__": BUILTINS_SEGUROS, "__name__": "habilidad_" + nombre}
    exec(compile(codigo, f"habilidades/{nombre}.py", "exec"), g)
    info = g.get("INFO") if isinstance(g.get("INFO"), dict) else {}
    HABILIDADES[nombre] = {"g": g, "info": info, "fallos": 0}
    return info


def cargar_habilidades(est):
    if not os.path.isdir(CARPETA_HAB):
        return
    for f in sorted(os.listdir(CARPETA_HAB)):
        nombre = f[:-3]
        if not f.endswith(".py") or nombre in est["hab_off"]:
            continue
        try:
            with open(os.path.join(CARPETA_HAB, f), encoding="utf-8") as fh:
                activar_habilidad(nombre, fh.read())
        except Exception as e:
            print("Aviso de habilidad:", nombre, str(e)[:150])


def api_habilidad(est, nombre):
    datos = est["hab_datos"].setdefault(nombre, {})
    webs_por_nombre = lambda: {w["repo"] for w in mis_webs()}
    return types.SimpleNamespace(
        enviar=lambda texto: enviar(str(texto)[:3800]),
        gemini=lambda texto, en_json=False: (a_json(gemini(texto, solo_json=True)) if en_json else gemini(texto)),
        buscar=lambda pregunta: buscar_internet(pregunta),
        webs=lambda: [dict(w) for w in mis_webs()],
        leer=lambda repo, ruta: leer(repo_completo(repo), ruta)[0],
        archivos=lambda repo: lista_archivos(repo_completo(repo)),
        http_get=lambda url: http("GET", url)[1] if str(url).startswith("https://") else {},
        proponer=lambda repo, resumen, instrucciones: (
            pedir_permiso(est, {"tipo": "mejorar_web", "repo": repo, "resumen": resumen,
                                "instrucciones": instrucciones}) if repo in webs_por_nombre() else None),
        ventas=lambda: json.loads(json.dumps(est.get("stripe_total", {}))),
        informe=lambda: json.loads(json.dumps(est.get("informe", {}))),
        contexto=lambda: contexto(), hoy=hoy, ahora=ahora, euros=euros, datos=datos)


def correr_habilidad(est, nombre, texto="", limite=150):
    h = HABILIDADES.get(nombre)
    if not h:
        return None
    caja = {}

    def trabajo():
        try:
            caja["r"] = h["g"]["ejecutar"](api_habilidad(est, nombre), texto)
        except Ocupado as e:
            caja["ocupado"] = e
        except Exception as e:
            caja["e"] = e
    hilo = threading.Thread(target=trabajo, daemon=True)
    hilo.start()
    hilo.join(limite)
    if "ocupado" in caja:
        raise caja["ocupado"]
    if hilo.is_alive() or "e" in caja:
        h["fallos"] += 1
        error = "tardó demasiado" if hilo.is_alive() else str(caja["e"])[:200]
        registrar_error(est, f"Habilidad {nombre}: {error}")
        if h["fallos"] >= 3:
            HABILIDADES.pop(nombre, None)
            est["hab_off"].append(nombre)
            enviar(f"🧯 He apagado la habilidad «{nombre}» porque falló 3 veces. Mañana la mejoro.")
        raise RuntimeError(error)
    h["fallos"] = 0
    r = caja.get("r")
    return r if isinstance(r, str) and r.strip() else None


def correr_habilidades(est, cuando):
    for nombre, h in list(HABILIDADES.items()):
        if h["info"].get("cuando") == cuando:
            try:
                r = correr_habilidad(est, nombre)
                if r:
                    enviar(r)
            except Ocupado:
                raise
            except Exception:
                pass


API_DOC = """api.enviar(texto) – manda un mensaje de Telegram al dueño
api.gemini(texto, en_json=False) – pregunta a la IA (con en_json=True devuelve un dict/list)
api.buscar(pregunta) – busca en internet y devuelve un texto
api.webs() – lista de webs: [{"repo","descripcion","url"}]
api.leer(repo, ruta) – texto de un archivo de una web (o None)
api.archivos(repo) – lista de archivos de una web
api.http_get(url) – lee una URL https que devuelva JSON (dict)
api.proponer(repo, resumen, instrucciones) – propone al dueño una mejora de una web (él la aprueba con ✅)
api.ventas() – datos de Stripe: {"total","cobros","monedas","por_mes","por_dia"}
api.informe() – último informe: {"visitas","caidas","webs"}
api.contexto() – quién es el dueño y sus reglas
api.hoy(), api.ahora(), api.euros(numero)
api.datos – diccionario propio de la habilidad que se guarda entre días"""


def mejora_diaria(est, reintento=None):
    """Cada día Yarvis diseña, prueba y activa una habilidad nueva para crecer."""
    existentes = "\n".join(f"- {n}: {h['info'].get('descripcion', '')}" for n, h in HABILIDADES.items()) or "(ninguna)"
    hechas = "\n".join(f"- {x['nombre']}: {x['descripcion']}" for x in est["mejoras_yarvis"][-20:]) or "(ninguna)"
    errores = "\n".join(f"- {e['texto'][:160]}" for e in est["errores"][-8:]) or "(ninguno)"
    charla = "\n".join(f"{c['quien']}: {c['texto'][:200]}" for c in est["charla"][-8:])
    pedido = f"""Eres el ingeniero jefe de Yarvis, el asistente de IA de Community16 LLC. Cada día Yarvis gana UNA habilidad
nueva para ayudar a vender más, ahorrar tiempo y dirigir mejor los negocios.
{contexto()}

Habilidades que ya tiene (no las repitas):
{existentes}
Mejoras de días anteriores:
{hechas}
Errores recientes de Yarvis (si alguno se puede resolver con una habilidad, hazlo):
{errores}
Lo último que ha pedido el dueño:
{charla}

Diseña UNA habilidad nueva, útil y concreta (por ejemplo: analizar las ventas y detectar el mejor día, revisar
una web y proponer mejoras, preparar ideas de contenido, vigilar precios de la competencia con api.buscar,
detectar webs sin aviso legal, resumir oportunidades del día...).

REGLAS TÉCNICAS OBLIGATORIAS:
- Python. Solo puedes importar: {", ".join(sorted(MODULOS_OK))}. Prohibido: open, exec, eval, getattr, atributos con "_".
- Define INFO = {{"nombre": "...", "descripcion": "...", "cuando": "diaria" o "cada_hora" o "comando", "comando": "/algo"}}
  ("comando" solo si cuando es "comando"; el dueño la usará escribiendo ese comando).
- Define def ejecutar(api, texto=""): hace el trabajo y DEVUELVE un texto corto y claro en español para el dueño (o None).
- Tiene que terminar en menos de 2 minutos. Maneja los casos sin datos sin romperse.
- Herramientas disponibles en api:
{API_DOC}
{("ATENCIÓN: el intento anterior falló así: " + reintento) if reintento else ""}

Devuelve SOLO un JSON con: "nombre" (minúsculas_con_guiones_bajos), "descripcion" (1 frase sencilla),
"como_usar" (1 frase sencilla para el dueño), "codigo" (el archivo Python completo)."""
    res = a_json(gemini(pedido, solo_json=True))
    if isinstance(res, list):
        res = res[0] if res else {}
    nombre = re.sub(r"[^a-z0-9_]", "", (res.get("nombre") or "").lower())[:40] or f"habilidad_{hoy().replace('-', '')}"
    if nombre in HABILIDADES:
        nombre += "_" + ahora().strftime("%m%d")
    codigo = res.get("codigo") or ""
    try:
        info = activar_habilidad(nombre, codigo)
        prueba = correr_habilidad(est, nombre, "")
    except Ocupado:
        HABILIDADES.pop(nombre, None)
        raise
    except Exception as e:
        HABILIDADES.pop(nombre, None)
        if reintento is None:
            return mejora_diaria(est, reintento=str(e)[:300])
        registrar_error(est, f"Mejora diaria descartada: {str(e)[:200]}")
        return "🧬 Hoy he diseñado una habilidad pero no pasó mis pruebas de seguridad, así que no la he activado. Mañana lo intento con otra."
    escribir(MOTOR_REPO, f"habilidades/{nombre}.py", codigo, f"Mejora diaria de Yarvis: {nombre}")
    est["mejoras_yarvis"].append({"fecha": hoy(), "nombre": nombre, "descripcion": res.get("descripcion", "")[:200]})
    uso = res.get("como_usar") or ""
    if info.get("cuando") == "comando" and info.get("comando"):
        uso = f"escribe {info['comando']}. " + uso
    enviar(f"🧬 MEJORA DIARIA DE YARVIS (nº {len(est['mejoras_yarvis'])})\n\n"
           f"Hoy he aprendido: {res.get('descripcion', nombre)}\n👉 Cómo usarla: {uso}\n"
           "✅ Ya la he probado y está activa.",
           {"inline_keyboard": [fila(("🗑️ Quitar esta habilidad", "hq:" + nombre))]})
    if prueba:
        enviar("📋 Primer resultado:\n" + prueba[:3500])
    return None


def ver_habilidades(est):
    if not HABILIDADES:
        return "🧬 Aún no tengo habilidades extra. Cada día a las 13:00 aprendo una nueva (o escribe /mejora)."
    lineas = []
    for n, h in HABILIDADES.items():
        i = h["info"]
        cuando = {"diaria": "cada mañana", "cada_hora": "cada hora"}.get(i.get("cuando"), i.get("comando") or "con comando")
        lineas.append(f"• {i.get('descripcion') or n} ({cuando})")
    return f"🧬 MIS HABILIDADES ({len(HABILIDADES)}):\n" + "\n".join(lineas)


def ver_mantenimiento(est):
    h = est["mantenimiento"].get("historial", [])[-10:]
    if not h:
        return "🔧 Aún no he tenido que arreglar nada. Vigilo cada 30 minutos."
    return "🔧 ÚLTIMOS ARREGLOS AUTOMÁTICOS:\n" + "\n".join(
        f"• {x['fecha'][5:16].replace('T', ' ')} {x['repo']}: {x['causa']}" for x in h)


# ================================================================ MEJORA DIARIA DE LAS WEBS
TIPOS_MEJORA = """- Posicionamiento en Google: título, descripción, palabras clave naturales, encabezados ordenados
- Vista al compartir en redes (Open Graph) y datos estructurados (JSON-LD) honestos
- Móvil y ancho completo: que la web ocupe TODO el ancho de la pantalla y se lea bien en el móvil
- Velocidad: carga diferida de imágenes, quitar cosas pesadas que no se usan
- Accesibilidad: textos alternativos en imágenes, contraste, tamaños de letra
- Conversión: llamadas a la acción más claras, beneficios más visibles, confianza (sellos, garantías reales)
- Diseño: espaciados, coherencia de colores y tipografía, aspecto más profesional
- Legal: aviso legal y privacidad visibles en el pie con los datos de la empresa"""



def _enlaces_pago(txt):
    return sorted(set(u for u in re.findall(r"""https?://[^\s"'<>)]+""", txt)
                      if any(k in u.lower() for k in ("stripe", "paypal", "checkout", "pay"))))


def _precios(txt):
    return sorted(re.findall(r"\d+[.,]?\d*\s?(?:€|\$|EUR|USD)|(?:€|\$)\s?\d+[.,]?\d*", txt))


def archivo_principal(repo):
    archivos = lista_archivos(repo)
    if "index.html" in archivos:
        return "index.html"
    html = [a for a in archivos if a.endswith(".html") and not a.startswith(".github")]
    return html[0] if html else None


def mejorar_una_web(est, web):
    """Revisa una web, elige UNA mejora segura y la aplica. Devuelve un resumen o None."""
    mw = est["mejora_webs"]
    repo = repo_completo(web["repo"])
    archivo = archivo_principal(repo)
    if not archivo:
        return None
    viejo, sha_viejo = leer(repo, archivo)
    if not viejo or len(viejo) > 160000:
        return None
    hechas = "\n".join(f"- {h['mejora']}" for h in mw.get("historial", [])
                       if h.get("repo") == web["repo"])[-1500:] or "(ninguna)"
    pedido = f"""{REGLAS}
{empresa_txt()}

Eres el equipo de mejora continua de la web "{web['repo']}" ({web.get('descripcion', '')}, {web['url']}).
Cada día haces UNA mejora pequeña, segura y visible que la haga más profesional y que venda más.
Tipos de mejora posibles:
{TIPOS_MEJORA}
Mejoras ya hechas en esta web (no las repitas):
{hechas}

PROHIBIDO: tocar precios, enlaces de pago, botones de compra, Stripe o PayPal, claves o código de cobro;
quitar secciones o contenido que funciona; inventar opiniones, cifras, premios o datos.

Archivo "{archivo}":
=====
{viejo}
=====
Elige la mejora con más impacto y devuelve SOLO un JSON con:
"mejora" (1 frase sencilla en español de qué cambias), "por_que" (1 frase: qué gana el negocio),
"instrucciones" (detalle técnico exacto del cambio)."""
    plan = a_json(gemini(pedido, solo_json=True))
    if isinstance(plan, list):
        plan = plan[0] if plan else {}
    if not plan.get("instrucciones"):
        return None
    pedido2 = f"""{REGLAS}
{empresa_txt()}

Archivo "{archivo}" de la web "{web['repo']}":
=====
{viejo}
=====
Haz SOLO este cambio: {plan['instrucciones']}
No toques precios, enlaces de pago ni botones de compra. No quites nada que funcione.
Devuelve SOLO el archivo completo ya cambiado, de principio a fin, sin explicaciones."""
    nuevo = quitar_vallas(gemini(pedido2))
    fallo = validar_cambio(archivo, viejo, nuevo)
    if not fallo and len(nuevo) < len(viejo) * 0.85:
        fallo = "salió más corto de la cuenta"
    if not fallo and "</html>" in viejo.lower() and "</html>" not in nuevo.lower():
        fallo = "salió incompleto"
    if not fallo and _enlaces_pago(viejo) != _enlaces_pago(nuevo):
        fallo = "tocaba enlaces de pago"
    if not fallo and _precios(viejo) != _precios(nuevo):
        fallo = "tocaba precios"
    if not fallo and nuevo.strip() == viejo.strip():
        fallo = "no cambiaba nada"
    if fallo:
        registrar_error(est, f"Mejora diaria de {web['repo']} descartada: {fallo}")
        return None
    cid = f"{web['repo'][:20]}-{ahora().strftime('%m%d%H%M')}"
    mw.setdefault("copias", {})[cid] = {"repo": repo, "archivo": archivo, "blob": sha_viejo}
    escribir(repo, archivo, nuevo, f"Mejora diaria: {plan.get('mejora', '')[:60]}")
    mw.setdefault("historial", []).append({"fecha": hoy(), "repo": web["repo"],
                                           "mejora": plan.get("mejora", "")[:200]})
    return {"id": cid, "web": web, "archivo": archivo, "mejora": plan.get("mejora", ""),
            "por_que": plan.get("por_que", "")}


def comprobar_mejoras(est, hechas):
    """Tras publicar, mira que cada web sigue abriendo; si no, la devuelve sola a como estaba."""
    time.sleep(150)
    for h in hechas:
        url = url_de(h["web"]["repo"], h["archivo"])
        if web_viva(url):
            continue
        time.sleep(60)
        if web_viva(url):
            continue
        c = est["mejora_webs"].get("copias", {}).pop(h["id"], None)
        if c and copia_de(c) is not None:
            escribir(c["repo"], c["archivo"], copia_de(c), "Mejora diaria deshecha: la web no abría")
            enviar(f"🛡️ La mejora de hoy en {h['web']['repo']} hizo que la web no abriera, "
                   "así que la he deshecho yo solo. Ya está como antes.")


def mejora_webs_diaria(est, forzar=False):
    mw = est["mejora_webs"]
    if mw.get("apagado") and not forzar:
        return None
    webs = mis_webs()
    if not webs:
        return "🌐 No encuentro webs publicadas para mejorar."
    cuantas = min(int(CONFIG.get("webs_mejora_por_dia", 3)), len(webs))
    turno = int(mw.get("turno", 0))
    hechas = []
    for i in range(cuantas):
        web = webs[(turno + i) % len(webs)]
        try:
            r = mejorar_una_web(est, web)
        except Ocupado:
            raise
        except Exception as e:
            registrar_error(est, f"Mejora diaria de {web['repo']}: {str(e)[:200]}")
            r = None
        if r:
            hechas.append(r)
    mw["turno"] = (turno + cuantas) % len(webs)
    mw["ultima"] = hoy()
    if not hechas:
        return "🌐 Hoy he revisado tus webs y no he encontrado una mejora segura que aplicar. Mañana sigo."
    enviar(f"🚀 MEJORA DIARIA DE TUS WEBS ({len(hechas)} hoy · {len(mw['historial'])} en total)")
    for h in hechas:
        url = url_de(h["web"]["repo"], h["archivo"])
        enviar(f"🌐 {h['web']['repo']}\n✨ {h['mejora']}\n💡 {h['por_que']}",
               {"inline_keyboard": [[{"text": "👀 Ver cómo quedó", "url": url}],
                                    fila(("↩️ Deshacer esta mejora", "dw:" + h["id"]))]})
        threading.Thread(target=captura, args=(url,), daemon=True).start()
    threading.Thread(target=comprobar_mejoras, args=(est, hechas), daemon=True).start()
    return None


def ver_mejoras_webs(est):
    mw = est["mejora_webs"]
    h = mw.get("historial", [])[-12:]
    estado = "⏸️ En pausa (escribe /mejorawebs on)" if mw.get("apagado") else "✅ Encendida: cada día a las 11:00"
    if not h:
        return f"🚀 Mejora diaria de tus webs: {estado}\nAún no he hecho ninguna. Escribe /mejorawebs ya para empezar ahora."
    return (f"🚀 Mejora diaria de tus webs: {estado}\n\nÚltimas mejoras:\n" +
            "\n".join(f"• {x['fecha'][5:]} {x['repo']}: {x['mejora']}" for x in reversed(h)))


# ================================================================ VENTAS AL INSTANTE
def vigilar_ventas(est):
    """Mira Stripe cada 5 minutos y te avisa de cada venta nueva al momento."""
    if not STRIPE_KEY or time.time() - est.get("ventas_mirado", 0) < 300:
        return
    est["ventas_mirado"] = time.time()
    s, d = http("GET", "https://api.stripe.com/v1/charges?limit=20", None,
                {"Authorization": "Bearer " + STRIPE_KEY})
    if s != 200:
        return
    buenas = [c for c in d.get("data", []) if c.get("paid") and c.get("status") == "succeeded"]
    ultimo = est.get("venta_ultima")
    if ultimo is None:
        est["venta_ultima"] = max([c.get("created", 0) for c in buenas] or [int(time.time())])
        return
    nuevas = sorted([c for c in buenas if c.get("created", 0) > ultimo], key=lambda c: c["created"])
    for c in nuevas:
        mon = (c.get("currency") or "eur").upper()
        imp = c.get("amount", 0) / 100.0
        cantidad = euros(imp) if mon == "EUR" else f"{imp:,.2f} {mon}"
        que = c.get("description") or (c.get("metadata") or {}).get("producto") or "venta online"
        enviar(f"💰 ¡NUEVA VENTA! {cantidad}\n🛒 {que}\n🕒 "
               f"{datetime.fromtimestamp(c['created'], ZONA).strftime('%d/%m %H:%M')}")
    if nuevas:
        est["venta_ultima"] = nuevas[-1]["created"]
        leer_stripe(est)
        st = est.get("stripe_total", {})
        enviar(f"📈 Este mes llevas {euros(st.get('por_mes', {}).get(hoy()[:7], 0))}. ¡A por la siguiente!")


# ================================================================ MEMORIA Y RECORDATORIOS
def recordar(est, texto):
    texto = (texto or "").strip()
    if not texto:
        return "¿Qué quieres que recuerde?"
    est["memoria"].append({"fecha": hoy(), "texto": texto[:400]})
    return f"🧠 Guardado para siempre: «{texto[:400]}». Lo tendré en cuenta en todo lo que haga."


def olvidar(est, texto):
    t = (texto or "").lower().strip()
    antes = len(est["memoria"])
    est["memoria"] = [m for m in est["memoria"] if t not in m["texto"].lower()]
    quitados = antes - len(est["memoria"])
    return f"🗑️ Olvidado ({quitados})." if quitados else "No encuentro eso en mi memoria. Escribe /memoria para verla."


def ver_memoria(est):
    if not est["memoria"]:
        return "🧠 Mi memoria está vacía. Dime «recuerda que…» y lo guardo para siempre."
    return "🧠 LO QUE RECUERDO SIEMPRE:\n" + "\n".join(f"{i + 1}. {m['texto']}" for i, m in enumerate(est["memoria"][-40:]))


def poner_recordatorio(est, cuando, texto):
    try:
        momento = datetime.strptime((cuando or "").strip()[:16].replace("T", " "), "%Y-%m-%d %H:%M").replace(tzinfo=ZONA)
    except Exception:
        return "Dime el día y la hora, por ejemplo: «recuérdame mañana a las 10 llamar al proveedor»."
    if momento < ahora() - timedelta(minutes=5):
        return "Esa hora ya ha pasado. Dime otro día y hora y te aviso."
    est["recordatorios"].append({"cuando": momento.isoformat(), "texto": (texto or "")[:400]})
    return f"⏰ Hecho. El {momento.strftime('%d/%m a las %H:%M')} te recuerdo: «{texto}»."


def revisar_recordatorios(est):
    ahora_t = ahora()
    for r in list(est["recordatorios"]):
        try:
            momento = datetime.fromisoformat(r["cuando"])
        except Exception:
            est["recordatorios"].remove(r)
            continue
        if momento <= ahora_t:
            est["recordatorios"].remove(r)
            enviar(f"⏰ RECORDATORIO\n{r['texto']}")
            try:
                hablar("Recordatorio: " + r["texto"])
            except Exception:
                pass


def ver_recordatorios(est):
    if not est["recordatorios"]:
        return "⏰ No tienes recordatorios. Dime «recuérdame…» y te aviso."
    return "⏰ TUS RECORDATORIOS:\n" + "\n".join(
        f"• {datetime.fromisoformat(r['cuando']).strftime('%d/%m %H:%M')} — {r['texto']}" for r in est["recordatorios"])


# ================================================================ BÚSQUEDA EN INTERNET
def buscar_internet(pregunta):
    pedido = (f"{REGLAS}\n{contexto()}\n\nBusca en internet información actual y fiable para responder "
              f"al dueño en español sencillo, con datos concretos y, al final, 1-3 fuentes (solo el nombre de la web).\n"
              f"Pregunta: {pregunta}")
    try:
        return "🌍 " + gemini(pedido, herramientas=[{"google_search": {}}]).strip()
    except Ocupado:
        raise
    except Exception:
        return None


# ================================================================ PARTE SEMANAL
def parte_semanal(est):
    leer_stripe(est)
    dias = est.get("stripe_total", {}).get("por_dia", {})
    hoy_d = ahora().date()
    def suma(a, b):
        return sum(v for k, v in dias.items() if a <= k <= b)
    f = lambda n: (hoy_d - timedelta(days=n)).isoformat()
    esta, pasada = suma(f(6), f(0)), suma(f(13), f(7))
    flecha = "📈" if esta > pasada else ("📉" if esta < pasada else "➡️")
    hechas = [h for h in est["hecho"] if h["fecha"][:10] >= f(6)]
    inf = informe(est)
    t = (f"🗓️ PARTE SEMANAL DE COMMUNITY16 LLC\n\n💶 Ventas de esta semana: {euros(esta)} {flecha} "
         f"(la anterior: {euros(pasada)})\n🛠️ Mejoras hechas esta semana: {len(hechas)}\n"
         f"👀 Visitas (2 semanas): {est.get('informe', {}).get('visitas', 0)}\n")
    try:
        plan = gemini(f"{REGLAS}\n{contexto()}\nCon estos datos:\n{inf}\n\nEscribe en 3 viñetas cortas el plan "
                      "de acción de la próxima semana para vender más. Solo las 3 viñetas.").strip()
        t += "\n🎯 PLAN PARA LA SEMANA\n" + plan
    except Exception:
        pass
    return t


# ================================================================ NEGOCIOS
def crear_web(p):
    nombre = nombre_limpio(p.get("nombre_repo"))
    s, _ = gh("GET", f"/repos/{dueno()}/{nombre}")
    if s == 200:
        nombre = f"{nombre}-{ahora().strftime('%m%d%H%M')}"
    pedido = f"""{REGLAS}
{contexto()}
{empresa_txt()}

Crea una web completa y lista para publicar en GitHub Pages.
Encargo: {p.get('instrucciones') or p.get('resumen')}

Devuelve SOLO un JSON así:
{{"archivos": [{{"ruta": "index.html", "contenido": "..."}}]}}
Como máximo 6 archivos. Obligatorio index.html. Sin imágenes binarias (usa emojis, SVG o CSS).
Incluye aviso-legal.html y privacidad.html con los datos de la empresa."""
    res = a_json(gemini(pedido, solo_json=True))
    archivos = [a for a in res.get("archivos", [])
                if isinstance(a, dict) and a.get("ruta") and a.get("contenido")]
    if not any(a["ruta"] == "index.html" for a in archivos):
        raise RuntimeError("Gemini no terminó la página principal. Pídemelo otra vez.")
    s, d = gh("POST", "/user/repos", {"name": nombre, "private": False, "auto_init": True,
                                      "description": (p.get("resumen") or "")[:300]})
    if s != 201:
        raise RuntimeError(f"No pude crear el repositorio: {str(d)[:200]}")
    repo, rama = d["full_name"], d.get("default_branch", "main")
    time.sleep(3)
    for a in archivos[:6]:
        ruta = a["ruta"].lstrip("/")
        if ".." in ruta or ruta.startswith(".github"):
            continue
        escribir(repo, ruta, a["contenido"], "Creado por el motor")
    activar_pages(repo, rama)
    url = f"https://{dueno().lower()}.github.io/{nombre}/"
    gh("PATCH", f"/repos/{repo}", {"homepage": url})
    return (f"✅ Web creada en un proyecto nuevo de GitHub: {nombre}\n🌐 {url}\n"
            "(tarda 1-2 minutos en verse la primera vez)")


def elegir_archivo(repo, instrucciones):
    archivos = [a for a in lista_archivos(repo)
                if a.endswith((".html", ".css", ".js", ".md", ".json")) and not a.startswith(".github")]
    if not archivos:
        return None
    if archivos == ["index.html"]:
        return "index.html"
    pedido = ("Archivos de la web:\n" + "\n".join(archivos[:300]) +
              f"\n\nEncargo: {instrucciones}\n"
              "¿Qué UN archivo hay que cambiar? Responde SOLO un JSON: {\"archivo\": \"ruta\"}")
    elegido = a_json(gemini(pedido, solo_json=True)).get("archivo")
    return elegido if elegido in archivos else ("index.html" if "index.html" in archivos else None)


def mejorar_web(p, est):
    repo = repo_completo(p.get("repo"))
    archivo = p.get("archivo") or elegir_archivo(repo, p.get("instrucciones", ""))
    viejo, sha_viejo = leer(repo, archivo) if archivo else (None, None)
    if viejo is None:
        archivo = elegir_archivo(repo, p.get("instrucciones", ""))
        viejo, sha_viejo = leer(repo, archivo) if archivo else (None, None)
    if viejo is None:
        raise RuntimeError(f"Dime el nombre del archivo que cambio en {repo} y lo hago.")
    if len(viejo) > 180000:
        raise RuntimeError(f"{archivo} es muy grande: pídeme el cambio por partes "
                           "(por ejemplo, solo la portada) y lo hago.")
    pedido = f"""{REGLAS}
{contexto()}
{empresa_txt()}

Este es el archivo "{archivo}" de la web "{repo}":
=====
{viejo}
=====
Cambio que hay que hacer: {p.get('instrucciones') or p.get('resumen')}

Devuelve SOLO el archivo completo ya cambiado, de principio a fin, sin explicaciones.
No quites nada que funcione y no tenga que ver con el cambio."""
    nuevo = quitar_vallas(gemini(pedido))
    if len(nuevo) < len(viejo) * 0.6:
        raise RuntimeError("El resultado salió cortado y lo he guardado sin publicar para "
                           "proteger la web. Pídemelo otra vez o con un cambio más pequeño.")
    est["deshacer"].append({"repo": repo, "archivo": archivo, "blob": sha_viejo})
    escribir(repo, archivo, nuevo, f"Mejora del motor: {(p.get('resumen') or '')[:60]}")
    return (f"✅ Mejorada tu web {repo} (archivo {archivo}).\n"
            "En 1-2 minutos se ve el cambio. Si no te gusta, escribe /deshacer")


def mejorar_motor(p, est):
    """Yarvis se mejora a sí mismo, con copia de seguridad y comprobación antes de guardar."""
    viejo, sha_viejo = leer(MOTOR_REPO, "motor.py")
    if not viejo:
        raise RuntimeError("No encuentro mi propio código. Pídemelo otra vez en un rato.")
    pedido = f"""Eres un programador experto en Python. Este es el programa completo de un asistente
llamado Yarvis (motor.py), que funciona en GitHub Actions con Gemini, Telegram y GitHub:
=====
{viejo}
=====
Cambio que pide el dueño: {p.get('instrucciones') or p.get('resumen')}

Reglas: solo librería estándar de Python (y cryptography, ya instalada); no toques las claves;
mantén todo lo que ya funciona; textos para el dueño en español sencillo y positivo.
Devuelve SOLO el archivo motor.py completo ya cambiado, de principio a fin, sin explicaciones."""
    nuevo = quitar_vallas(gemini(pedido))
    if len(nuevo) < len(viejo) * 0.85 or "def main(" not in nuevo:
        raise RuntimeError("El cambio salió incompleto y no lo he aplicado, para no romperme. "
                           "Pídemelo otra vez, con un cambio más concreto.")
    try:
        compile(nuevo, "motor.py", "exec")
    except SyntaxError as e:
        raise RuntimeError(f"El cambio tenía un fallo (línea {e.lineno}) y no lo he aplicado. "
                           "Pídemelo otra vez y lo intento de nuevo.")
    est["deshacer"].append({"repo": MOTOR_REPO, "archivo": "motor.py", "blob": sha_viejo})
    escribir(MOTOR_REPO, "motor.py", nuevo, f"Yarvis se mejora: {(p.get('resumen') or '')[:60]}")
    return ("🧬 Me he mejorado. El cambio funcionará en mi próximo turno.\n"
            "Para aplicarlo ya escribe /reiniciar. Si algo no te gusta, escribe /deshacer.")


def deshacer(est):
    if not est["deshacer"]:
        return "No hay cambios recientes que deshacer."
    u = est["deshacer"].pop()
    antes = copia_de(u)
    if antes is None:
        return "Esa copia ya no está disponible. Dime qué quieres recuperar y lo arreglo."
    escribir(u["repo"], u["archivo"], antes, "Deshecho por el motor")
    return f"↩️ Listo: {u['repo']} ({u['archivo']}) vuelve a estar como antes."


def url_de(repo, archivo=None):
    nombre = (repo or "").split("/")[-1]
    base = next((w["url"] for w in mis_webs() if w["repo"] == nombre),
                f"https://{dueno().lower()}.github.io/{nombre}/")
    if not base.endswith("/"):
        base += "/"
    if archivo and archivo != "index.html" and archivo.endswith(".html"):
        base += archivo
    return base


def captura(url):
    """Foto de cómo ha quedado la web, cuando GitHub ya la ha publicado."""
    try:
        time.sleep(110)
        web = f"{url}?v={int(time.time())}"
        foto = "https://s0.wp.com/mshots/v1/" + urllib.parse.quote(web, safe="") + "?w=1100&h=1600"
        http("GET", foto, espera=60)
        time.sleep(50)
        http("GET", foto, espera=60)
        tg("sendPhoto", {"chat_id": TG_CHAT, "photo": foto,
                         "caption": "📸 Así ha quedado. Pulsa «Ver cómo quedó» para verla en vivo."})
    except Exception as e:
        print("Aviso de captura:", str(e)[:150])


def mostrar_resultado(texto, url, deshacer_boton=True):
    teclas = []
    if url:
        teclas.append([{"text": "👀 Ver cómo quedó", "url": url}])
    if deshacer_boton:
        teclas.append(fila(("↩️ Deshacer este cambio", "dz:0")))
    enviar(texto, {"inline_keyboard": teclas} if teclas else None)
    if url:
        threading.Thread(target=captura, args=(url,), daemon=True).start()


def ejecutar(p, est):
    if p["tipo"] == "crear_web":
        r = crear_web(p)
        url = re.search(r"https://\S+", r)
        mostrar_resultado(r + "\n\n📝 " + (p.get("resumen") or ""), url.group(0) if url else None, False)
    elif p["tipo"] == "mejorar_motor":
        r = mejorar_motor(p, est)
        enviar(r)
    else:
        r = mejorar_web(p, est)
        u = est["deshacer"][-1] if est["deshacer"] else {}
        mostrar_resultado(r + "\n\n📝 Qué he hecho: " + (p.get("resumen") or ""),
                          url_de(p.get("repo"), u.get("archivo")))
    est["hecho"].append({"fecha": ahora().isoformat()[:16], "resumen": p.get("resumen", "")[:200],
                         "repo": p.get("repo") or p.get("nombre_repo", "")})
    return None


def ejecutar_aprobada(pid, p, est):
    ejecutar(p, est)
    est.setdefault("aprobadas", {}).pop(pid, None)


def reenviar_pendientes(est):
    if not est["pendientes"]:
        return "No hay ideas esperando respuesta. Escribe /ideas para pedir nuevas."
    enviar(f"📋 Ideas esperando tu respuesta: {len(est['pendientes'])}")
    for pid, p in list(est["pendientes"].items()):
        tipo = {"crear_web": "🆕 WEB NUEVA", "mejorar_motor": "🧬 MEJORA DE YARVIS"}.get(p.get("tipo"), "🔧 MEJORA")
        donde = f"\n📁 {p.get('repo') or p.get('nombre_repo')}" if (p.get("repo") or p.get("nombre_repo")) else ""
        enviar(f"{tipo}{donde}\n\n{p.get('resumen', '')}\n\n¿Lo hago?",
               {"inline_keyboard": [fila(("✅ Sí, hazlo", "si:" + pid), ("❌ No", "no:" + pid))]})
    return None


def ideas(est):
    webs = mis_webs()
    hecho = "\n".join(f"- {h['resumen']}" for h in est["hecho"][-20:]) or "(nada aún)"
    ya = "\n".join(f"- {p.get('resumen', '')}" for p in est["pendientes"].values()) or "(nada)"
    n = int(CONFIG.get("ideas_por_dia", 4))
    pedido = f"""{REGLAS}
{contexto()}

Mis webs:
{texto_webs(webs)}

Lo que ya se hizo hace poco (no lo repitas):
{hecho}

Ideas que ya están esperando respuesta (no las repitas):
{ya}

Propón {n} ideas concretas para ganar más dinero, ordenadas de más a menos dinero.
Como máximo UNA puede ser una web nueva, y solo si no existe ya una parecida.
Cada idea debe poder hacerse cambiando un archivo o creando una web pequeña.
Devuelve SOLO un JSON: lista de objetos con
"tipo": "mejorar_web" o "crear_web",
"repo": nombre exacto del repositorio (solo si es mejora),
"nombre_repo": nombre corto en minúsculas con guiones (solo si es web nueva),
"resumen": 2-3 frases sencillas: qué es y por qué dará dinero,
"instrucciones": encargo detallado para quien lo programe."""
    lista = a_json(gemini(pedido, solo_json=True))
    if isinstance(lista, dict):
        lista = lista.get("ideas", [])
    nombres = {w["repo"] for w in webs}
    buenas = [i for i in lista[:n] if i.get("tipo") == "crear_web" or
              (i.get("tipo") == "mejorar_web" and i.get("repo") in nombres)]
    enviar(f"💡 Ideas de hoy para ganar más ({len(buenas)}):")
    for idea in buenas:
        pedir_permiso(est, idea)


# ================================================================ CUENTAS
def apuntar(est, clase, importe, concepto):
    est["apuntes"].append({"fecha": hoy(), "clase": clase, "importe": round(abs(importe), 2),
                           "concepto": (concepto or "").strip()[:120], "origen": "tú"})
    signo = "➕" if clase == "ingreso" else "➖"
    return f"{signo} Apuntado {clase}: {euros(abs(importe))} · {concepto or 'sin concepto'}\n\n" + resumen_cuentas(est)


def resumen_mes(est):
    mes = hoy()[:7]
    ing = sum(a["importe"] for a in est["apuntes"] if a["fecha"][:7] == mes and a["clase"] == "ingreso")
    gas = sum(a["importe"] for a in est["apuntes"] if a["fecha"][:7] == mes and a["clase"] == "gasto")
    stripe = est.get("stripe_mes", {}).get(mes, 0)
    ing_total = ing + stripe
    objetivo = float(est.get("objetivo") or 0)
    dia = ahora().day
    import calendar
    dias_mes = calendar.monthrange(ahora().year, ahora().month)[1]
    falta = max(objetivo - (ing_total - gas), 0) if objetivo else 0
    dias_restan = max(dias_mes - dia + 1, 1)
    return {"mes": mes, "ingresos": round(ing_total, 2), "ingresos_stripe": round(stripe, 2),
            "gastos": round(gas, 2), "beneficio": round(ing_total - gas, 2),
            "objetivo": objetivo, "falta": round(falta, 2),
            "por_dia": round(falta / dias_restan, 2) if objetivo else 0, "dias_restan": dias_restan}


def resumen_cuentas(est):
    r = resumen_mes(est)
    t = (f"📊 Cuentas de {r['mes']}\n"
         f"Ingresos: {euros(r['ingresos'])}" + (f" (Stripe {euros(r['ingresos_stripe'])})" if r['ingresos_stripe'] else "") +
         f"\nGastos: {euros(r['gastos'])}\nBeneficio: {euros(r['beneficio'])}")
    if r["objetivo"]:
        pct = min(100, int(100 * max(r["beneficio"], 0) / r["objetivo"]))
        t += (f"\n\n🎯 Objetivo: {euros(r['objetivo'])} ({pct}% conseguido)\n"
              f"Falta: {euros(r['falta'])} → unos {euros(r['por_dia'])} al día durante {r['dias_restan']} días")
    else:
        t += "\n\n🎯 Pon tu objetivo del mes así: /objetivo 3000"
    return t


def leer_stripe(est):
    """Lee tus cobros de Stripe (solo lectura): lo de este mes y el total desde el principio."""
    if not STRIPE_KEY:
        return
    mes_actual = hoy()[:7]
    total, por_mes, por_dia, cobros, monedas, despues = 0.0, {}, {}, 0, {}, None
    for _ in range(30):
        q = "limit=100" + (f"&starting_after={despues}" if despues else "")
        s, d = http("GET", "https://api.stripe.com/v1/charges?" + q, None,
                    {"Authorization": "Bearer " + STRIPE_KEY})
        if s != 200:
            print("Aviso de Stripe:", s, str(d)[:150])
            est["stripe_error"] = f"Stripe respondió {s}"
            return
        for c in d.get("data", []):
            if c.get("paid") and c.get("status") == "succeeded":
                neto = (c.get("amount", 0) - c.get("amount_refunded", 0)) / 100.0
                mon = (c.get("currency") or "eur").upper()
                monedas[mon] = round(monedas.get(mon, 0) + neto, 2)
                mes = datetime.fromtimestamp(c.get("created", 0), ZONA).strftime("%Y-%m")
                por_mes[mes] = round(por_mes.get(mes, 0) + neto, 2)
                dia = datetime.fromtimestamp(c.get("created", 0), ZONA).strftime("%Y-%m-%d")
                por_dia[dia] = round(por_dia.get(dia, 0) + neto, 2)
                total += neto
                cobros += 1
        if not d.get("has_more") or not d.get("data"):
            break
        despues = d["data"][-1]["id"]
    est.setdefault("stripe_mes", {})[mes_actual] = por_mes.get(mes_actual, 0)
    est["stripe_total"] = {"total": round(total, 2), "cobros": cobros, "monedas": monedas,
                           "por_mes": dict(sorted(por_mes.items())[-12:]),
                           "por_dia": dict(sorted(por_dia.items())[-60:]), "fecha": ahora().isoformat()[:16]}
    est.pop("stripe_error", None)


def importe_monedas(monedas):
    if not monedas:
        return euros(0)
    return " + ".join(euros(v) if m == "EUR" else f"{v:,.2f} {m}".replace(",", "X").replace(".", ",").replace("X", ".")
                      for m, v in monedas.items())


def web_viva(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Yarvis"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status < 400
    except Exception:
        return False


def informe(est):
    """Cómo están todas tus webs y tiendas, sus visitas y lo que has facturado."""
    leer_stripe(est)
    filas, visitas_total, caidas, por_web = [], 0, [], {}
    for w in mis_webs():
        repo = f"{dueno()}/{w['repo']}"
        s, t = gh("GET", f"/repos/{repo}/traffic/views")
        vistas = t.get("count", 0) if s == 200 else 0
        personas = t.get("uniques", 0) if s == 200 else 0
        s, info = gh("GET", f"/repos/{repo}")
        cambio = (info.get("pushed_at") or "")[:10] if s == 200 else ""
        origen = ""
        if vistas:
            s, refs = gh("GET", f"/repos/{repo}/traffic/popular/referrers")
            if s == 200 and refs:
                origen = ", ".join(r.get("referrer", "") for r in refs[:2])
        viva = web_viva(w["url"])
        if not viva:
            caidas.append(w["repo"])
        visitas_total += vistas
        por_web[w["repo"]] = {"visitas": vistas, "personas": personas, "viva": viva, "origen": origen}
        filas.append((vistas, f"{'🟢' if viva else '🔴'} {w['repo']} — {vistas} visitas ({personas} personas)"
                              + (f" · llegan de {origen}" if origen else "")
                              + (f" · último cambio {cambio}" if cambio else "")))
    filas.sort(key=lambda x: -x[0])
    st = est.get("stripe_total")
    if STRIPE_KEY and st:
        mes = hoy()[:7]
        dinero = (f"💶 FACTURADO\nEste mes: {euros(st['por_mes'].get(mes, 0))}\n"
                  f"Total desde el principio: {importe_monedas(st['monedas'])} ({st['cobros']} cobros)")
    elif STRIPE_KEY:
        dinero = "💶 FACTURADO\nStripe no ha respondido ahora; lo vuelvo a mirar en un rato."
    else:
        dinero = "💶 FACTURADO\nPara verlo falta la llave STRIPE_KEY en GitHub."
    texto = (f"📊 ESTADO DE TUS NEGOCIOS ({ahora().strftime('%d/%m %H:%M')})\n\n{dinero}\n\n"
             f"👀 Visitas de las últimas 2 semanas: {visitas_total} en {len(filas)} webs\n"
             + (f"🔴 No abren ahora: {', '.join(caidas)}\n" if caidas else "✅ Todas las webs abren bien\n")
             + "\n" + "\n".join(f for _, f in filas))
    est["informe"] = {"fecha": ahora().isoformat()[:16], "visitas": visitas_total, "caidas": caidas,
                      "webs": len(filas), "por_web": por_web}
    return texto


# ================================================================ BIENESTAR
def preguntar_sueno():
    enviar("🌅 Buenos días. ¿Cuántas horas has dormido?",
           {"inline_keyboard": [fila(("5 o menos", "su:5"), ("6", "su:6"), ("7", "su:7"), ("8 o más", "su:8"))]})


def preguntar_estres():
    enviar("🌙 ¿Cómo ha ido el día? Marca tu nivel de estrés (1 = tranquilo, 5 = mucho):",
           {"inline_keyboard": [fila(("1", "es:1"), ("2", "es:2"), ("3", "es:3"), ("4", "es:4"), ("5", "es:5"))]})


def registrar_bienestar(est, campo, valor):
    dia = hoy()
    reg = next((b for b in est["bienestar"] if b["fecha"] == dia), None)
    if not reg:
        reg = {"fecha": dia}
        est["bienestar"].append(reg)
    reg[campo] = valor
    if campo == "sueno":
        return f"😴 Apuntado: {valor}{'+' if valor >= 8 else ''} horas. " + (
            "¡Buen descanso! Hoy rindes al máximo 💪" if valor >= 7 else
            "Hoy intenta acostarte un poco antes: el descanso también hace crecer el negocio 🙏")
    ultimos = [b.get("estres") for b in est["bienestar"][-3:] if b.get("estres")]
    if len(ultimos) == 3 and min(ultimos) >= 4:
        return ("🧘 Apuntado. Llevas tres días con mucho estrés. Mañana regálate un rato de paseo, "
                "oración o descanso sin pantallas. Si te pesa mucho, hablarlo con alguien de confianza ayuda.")
    return "🙏 Apuntado. Descansa bien, mañana seguimos construyendo."


def resumen_bienestar(est):
    sem = est["bienestar"][-7:]
    if not sem:
        return "🌿 Aún no hay datos. Cada mañana te pregunto el sueño y cada noche el estrés."
    s = [b["sueno"] for b in sem if b.get("sueno")]
    e = [b["estres"] for b in sem if b.get("estres")]
    t = "🌿 Tu semana\n"
    if s:
        t += f"Sueño medio: {sum(s) / len(s):.1f} horas\n"
    if e:
        t += f"Estrés medio: {sum(e) / len(e):.1f} de 5\n"
    return t


# ================================================================ REDES
def nueva_publicacion(est):
    marca = CONFIG.get("marca", {})
    hechas = "\n".join(f"- {r.get('texto', '')[:80]}" for r in est["redes"][-10:]) or "(ninguna)"
    pedido = f"""Eres el responsable de redes sociales de una marca personal.
Persona: {marca.get('persona', 'un emprendedor')}.
Historia: {marca.get('historia', '')}
Tono: {marca.get('tono', '')}
Escribe UNA publicación nueva para Instagram, TikTok y Facebook, en español, que inspire.
Incluye un versículo bíblico corto y real de la traducción Reina-Valera 1909, copiado con exactitud,
con su cita (libro capítulo:versículo). Si no estás seguro del texto exacto, elige otro que sí sepas.
No la repitas con estas recientes:
{hechas}
Devuelve SOLO un JSON con: "texto" (máx. 600 caracteres), "versiculo", "cita", "hashtags" (lista de 6),
"idea_foto" (cómo debe ser la foto o vídeo, en una frase)."""
    p = a_json(gemini(pedido, solo_json=True))
    if isinstance(p, list):
        p = p[0] if p else {}
    rid = uuid.uuid4().hex[:8]
    p["fecha"] = hoy()
    est["redes_pend"][rid] = p
    texto = (f"📱 PUBLICACIÓN PARA HOY\n\n{p.get('texto', '')}\n\n📖 \"{p.get('versiculo', '')}\" "
             f"({p.get('cita', '')}, RV1909)\n\n{' '.join(p.get('hashtags', []))}\n\n"
             f"📸 Foto: {p.get('idea_foto', '')}")
    enviar(texto, {"inline_keyboard": [fila(("✅ Guardar", "rs:" + rid), ("🔄 Otra", "ro:" + rid))]})


# ================================================================ PANEL (web + app)
def cifrar(texto):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    sal, iv = os.urandom(16), os.urandom(12)
    clave = hashlib.pbkdf2_hmac("sha256", PANEL_CLAVE.encode("utf-8"), sal, 200000, 32)
    datos = AESGCM(clave).encrypt(iv, texto.encode("utf-8"), None)
    b = lambda x: base64.b64encode(x).decode()
    return json.dumps({"v": 1, "sal": b(sal), "iv": b(iv), "datos": b(datos)})


def asegurar_panel():
    repo = f"{dueno()}/{NOMBRE_PANEL}"
    s, d = gh("GET", f"/repos/{repo}")
    nuevo = s == 404
    if nuevo:
        gh("POST", "/user/repos", {"name": NOMBRE_PANEL, "private": False, "auto_init": True,
                                   "description": "Mi panel privado (datos cifrados)"})
        time.sleep(4)
    carpeta = os.path.join(AQUI, "panel")
    if os.path.isdir(carpeta):
        for nombre in sorted(os.listdir(carpeta)):
            with open(os.path.join(carpeta, nombre), encoding="utf-8") as f:
                contenido = f.read()
            actual, _ = leer(repo, nombre)
            if actual != contenido:
                escribir(repo, nombre, contenido, "Panel actualizado por el motor")
    if nuevo:
        activar_pages(repo)
        enviar(f"📲 Tu panel está listo: https://{dueno().lower()}.github.io/{NOMBRE_PANEL}/\n"
               "Ábrelo en el móvil y pulsa «Añadir a pantalla de inicio» para tenerlo como app.")
    return repo


def publicar_panel(est):
    if not PANEL_CLAVE:
        return
    try:
        repo = asegurar_panel()
        s, me = http("GET", f"https://api.telegram.org/bot{TG_TOKEN}/getMe")
        bot = (me.get("result") or {}).get("username", "")
        mes = hoy()[:7]
        datos = {
            "bot": bot,
            "webs": mis_webs(),
            "pendientes": [{"id": pid, "tipo": p.get("tipo"), "repo": p.get("repo") or p.get("nombre_repo", ""),
                            "resumen": p.get("resumen", ""), "fecha": p.get("fecha", "")}
                           for pid, p in est["pendientes"].items()],
            "hecho": est["hecho"][-30:][::-1],
            "cuentas": resumen_mes(est),
            "apuntes": [a for a in est["apuntes"] if a["fecha"][:7] == mes][-50:][::-1],
            "bienestar": est["bienestar"][-14:],
            "redes": est["redes"][-20:][::-1],
            "facturado_total": est.get("stripe_total", {}),
            "informe": est.get("informe", {}),
            "aprendizaje_diario": est.get("aprendizaje_diario", [])[-10:][::-1],
            "estrategias_guerrilla": est.get("estrategias_guerrilla", [])[-10:][::-1],
            "recordatorios": est.get("recordatorios", []),
            "mejoras_yarvis": est.get("mejoras_yarvis", [])[-20:][::-1],
            "mantenimiento": est.get("mantenimiento", {}).get("historial", [])[-20:][::-1],
            "mejora_webs": est.get("mejora_webs", {}).get("historial", [])[-40:][::-1],
            "ias": ias_activas(),
            "habilidades": [{"nombre": n, "descripcion": h["info"].get("descripcion", "")}
                            for n, h in HABILIDADES.items()],
        }
        texto = json.dumps(datos, ensure_ascii=False, sort_keys=True)
        huella = hashlib.sha256(texto.encode()).hexdigest()
        if huella == est.get("panel_hash"):
            return
        datos["actualizado"] = ahora().strftime("%d/%m/%Y %H:%M")
        escribir(repo, "datos.json", cifrar(json.dumps(datos, ensure_ascii=False)), "datos")
        est["panel_hash"] = huella
    except Exception as e:
        print("Aviso del panel:", str(e)[:200])


# ================================================================ TUS MENSAJES
AYUDA = """🤖 Tu motor está activo.

Háblame normal, escribiendo o con notas de voz, por ejemplo:
• "Mejora la portada de sports-edge"
• "Crea una web de recetas fáciles con afiliados"
• "He vendido 120 € en DAZMOND" o "He pagado 15 € del dominio"
• "¿Cómo van mis tiendas y cuánto he facturado?"

📂 NEGOCIOS
/ideas – ideas para ganar más
/pendientes – vuelvo a enseñarte las ideas sin responder
/webs – tus webs
/estado – cómo van todas tus webs y tiendas, visitas y lo facturado
/vigia – compruebo ahora mismo que todo funciona
/parte – parte semanal: ventas, mejoras y plan
/aprende – analizo tus webs y te doy 3 tácticas nuevas
/mantenimiento – lo último que he arreglado solo
/habilidades – mis habilidades extra
/zona – mi app propia para hablarme escribiendo o con voz
/mejora – aprendo una habilidad nueva ahora

🧠 MEMORIA Y AVISOS
«Recuerda que…» – lo guardo para siempre y lo aplico en todo
/memoria – lo que recuerdo
«Recuérdame mañana a las 10…» – te aviso a esa hora
/recordatorios – tus avisos pendientes

🛡️ AUTOMÁTICO
• Vigilo tus webs y procesos cada 30 min y ARREGLO SOLO lo que falle
  (si un arreglo no funciona, lo deshago y pruebo otro)
• Cada día a las 11:00 mejoro tus webs (una mejora segura en cada una, por turnos)
  y si alguna deja de abrir, la devuelvo sola a como estaba
• Cada día a las 13:00 aprendo una habilidad nueva, la pruebo y la activo
• Te aviso al momento de cada venta en Stripe
• Cada mañana: informe, ideas y lo que he aprendido
• Cada domingo a las 21:00: parte semanal
• Busco en internet cuando hace falta información actual
/salud – cómo estoy yo (memoria, guardado y turnos)
/ias – las inteligencias artificiales gratis que uso
/mejorawebs – lo que he mejorado en tus webs (ya = ahora, off/on = pausar)
/deshacer – quito el último cambio
/reiniciar – aplico al momento mis mejoras

💶 CUENTAS
/ingreso 120 venta tienda
/gasto 15 dominio
/objetivo 3000 – tu meta de beneficio del mes
/cuentas – cómo vas

🌿 BIENESTAR
Cada mañana te pregunto el sueño y cada noche el estrés.
/bienestar – tu semana

📱 REDES
/post – una publicación nueva ahora
Cada mañana te preparo una.

🎙️ VOZ
Mándame notas de voz y te contesto con voz y por escrito.
/voz – activa o quita que te conteste siempre con voz

📲 /panel – enlace a tu panel (web y app)

Te contesto en un minuto como mucho.
Nada se publica sin que pulses ✅."""


def entender(texto, est):
    webs = mis_webs()
    charla = "\n".join(f"{c['quien']}: {c['texto']}" for c in est["charla"][-10:])
    pedido = f"""{REGLAS}
{contexto()}

Mis webs (nombre exacto del repositorio: descripción):
{texto_webs(webs)}

Conversación reciente:
{charla}

Nuevo mensaje del dueño: {texto}

Decide qué hacer y devuelve SOLO un JSON con:
"tipo": "respuesta" (contestar, opinar, dar ideas o aclarar),
        "crear_web" (pide crear una web que no existe),
        "mejorar_web" (pide cambiar una web suya; si dice que una web ya existe, usa esa),
        "apunte" (cuenta un ingreso o un gasto de dinero),
        "mejorar_motor" (pide cambiar o mejorar a Yarvis mismo: cómo contesta, qué hace, nuevas funciones),
        "informe" (pregunta cómo van sus webs o tiendas, visitas, ventas, cuánto ha facturado o el estado del negocio),
        "recordar" (te pide que recuerdes algo para siempre: una regla, un dato, una preferencia),
        "olvidar" (te pide que olvides algo que recordabas),
        "recordatorio" (te pide que le avises en un día y hora),
        "buscar" (pregunta algo que necesita información actual de internet: competencia, precios, noticias, tendencias, proveedores),
"respuesta": tu contestación en español sencillo y positivo (si tipo es respuesta),
"repo": nombre exacto del repositorio de la lista (si es mejora),
"archivo": archivo a cambiar si lo sabes (si no, vacío),
"nombre_repo": nombre corto en minúsculas con guiones (si es web nueva),
"clase": "ingreso" o "gasto" (si es apunte), "importe": número (si es apunte), "concepto": texto corto,
"dato": lo que hay que recordar u olvidar, o el texto del aviso (si es recordar, olvidar o recordatorio),
"cuando": fecha y hora del aviso en formato AAAA-MM-DD HH:MM (si es recordatorio; ahora es {ahora().strftime('%Y-%m-%d %H:%M')}, {['lunes','martes','miércoles','jueves','viernes','sábado','domingo'][ahora().weekday()]}, hora de España),
"resumen": 2-3 frases sencillas de lo que vas a hacer,
"instrucciones": encargo detallado para quien lo programe."""
    plan = a_json(gemini(pedido, solo_json=True))
    if isinstance(plan, list):
        plan = plan[0] if plan else {}
    tipo = plan.get("tipo")
    if tipo == "informe":
        return informe(est)
    if tipo == "recordar":
        return recordar(est, plan.get("dato") or texto)
    if tipo == "olvidar":
        return olvidar(est, plan.get("dato") or texto)
    if tipo == "recordatorio":
        return poner_recordatorio(est, plan.get("cuando"), plan.get("dato") or texto)
    if tipo == "buscar":
        r = buscar_internet(texto)
        if r:
            return r
    if tipo == "apunte" and plan.get("importe"):
        return apuntar(est, "gasto" if plan.get("clase") == "gasto" else "ingreso",
                       float(plan["importe"]), plan.get("concepto", ""))
    if tipo == "mejorar_web" and plan.get("repo") not in {w["repo"] for w in webs}:
        return "¿En cuál de tus webs lo hago? Escribe /webs para ver los nombres."
    if tipo in ("crear_web", "mejorar_web", "mejorar_motor"):
        pedir_permiso(est, plan)
        return None
    return plan.get("respuesta") or "Cuéntamelo con otras palabras y me pongo con ello."


# ---------------------------------------------------------------- trabajos largos en segundo plano
COLA = queue.Queue()
REINICIAR = False


def en_cola(est, aviso, tarea, *args):
    """Contesta al momento y hace el trabajo largo detrás, sin dejar de escuchar."""
    pendientes = COLA.unfinished_tasks
    if aviso:
        enviar(aviso + (f"\n(Tengo {pendientes} tarea(s) delante, voy en orden)" if pendientes else ""))
    COLA.put((tarea, args, 0))


REINTENTOS = []  # (cuándo, tarea, args, intento)


def obrero():
    while True:
        tarea, args, n = COLA.get()
        try:
            r = tarea(*args)
            if isinstance(r, str) and r:
                enviar(r)
        except Ocupado:
            if n < 8:
                REINTENTOS.append((time.time() + 1200, tarea, args, n + 1))
                if n == 0:
                    enviar("⏳ Gemini (el cerebro gratis) está saturado ahora mismo.\n"
                           "Lo tengo apuntado y lo reintento yo solo cada 20 minutos. "
                           "Te aviso en cuanto esté hecho.")
            else:
                enviar("⏳ Gemini sigue saturado hoy. Lo dejo guardado y lo retomo en mi próximo turno.")
        except Exception as e:
            registrar_error(ESTADO, f"{getattr(tarea, '__name__', 'tarea')}: {e}")
            enviar(f"⚠️ {e}")
        finally:
            COLA.task_done()


def revisar_reintentos():
    ahora_s = time.time()
    for item in list(REINTENTOS):
        if item[0] <= ahora_s:
            REINTENTOS.remove(item)
            COLA.put((item[1], item[2], item[3]))


def responder(est, texto, voz=False):
    r = entender(texto, est)
    if r:
        est["charla"].append({"quien": "Motor", "texto": r[:1500]})
        if voz or est.get("voz"):
            enviar(r)
            hablar(r)
            return None
    return r


def escuchar_voz(est, file_id, tipo):
    texto = transcribir(file_id, tipo)
    if not texto:
        return "No he entendido la nota de voz. ¿Me la repites?"
    enviar(f"🎙️ He entendido: «{texto}»")
    est["charla"].append({"quien": "Dueño", "texto": texto[:1500]})
    return responder(est, texto, voz=True)


def boton(est, c):
    orden, _, dato = c.get("data", "").partition(":")
    aviso = {"si": "✅ Aprobado, me pongo con ello", "no": "❌ Descartada"}.get(orden, "👍")
    tg("answerCallbackQuery", {"callback_query_id": c["id"], "text": aviso})
    msg = c["message"]
    if orden in ("si", "no") and msg.get("text"):
        marca = ("\n\n✅ APROBADA — trabajando en ello. Te mando el resultado con el enlace."
                 if orden == "si" else "\n\n❌ DESCARTADA")
        tg("editMessageText", {"chat_id": TG_CHAT, "message_id": msg["message_id"],
                               "text": msg["text"][:3900] + marca})
    else:
        tg("editMessageReplyMarkup", {"chat_id": TG_CHAT, "message_id": msg["message_id"],
                                      "reply_markup": {"inline_keyboard": []}})
    if orden in ("si", "no"):
        p = est["pendientes"].pop(dato, None)
        if not p:
            enviar("Esa idea ya estaba atendida. Escribe /pendientes para ver las que quedan.")
        elif orden == "si":
            est.setdefault("aprobadas", {})[dato] = p
            en_cola(est, "⚙️ Manos a la obra. Cuando termine te mando el enlace y una foto de cómo quedó.",
                    ejecutar_aprobada, dato, p, est)
        else:
            enviar("👌 Descartada. No la vuelvo a proponer.")
    elif orden == "dz":
        enviar(deshacer(est))
    elif orden == "dw":
        c = est["mejora_webs"].get("copias", {}).pop(dato, None)
        if c and copia_de(c) is not None:
            escribir(c["repo"], c["archivo"], copia_de(c), "Mejora diaria deshecha por el dueño")
            enviar(f"↩️ Listo: {c['repo'].split('/')[-1]} vuelve a estar como antes.")
        else:
            enviar("Esa mejora ya está deshecha o es antigua. Si quieres otro cambio, dímelo y lo hago.")
    elif orden == "hq":
        HABILIDADES.pop(dato, None)
        if dato not in est["hab_off"]:
            est["hab_off"].append(dato)
        try:
            borrar_archivo(MOTOR_REPO, f"habilidades/{dato}.py", f"Quitada la habilidad {dato}")
        except Exception:
            pass
        enviar(f"🗑️ Habilidad quitada. No la vuelvo a usar.")
    elif orden == "su":
        enviar(registrar_bienestar(est, "sueno", int(dato)))
    elif orden == "es":
        enviar(registrar_bienestar(est, "estres", int(dato)))
    elif orden == "rs":
        p = est["redes_pend"].pop(dato, None)
        if p:
            est["redes"].append(p)
            enviar("✅ Guardada en tu panel, sección Redes, lista para copiar y publicar.")
    elif orden == "ro":
        est["redes_pend"].pop(dato, None)
        en_cola(est, "🔄 Preparando otra…", nueva_publicacion, est)


def procesar_texto(est, texto):
    """Lo que le escribes a Yarvis, venga de Telegram o de su Zona."""
    texto = (texto or "").strip()
    if not texto:
        return
    partes = texto.split(maxsplit=1)
    orden = partes[0].split("@")[0].lower()
    resto = partes[1] if len(partes) > 1 else ""
    if orden in ("/start", "/ayuda", "/help"):
        enviar(AYUDA)
    elif orden == "/ideas":
        en_cola(est, "💡 Pensando ideas… (tardo unos minutos)", ideas, est)
    elif orden == "/pendientes":
        r = reenviar_pendientes(est)
        if r:
            enviar(r)
    elif orden == "/webs":
        enviar("🌐 Tus webs:\n" + texto_webs(mis_webs()))
    elif orden == "/reiniciar":
        global REINICIAR
        REINICIAR = True
        enviar("🔄 Me reinicio para aplicar mis cambios. Vuelvo en 1-2 minutos.")
    elif orden == "/deshacer":
        enviar(deshacer(est))
    elif orden in ("/ingreso", "/gasto"):
        n = numero(resto)
        if n is None:
            enviar(f"Escríbelo así: {orden} 120 concepto")
        else:
            concepto = re.sub(r"-?\d+(?:[.,]\d+)?\s*(€|eur|euros)?", "", resto, count=1).strip()
            enviar(apuntar(est, orden[1:], n, concepto))
    elif orden == "/objetivo":
        n = numero(resto)
        if n is None:
            enviar("Escríbelo así: /objetivo 3000")
        else:
            est["objetivo"] = abs(n)
            enviar("🎯 Objetivo guardado.\n\n" + resumen_cuentas(est))
    elif orden in ("/estado", "/informe", "/tiendas"):
        en_cola(est, "📊 Revisando todas tus webs, visitas y Stripe… (1-2 minutos)", informe, est)
    elif orden == "/habilidades":
        enviar(ver_habilidades(est))
    elif orden == "/mejora":
        en_cola(est, "🧬 Diseñando y probando una habilidad nueva… (2-4 minutos)", mejora_diaria, est)
    elif orden == "/salud":
        enviar(ver_salud(est))
    elif orden == "/ias":
        enviar(ver_ias())
    elif orden == "/mejorawebs":
        r = resto.strip().lower()
        if r in ("off", "pausa", "apagar"):
            est["mejora_webs"]["apagado"] = True
            enviar("⏸️ Mejora diaria de webs en pausa. Escribe /mejorawebs on para encenderla.")
        elif r in ("on", "encender", "activar"):
            est["mejora_webs"]["apagado"] = False
            enviar("✅ Mejora diaria de webs encendida: cada día a las 11:00.")
        elif r in ("ya", "ahora"):
            en_cola(est, "🚀 Revisando y mejorando tus webs… (5-10 minutos)", mejora_webs_diaria, est, True)
        else:
            enviar(ver_mejoras_webs(est))
    elif orden == "/mantenimiento":
        enviar(ver_mantenimiento(est))
    elif orden in {h["info"].get("comando") for h in HABILIDADES.values() if h["info"].get("comando")}:
        nombre_h = next(n for n, h in HABILIDADES.items() if h["info"].get("comando") == orden)
        en_cola(est, "🧬 Un momento…", correr_habilidad, est, nombre_h, resto)
    elif orden == "/memoria":
        enviar(ver_memoria(est))
    elif orden == "/recordatorios":
        enviar(ver_recordatorios(est))
    elif orden == "/vigia":
        en_cola(est, "🛡️ Revisando todas tus webs y procesos…", vigia, est, True)
    elif orden == "/parte":
        en_cola(est, "🗓️ Preparando el parte semanal…", parte_semanal, est)
    elif orden == "/aprende":
        en_cola(est, "🧠 Analizando tus webs para aprender algo nuevo…", ejecutar_autoaprendizaje, est)
    elif orden == "/voz":
        est["voz"] = not est.get("voz")
        enviar("🔊 Desde ahora te contesto también con voz." if est["voz"]
               else "✍️ Desde ahora te contesto solo por escrito (si me mandas voz, te respondo con voz).")
    elif orden == "/cuentas":
        enviar(resumen_cuentas(est))
    elif orden == "/bienestar":
        enviar(resumen_bienestar(est))
    elif orden == "/post":
        en_cola(est, "📱 Preparando tu publicación…", nueva_publicacion, est)
    elif orden == "/zona":
        enviar(f"🏠 Mi Zona (mi app propia): https://{dueno().lower()}.github.io/{MOTOR_REPO.split('/')[-1]}/\n"
               "Ábrela, pon tu contraseña del panel y háblame escribiendo o con el micrófono.")
    elif orden == "/panel":
        enviar(f"📲 Tu panel: https://{dueno().lower()}.github.io/{NOMBRE_PANEL}/" if PANEL_CLAVE
               else "📲 Para activar tu panel falta guardar la llave PANEL_CLAVE en GitHub.")
    else:
        est["charla"].append({"quien": "Dueño", "texto": texto[:1500]})
        en_cola(est, "🧠 Recibido. Lo estoy pensando…", responder, est, texto)


def escuchar(est, espera=0):
    datos = tg("getUpdates", {"offset": est["offset"], "timeout": espera,
                              "allowed_updates": ["message", "callback_query"]})
    for u in datos.get("result", []):
        est["offset"] = u["update_id"] + 1
        try:
            if "callback_query" in u:
                c = u["callback_query"]
                if str(c["message"]["chat"]["id"]) == TG_CHAT:
                    boton(est, c)
                continue
            m = u.get("message") or {}
            if str(m.get("chat", {}).get("id")) != TG_CHAT:
                continue
            nota = m.get("voice") or m.get("audio")
            if nota:
                en_cola(est, "🎧 Te escucho…", escuchar_voz, est, nota["file_id"],
                        nota.get("mime_type") or "audio/ogg")
                continue
            if not m.get("text"):
                continue
            procesar_texto(est, m["text"])
        except Exception as e:
            enviar(f"⚠️ {e}")


# ================================================================ ZONA YARVIS (su propia app)
ZONA_SALIDA = queue.Queue()
ZONA_ENTRADA = queue.Queue()
_ZONA_CLAVE = None


def temas_zona():
    h = hashlib.sha256(("yarvis-zona:" + PANEL_CLAVE).encode("utf-8")).hexdigest()[:24]
    return f"yv{h}e", f"yv{h}s"


def clave_zona():
    global _ZONA_CLAVE
    if _ZONA_CLAVE is None:
        sal = hashlib.sha256(b"yarvis-zona-sal").digest()[:16]
        _ZONA_CLAVE = hashlib.pbkdf2_hmac("sha256", PANEL_CLAVE.encode("utf-8"), sal, 200000, 32)
    return _ZONA_CLAVE


def cifrar_zona(obj):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    iv = os.urandom(12)
    d = AESGCM(clave_zona()).encrypt(iv, json.dumps(obj, ensure_ascii=False).encode("utf-8"), None)
    return base64.b64encode(iv).decode() + "." + base64.b64encode(d).decode()


def descifrar_zona(texto):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    iv, d = texto.strip().split(".", 1)
    return json.loads(AESGCM(clave_zona()).decrypt(base64.b64decode(iv), base64.b64decode(d), None))


def a_zona(texto, botones=None):
    if PANEL_CLAVE:
        ZONA_SALIDA.put((texto, botones))


def _trozos_bytes(texto, maximo=2300):
    trozos, actual = [], ""
    for ch in texto:
        if len((actual + ch).encode("utf-8")) > maximo:
            trozos.append(actual)
            actual = ""
        actual += ch
    trozos.append(actual)
    return trozos


def emisor_zona():
    _, salida = temas_zona()
    while True:
        texto, botones = ZONA_SALIDA.get()
        try:
            teclas = []
            for filas in (botones or {}).get("inline_keyboard", []):
                teclas.append([{"t": b.get("text", ""), "d": b.get("callback_data"), "u": b.get("url")}
                               for b in filas])
            trozos = _trozos_bytes(texto or "")
            ident = uuid.uuid4().hex[:10]
            for n, trozo in enumerate(trozos):
                obj = {"i": ident, "n": n, "N": len(trozos), "t": trozo, "f": ahora().strftime("%d/%m %H:%M")}
                if n == len(trozos) - 1 and teclas:
                    obj["b"] = teclas
                req = urllib.request.Request(f"https://ntfy.sh/{salida}", data=cifrar_zona(obj).encode(),
                                             headers={"Content-Type": "text/plain"})
                urllib.request.urlopen(req, timeout=30).read()
                time.sleep(0.4)
        except Exception as e:
            print("Aviso de la zona (envío):", str(e)[:150])
            time.sleep(3)


def receptor_zona(est):
    entrada, _ = temas_zona()
    desde = est.get("zona_id") or str(int(time.time()))
    while True:
        try:
            with urllib.request.urlopen(f"https://ntfy.sh/{entrada}/json?since={desde}", timeout=120) as r:
                for linea in r:
                    try:
                        ev = json.loads(linea)
                    except Exception:
                        continue
                    if ev.get("event") != "message":
                        continue
                    desde = ev.get("id") or desde
                    try:
                        ZONA_ENTRADA.put((desde, descifrar_zona(ev.get("message", ""))))
                    except Exception:
                        print("Aviso de la zona: mensaje que no se puede abrir")
        except Exception as e:
            print("Aviso de la zona (escucha):", str(e)[:150])
            time.sleep(5)


def procesar_zona(est):
    while not ZONA_ENTRADA.empty():
        ident, d = ZONA_ENTRADA.get()
        est["zona_id"] = ident
        try:
            if d.get("b"):
                boton(est, {"id": "", "data": d["b"], "message": {"message_id": 0, "text": ""}})
            elif d.get("t"):
                procesar_texto(est, d["t"])
        except Exception as e:
            enviar(f"⚠️ {e}")


def arrancar_zona(est):
    if not PANEL_CLAVE:
        return
    threading.Thread(target=emisor_zona, daemon=True).start()
    threading.Thread(target=receptor_zona, args=(est,), daemon=True).start()


# ================================================================ ARRANQUE
def manana(est):
    preguntar_sueno()
    leer_stripe(est)
    try:
        enviar(informe(est))
    except Exception as e:
        print("Aviso del informe:", str(e)[:150])
    correr_habilidades(est, "diaria")
    for tarea in (ideas, nueva_publicacion, ejecutar_autoaprendizaje):
        try:
            tarea(est)
        except Exception as e:
            enviar(f"⚠️ {e}")
    if MOTOR_REPO:  # señal de vida para que GitHub mantenga el motor encendido
        escribir(MOTOR_REPO, "latido.txt", ahora().isoformat(), "latido")


def tareas_del_dia(est):
    h, dia = ahora(), hoy()
    marcas = est.setdefault("marcas", {})
    if h.hour >= 8 and marcas.get("manana") != dia:
        marcas["manana"] = dia
        en_cola(est, None, manana, est)
    if h.hour >= 11 and marcas.get("mejora_webs") != dia:
        marcas["mejora_webs"] = dia
        en_cola(est, None, mejora_webs_diaria, est)
    if h.hour >= 13 and marcas.get("mejora") != dia:
        marcas["mejora"] = dia
        en_cola(est, None, mejora_diaria, est)
    hora_k = h.strftime("%Y-%m-%d %H")
    if marcas.get("hora") != hora_k:
        marcas["hora"] = hora_k
        if any(x["info"].get("cuando") == "cada_hora" for x in HABILIDADES.values()):
            en_cola(est, None, correr_habilidades, est, "cada_hora")
    if h.weekday() == 6 and h.hour >= 21 and marcas.get("parte") != dia:
        marcas["parte"] = dia
        en_cola(est, None, parte_semanal, est)
    if (h.hour, h.minute) >= (22, 30) and marcas.get("noche") != dia:
        marcas["noche"] = dia
        leer_stripe(est)
        preguntar_estres()


def relanzar():
    """Antes de acabar su turno, el motor se vuelve a encender a sí mismo."""
    if MOTOR_REPO:
        s, d = gh("POST", f"/repos/{MOTOR_REPO}/actions/workflows/motor.yml/dispatches",
                  {"ref": "main", "inputs": {"accion": "vigilar"}})
        print("Relanzado:", s)


def main():
    global _WEBS
    faltan = [n for n, v in (("GEMINI_API_KEY", GEMINI_KEY), ("TELEGRAM_BOT_TOKEN", TG_TOKEN),
                             ("TELEGRAM_CHAT_ID", TG_CHAT), ("GH_TOKEN", GH_TOKEN)) if not v]
    if faltan:
        print("Faltan estas claves en Secrets:", ", ".join(faltan))
        sys.exit(1)
    global MOTOR_REPO
    if MOTOR_REPO:  # si el proyecto cambia de nombre en GitHub, Yarvis usa el nombre nuevo
        s, d = gh("GET", f"/repos/{MOTOR_REPO}")
        if s == 200 and d.get("full_name"):
            MOTOR_REPO = d["full_name"]
    accion = (sys.argv[1] if len(sys.argv) > 1 else "vigilar").strip().lower()
    est, original = cargar_estado()
    global ESTADO
    ESTADO = est
    cargar_habilidades(est)
    arrancar_zona(est)
    try:
        revisar_salud(est)
    except Exception as e:
        print("Salud:", e)
    if accion in ("manana", "ideas"):
        est.setdefault("marcas", {})["manana"] = hoy()
        try:
            manana(est)
        except Exception as e:
            enviar(f"⚠️ {e}")
    threading.Thread(target=obrero, daemon=True).start()
    aprobadas = dict(est.get("aprobadas", {}))
    if aprobadas:
        enviar(f"♻️ Retomo {len(aprobadas)} tarea(s) que aprobaste y aún no estaban terminadas.")
        for pid, p in aprobadas.items():
            COLA.put((ejecutar_aprobada, (pid, p, est), 0))
    inicio, webs_hora = time.time(), time.time()
    try:
        # Turno de unas 5 horas: escucha Telegram al momento y hace las tareas del día.
        while time.time() - inicio < 5.25 * 3600 and not REINICIAR:
            try:
                if time.time() - webs_hora > 1800:
                    _WEBS, webs_hora = None, time.time()
                escuchar(est, espera=8)
                procesar_zona(est)
                revisar_reintentos()
                revisar_recordatorios(est)
                vigilar_ventas(est)
                if time.time() - est["vigia"].get("ultima", 0) >= 1800 and not COLA.unfinished_tasks:
                    en_cola(est, None, vigia, est)
                if time.time() - est.get("salud", {}).get("revisada", 0) >= 1800:
                    revisar_salud(est)
                tareas_del_dia(est)
                publicar_panel(est)
                original = guardar_estado(est, original)
            except Exception as e:
                print("Aviso:", str(e)[:200])
                registrar_error(est, f"bucle: {e}")
                time.sleep(10)
        fin = time.time() + 1500  # deja terminar lo que esté haciendo (máx. 25 min)
        while COLA.unfinished_tasks and time.time() < fin:
            escuchar(est, espera=20)
            original = guardar_estado(est, original)
    finally:
        try:
            publicar_panel(est)
        except Exception as e:
            print("Panel:", e)
        try:
            guardar_estado(est, original)
        except Exception as e:
            print("Memoria:", e)
        relanzar()
    print("Turno terminado.")


if __name__ == "__main__":
    main()
