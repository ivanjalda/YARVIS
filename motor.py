#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YARVIS  (versión 17 - Community16 LLC)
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


PATRONES_SECRETOS = [r"sk_live_[A-Za-z0-9]{10,}", r"rk_live_[A-Za-z0-9]{10,}", r"sk_test_[A-Za-z0-9]{10,}",
                     r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"gsk_[A-Za-z0-9]{20,}",
                     r"AIza[0-9A-Za-z_\-]{30,}", r"xox[bp]-[A-Za-z0-9-]{10,}", r"\b\d{8,10}:AA[0-9A-Za-z_\-]{30,}"]


def secretos_en(texto):
    return set(m for pat in PATRONES_SECRETOS for m in re.findall(pat, texto or ""))


def escribir(repo, ruta, contenido, mensaje):
    viejo_txt, sha = leer(repo, ruta)
    nombre_repo = repo.split("/")[-1]
    if nombre_repo not in ("memoria-yarvis", "motor-memoria", "mi-panel"):
        # Seguridad: nunca publicar una clave secreta nueva en una web.
        if secretos_en(contenido) - secretos_en(viejo_txt):
            raise RuntimeError(f"He frenado el cambio en {ruta}: llevaba una clave secreta y la web es pública.")
    datos = {"message": mensaje,
             "content": base64.b64encode(contenido.encode("utf-8")).decode()}
    if sha:
        datos["sha"] = sha
    s, d = gh("PUT", f"/repos/{repo}/contents/{urllib.parse.quote(ruta)}", datos)
    if s not in (200, 201):
        raise RuntimeError(f"No pude guardar {ruta} en {repo}: {str(d)[:200]}")
    if nombre_repo not in ("memoria-yarvis", "motor-memoria", "mi-panel") and ruta != "latido.txt":
        anotar_cambio(nombre_repo, ruta, mensaje)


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
    for k, n in (("registro", 400), ("experimentos", 200), ("archivadas", 150)):
        if isinstance(est.get(k), list):
            est[k] = est[k][-n:]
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
    m = est.get("mentor") or {}
    if isinstance(m.get("charla"), list):
        m["charla"] = m["charla"][-16:]
    e = est.get("estudio") or {}
    if isinstance(e.get("lecciones"), list):
        e["lecciones"] = e["lecciones"][-5:]
    if isinstance(e.get("tarjetas"), list):
        e["tarjetas"] = e["tarjetas"][-150:]
    if isinstance(e.get("laboratorio"), list):
        e["laboratorio"] = e["laboratorio"][-3:]
    n = est.get("noticias") or {}
    if isinstance(n.get("items"), list):
        n["items"] = n["items"][:80]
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
    if propuesta.get("tipo") == "mejorar_web" and propuesta.get("repo") and permiso(propuesta["repo"], "cambios_grandes"):
        enviar(f"🤖 {propuesta['repo']}: su ficha me permite hacerlo sin preguntar, así que lo hago.\n\n"
               f"{propuesta.get('resumen', '')}")
        poner_en_cola(ejecutar_aprobada, (pid, propuesta, est), 0, PRIORIDAD["aprobada"])
        return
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


# ================================================================ MASTER CONTROL: NEGOCIOS Y FICHAS
# Cada negocio guarda su ficha en SU repositorio (yarvis/negocio.json): identidad, productos,
# precios, enlaces de pago, idiomas, países y permisos. Su memoria privada va aparte en
# memoria-yarvis/negocios/<repo>.json. Así ningún negocio se mezcla con otro.
FICHA_RUTA = "yarvis/negocio.json"
_FICHAS = {}
TIPOS_NEGOCIO = ("suscripcion", "tienda", "afiliacion", "contenido", "servicio", "otro")
AUTONOMIA_BASE = {"mejora_diaria": True, "arreglos_automaticos": True,
                  "cambios_grandes": "pedir_permiso", "publicar_redes": "pedir_permiso"}


def ficha(nombre, fresca=False):
    """La ficha de un negocio (None si aún no tiene)."""
    nombre = nombre.split("/")[-1]
    c = _FICHAS.get(nombre)
    if c and not fresca and time.time() - c[0] < 1800:
        return c[1]
    txt, _ = leer(repo_completo(nombre), FICHA_RUTA)
    f = None
    if txt:
        try:
            f = json.loads(txt)
        except Exception:
            f = None
    _FICHAS[nombre] = (time.time(), f)
    return f


def permiso(nombre, accion):
    """Lo que la ficha del negocio permite hacer a Yarvis sin preguntar."""
    f = ficha(nombre) or {}
    valor = (f.get("autonomia") or {}).get(accion, AUTONOMIA_BASE.get(accion, "pedir_permiso"))
    return valor is True or valor == "si"


def enlaces_pago_de(html):
    return sorted(set(u for u in re.findall(r"""https?://[^\s"'<>)]+""", html or "")
                      if any(k in u.lower() for k in ("buy.stripe.com", "checkout.stripe.com", "paypal.com",
                                                      "/checkout", "pay.", "gumroad.com", "lemonsqueezy"))))


def borrador_ficha(web):
    """Crea la ficha de un negocio leyendo su web (luego el dueño puede corregirla)."""
    repo = repo_completo(web["repo"])
    archivo = archivo_principal(repo) or "index.html"
    html, _ = leer(repo, archivo)
    html = html or ""
    pagos = enlaces_pago_de(html)
    pedido = f"""Analiza esta web de Community16 LLC y rellena su ficha de negocio con lo que VEAS en ella.
No inventes nada: si un dato no aparece, déjalo vacío ("" o []).
Web: {web['repo']} ({web.get('descripcion', '')}) {web['url']}
Enlaces de pago encontrados: {pagos}
=====
{html[:60000]}
=====
Devuelve SOLO un JSON con:
"nombre" (nombre comercial), "marca" {{"nombre","logo" (ruta o url del logo si aparece),"colores" (lista de colores hex principales)}},
"tipo" (uno de {list(TIPOS_NEGOCIO)}), "descripcion" (1 frase: qué vende y a quién),
"productos" (lista de {{"nombre","precio" (número o null),"moneda","periodo" ("mes","año","pago_unico" o ""),"enlace_pago"}}),
"idiomas" (lista de códigos), "paises" (lista de países objetivo), "publico" (a quién va dirigido),
"llamada_a_la_accion" (el botón principal que lleva a comprar o suscribirse, o "" si no hay)."""
    datos = a_json(gemini(pedido, solo_json=True))
    if isinstance(datos, list):
        datos = datos[0] if datos else {}
    tipo = datos.get("tipo") if datos.get("tipo") in TIPOS_NEGOCIO else "otro"
    wf = [a.split("/")[-1] for a in lista_archivos(repo) if a.startswith(".github/workflows/")]
    return {
        "version": 1, "repo": web["repo"], "url": web["url"],
        "nombre": datos.get("nombre") or web["repo"], "marca": datos.get("marca") or {},
        "tipo": tipo, "descripcion": datos.get("descripcion", ""),
        "productos": datos.get("productos") or [], "enlaces_pago": pagos,
        "idiomas": datos.get("idiomas") or [], "paises": datos.get("paises") or [],
        "publico": datos.get("publico", ""), "llamada_a_la_accion": datos.get("llamada_a_la_accion", ""),
        "objetivo_mensual_eur": None,
        "stripe": {"productos": [], "palabras": [web["repo"].lower()]},
        "autonomia": dict(AUTONOMIA_BASE),
        "motores_propios": wf,
        "creada": hoy(), "revisada_por_dueno": False,
    }


def revisar_fichas(est, cuantas=2):
    """Cada hora crea la ficha de 2 negocios que aún no tengan (para no gastar de golpe la IA gratis)."""
    hechas = []
    for w in mis_webs():
        if len(hechas) >= cuantas:
            break
        if ficha(w["repo"]) is not None:
            continue
        f = borrador_ficha(w)
        escribir(repo_completo(w["repo"]), FICHA_RUTA, json.dumps(f, ensure_ascii=False, indent=2),
                 "Yarvis: ficha del negocio")
        _FICHAS[w["repo"]] = (time.time(), f)
        hechas.append(f)
    m = est.setdefault("master", {})
    faltan = [w["repo"] for w in mis_webs() if ficha(w["repo"]) is None]
    m["fichas_faltan"] = len(faltan)
    if hechas:
        m["fichas_hechas"] = m.get("fichas_hechas", 0) + len(hechas)
    if not faltan and not m.get("fichas_avisado"):
        m["fichas_avisado"] = True
        enviar("🗂️ Ya tienen ficha todos tus negocios. Escribe /negocios para verlos y "
               "/ficha nombre para ver o corregir uno.")
    return None


def ver_negocios():
    filas = []
    for w in mis_webs():
        f = ficha(w["repo"])
        if not f:
            filas.append(f"⏳ {w['repo']}: preparando su ficha")
            continue
        prods = f.get("productos") or []
        precio = next((f"{p.get('precio')} {p.get('moneda') or ''}/{p.get('periodo') or 'pago'}".strip()
                       for p in prods if p.get("precio")), "sin precio en la web")
        pago = "💳" if f.get("enlaces_pago") else "⚠️ sin botón de pago"
        filas.append(f"• {f.get('nombre') or w['repo']} [{f.get('tipo')}] {precio} {pago}")
    return "🗂️ TUS NEGOCIOS\n\n" + "\n".join(filas) + "\n\nPara ver uno entero: /ficha nombre"


def buscar_negocio(texto):
    t = (texto or "").lower().replace("-", " ").replace("_", " ").strip()
    if not t:
        return None
    for w in mis_webs():
        n = w["repo"].lower().replace("-", " ").replace("_", " ")
        if t in n or n in t:
            return w
    return None

# ================================================================ COORDINADOR DE DIRECTORES
# Cada negocio tiene su director (yarvis/director.py o el propio de DAZMOND) que cada pocas horas
# deja su informe en SU repositorio (yarvis/estado.json). Yarvis los lee todos, junta los avisos en
# un solo mensaje (solo lo nuevo o lo resuelto) y puede dejar órdenes en yarvis/ordenes.json.
# Los directores solo ejecutan solos «informe» y «auditoria»; todo lo demás espera tu permiso.
ESTADO_DIRECTOR = "yarvis/estado.json"
DIRECTORES_EXTRA = ("agente-tiendas",)   # proyectos con director pero sin web pública
ORDENES_DIRECTOR = "yarvis/ordenes.json"
RESULTADOS_DIRECTOR = "yarvis/resultados.json"
CANALES_EMPRESA = (("meta", "Meta"), ("tiktok", "TikTok"), ("youtube", "YouTube"),
                   ("pinterest", "Pinterest"), ("bing", "Bing"), ("amazon", "Amazon"))


def json_de_repo(repo, ruta):
    txt, _ = leer(repo_completo(repo), ruta)
    if not txt:
        return None
    try:
        return json.loads(txt)
    except Exception:
        return None


def horas_desde_iso(iso):
    try:
        return round((datetime.now(timezone.utc) - datetime.fromisoformat(str(iso).replace("Z", "+00:00")))
                     .total_seconds() / 3600, 1)
    except Exception:
        return None


def coordinar_directores(est):
    """Lee el informe de cada director y avisa solo de lo nuevo o lo resuelto."""
    co = est.setdefault("directores", {})
    previos = co.get("problemas", {})
    vistos_res = set(co.get("resultados_vistos", []))
    actuales, resumen, avisos, sin_director = {}, {}, [], []
    webs = list(mis_webs())
    nombres_webs = {w["repo"] for w in webs}
    webs += [{"repo": r} for r in DIRECTORES_EXTRA if r not in nombres_webs]  # motores sin web (Agente-Tiendas)
    for w in webs:
        repo = w["repo"]
        e = json_de_repo(repo, ESTADO_DIRECTOR)
        if not e:
            sin_director.append(repo)
            continue
        nombre = e.get("negocio") or repo
        horas = horas_desde_iso(e.get("actualizado"))
        probs = {p.get("codigo"): p.get("texto", "") for p in (e.get("problemas") or []) if p.get("codigo")}
        if horas is not None and horas > 26:
            probs["director_callado"] = f"Su director no informa desde hace {int(horas)} h"
        actuales[repo] = sorted(probs)
        for c, t in probs.items():
            if c not in previos.get(repo, []):
                avisos.append(f"⚠️ {nombre}: {t}")
        for c in previos.get(repo, []):
            if c not in probs:
                avisos.append(f"✅ {nombre}: resuelto ({c})")
        res = json_de_repo(repo, RESULTADOS_DIRECTOR) or {}
        for r in res.get("resultados", [])[-20:]:
            clave = f"{repo}:{r.get('id')}"
            if clave in vistos_res:
                continue
            vistos_res.add(clave)
            if r.get("estado") == "requiere_autorizacion":
                avisos.append(f"🔐 {nombre}: la orden «{r.get('accion')}» espera tu permiso")
        canales = e.get("canales") or {}
        resumen[repo] = {
            "nombre": nombre,
            "actualizado": e.get("actualizado"),
            "dominio": e.get("dominio"),
            "problemas": len(probs),
            "pendientes": [p.get("codigo") for p in (e.get("pendientes") or [])],
            "faltan_canales": [n for k, n in CANALES_EMPRESA if canales and not canales.get(k)],
        }
    co.update({"problemas": actuales, "resumen": resumen, "sin_director": sin_director,
               "resultados_vistos": sorted(vistos_res)[-800:], "revisado": time.time()})
    try:
        nuevo = json.dumps({"negocios": resumen, "sin_director": sin_director}, ensure_ascii=False,
                           indent=1, sort_keys=True)
        viejo, _ = leer(memoria(), "directores/estado-maestro.json")
        if (viejo or "") != nuevo:
            escribir(memoria(), "directores/estado-maestro.json", nuevo, "Estado maestro de los negocios")
    except Exception as ex:
        print("Estado maestro:", ex)
    if avisos:
        enviar("🧭 YARVIS · tus negocios\n\n" + "\n".join(avisos[:30])
               + ("\n…" if len(avisos) > 30 else "") + "\n\nResumen completo: /directores")


def ver_directores(est):
    co = est.get("directores", {})
    resumen = co.get("resumen", {})
    if not resumen:
        return "🧭 Todavía no he leído a los directores. Lo hago ahora; vuelve a escribir /directores en unos minutos."
    filas = []
    for repo, r in sorted(resumen.items(), key=lambda x: (-x[1]["problemas"], x[1]["nombre"])):
        ico = "✅" if not r["problemas"] else "⚠️"
        extra = []
        if r["problemas"]:
            extra.append(f"{r['problemas']} problema(s)")
        if not r.get("dominio"):
            extra.append("sin dominio")
        if r.get("faltan_canales"):
            extra.append("falta " + ", ".join(r["faltan_canales"]))
        filas.append(f"{ico} {r['nombre']}" + (": " + " · ".join(extra) if extra else ""))
    if co.get("sin_director"):
        filas.append("\n⏳ Aún sin director: " + ", ".join(co["sin_director"]))
    return ("🧭 TUS NEGOCIOS (según sus directores)\n\n" + "\n".join(filas)
            + "\n\nPara pedir algo a un director: /orden nombre informe")


def dar_orden(repo, accion, detalle=""):
    """Deja una orden en yarvis/ordenes.json del negocio. Su director decide si es segura."""
    actual = json_de_repo(repo, ORDENES_DIRECTOR) or {"negocio": repo, "ordenes": []}
    oid = uuid.uuid4().hex[:10]
    actual.setdefault("ordenes", []).append({"id": oid, "accion": accion, "detalle": (detalle or "")[:500],
                                              "fecha": ahora().isoformat(timespec="seconds"), "de": "YARVIS"})
    actual["ordenes"] = actual["ordenes"][-100:]
    escribir(repo_completo(repo), ORDENES_DIRECTOR, json.dumps(actual, ensure_ascii=False, indent=1),
             f"YARVIS: orden «{accion}»")
    return oid


def orden_a_directores(est, texto):
    partes = (texto or "").split(maxsplit=2)
    if len(partes) < 2:
        return "Escribe así: /orden nombre-del-negocio informe  (o /orden todos informe)"
    quien, accion = partes[0], partes[1].lower()
    detalle = partes[2] if len(partes) > 2 else ""
    if quien.lower() in ("todos", "todas"):
        repos = [w["repo"] for w in mis_webs() if json_de_repo(w["repo"], ESTADO_DIRECTOR)]
    else:
        w = buscar_negocio(quien)
        if not w:
            return "No encuentro ese negocio. Escribe /directores para ver los nombres."
        repos = [w["repo"]]
    hechos = []
    for repo in repos:
        try:
            dar_orden(repo, accion, detalle)
            hechos.append(repo)
        except Exception as ex:
            print("Orden:", repo, ex)
    segura = accion in ("informe", "auditoria")
    return (f"📨 Orden «{accion}» dejada a {len(hechos)} director(es)."
            + ("" if segura else "\n🔐 No es una orden segura: el director no hará nada sin tu permiso."))



# ================================================================ PRODUCTOS GANADORES (Agente-Tiendas)
# Agente-Tiendas (repo privado) deja cada día sus propuestas revisadas en ganadores/cola.json, separadas
# por tienda. Yarvis te manda cada una con el botón «🚫 No publicar» y apunta en ganadores/vetos.json
# cuándo te avisó y si la cancelaste. A las 2 h sin «🚫», Agente-Tiendas la da por aprobada para su tienda.
# Yarvis no cambia precios, no toca Stripe y no hace pedidos: solo avisa y guarda tu decisión.
GANADORES_REPO = "agente-tiendas"
GANADORES_COLA = "ganadores/cola.json"
GANADORES_VETOS = "ganadores/vetos.json"
GANADORES_POR_VUELTA = 10


def _dinero(n):
    try:
        return f"{float(n):.2f}".replace(".", ",") + " $"
    except Exception:
        return "?"


def texto_ganador(p):
    tipo = {"destacar": "Destacar en la tienda", "hueco": "Hueco: hay demanda y no tienes nada visible"}.get(
        p.get("tipo"), p.get("tipo", ""))
    filas = [f"🏆 PRODUCTO GANADOR · {p.get('tienda_nombre')}", f"📍 {p.get('seccion_nombre')} · {tipo}", "",
             "📈 Demanda real de hoy:"]
    for s in (p.get("demanda") or [])[:3]:
        d = s.get("detalle") or {}
        extra = ""
        if d.get("valoraciones"):
            extra = f" ({d['valoraciones']:,} valoraciones)".replace(",", ".")
        elif d.get("busquedas_aprox"):
            extra = f" ({d['busquedas_aprox']:,}+ búsquedas)".replace(",", ".")
        elif d.get("vendidos"):
            extra = f" ({d['vendidos']:,} vendidos)".replace(",", ".")
        filas.append(f"• {s.get('fuente')} · puesto {s.get('posicion')}: {str(s.get('titulo'))[:70]}{extra}")
    prods = p.get("productos") or []
    if prods:
        filas += ["", "🛒 Productos (beneficio neto tras envío, Stripe y 5 % de devoluciones):"]
        for x in prods:
            filas.append(f"• {x.get('nombre')} — {_dinero((x.get('precio') or {}).get('valor'))} · coste "
                         f"{_dinero((x.get('coste') or {}).get('valor'))} · envío {_dinero((x.get('envio') or {}).get('valor'))}"
                         f" → +{_dinero(x.get('margen_neto_usd'))} ({x.get('margen_neto_pct')} %)")
    else:
        filas += ["", str(p.get("accion") or "")]
    filas += ["", "✅ Ha pasado la revisión automática (datos reales con fuente, su tienda, sin marcas ajenas, beneficio mínimo).",
              "⏰ Si no pulsas «🚫 No publicar», en 2 horas queda aprobada para su tienda.",
              "No cambia precios, no toca Stripe y no hace pedidos."]
    return "\n".join(filas)


def avisar_ganadores(est):
    """Manda a Telegram las propuestas revisadas que aún no te había enseñado (máx. 10 por vuelta)."""
    repo = repo_completo(GANADORES_REPO)
    cola = json_de_repo(GANADORES_REPO, GANADORES_COLA) or {}
    vetos = json_de_repo(GANADORES_REPO, GANADORES_VETOS) or {}
    av = vetos.setdefault("avisadas", {})
    vetos.setdefault("canceladas", {})
    nuevas = [p for p in cola.get("propuestas", []) if p.get("estado") == "revisada" and p.get("id")
              and p["id"] not in av][:GANADORES_POR_VUELTA]
    enviadas = 0
    for p in nuevas:
        r = tg("sendMessage", {"chat_id": TG_CHAT, "text": texto_ganador(p)[:3900], "disable_web_page_preview": True,
                               "reply_markup": {"inline_keyboard": [fila(("🚫 No publicar", "gv:" + p["id"]))]}})
        if r.get("ok"):
            av[p["id"]] = time.time()
            enviadas += 1
        time.sleep(1.2)
    if enviadas:
        vetos["actualizado"] = ahora().isoformat(timespec="seconds")
        escribir(repo, GANADORES_VETOS, json.dumps(vetos, ensure_ascii=False, indent=1),
                 f"YARVIS: {enviadas} aviso(s) de productos ganadores")
    est.setdefault("ganadores", {})["revisado"] = time.time()
    return enviadas


def vetar_ganador(pid):
    """Botón «🚫 No publicar» de una propuesta de producto ganador."""
    vetos = json_de_repo(GANADORES_REPO, GANADORES_VETOS) or {}
    vetos.setdefault("avisadas", {})
    can = vetos.setdefault("canceladas", {})
    if pid not in can:
        can[pid] = time.time()
        vetos["actualizado"] = ahora().isoformat(timespec="seconds")
        escribir(repo_completo(GANADORES_REPO), GANADORES_VETOS, json.dumps(vetos, ensure_ascii=False, indent=1),
                 f"YARVIS: «No publicar» en {pid}")
    return "🚫 Cancelada. Esta propuesta no pasará a la tienda."


def ver_ganadores():
    cola = json_de_repo(GANADORES_REPO, GANADORES_COLA) or {}
    ps = cola.get("propuestas", [])
    if not ps:
        return "🏆 Agente-Tiendas aún no ha preparado propuestas de productos ganadores."
    cuenta = {}
    for p in ps:
        k = (p.get("tienda_nombre") or p.get("tienda"), p.get("estado"))
        cuenta[k] = cuenta.get(k, 0) + 1
    tiendas = sorted({k[0] for k in cuenta})
    filas = [f"• {t}: " + ", ".join(f"{cuenta[(t, e)]} {e}" for e in ("revisada", "aprobada", "cancelada", "parada")
                                    if cuenta.get((t, e))) for t in tiendas]
    return "🏆 PRODUCTOS GANADORES (Agente-Tiendas)\n\n" + "\n".join(filas)


def ver_ficha(texto):
    w = buscar_negocio(texto)
    if not w:
        return "No encuentro ese negocio. Escribe /negocios para ver los nombres."
    f = ficha(w["repo"], fresca=True)
    if not f:
        return f"La ficha de {w['repo']} se está preparando. En menos de una hora está lista."
    prods = "\n".join(f"   – {p.get('nombre')}: {p.get('precio')} {p.get('moneda') or ''} {p.get('periodo') or ''}".rstrip()
                      for p in f.get("productos") or []) or "   (no he visto productos con precio)"
    au = f.get("autonomia") or {}
    return (f"🗂️ {f.get('nombre')}  ({f.get('tipo')})\n{f.get('descripcion', '')}\n\n"
            f"🛒 Productos:\n{prods}\n💳 Enlaces de pago: {len(f.get('enlaces_pago') or [])}\n"
            f"🌍 Idiomas: {', '.join(f.get('idiomas') or []) or '-'} · Países: {', '.join(f.get('paises') or []) or '-'}\n"
            f"🎯 Objetivo al mes: {f.get('objetivo_mensual_eur') or 'sin poner'}\n"
            f"🔐 Puedo solo: mejora diaria {'sí' if au.get('mejora_diaria') else 'no'}, "
            f"arreglos {'sí' if au.get('arreglos_automaticos') else 'no'}; cambios grandes y redes: te pregunto.\n"
            f"⚙️ Sus motores propios: {', '.join(f.get('motores_propios') or []) or 'ninguno'}\n\n"
            "Para cambiar algo, dímelo normal: «en la ficha de X pon objetivo 500 euros» o «no toques X sin preguntarme».")


def cambiar_ficha(est, texto):
    """Cambia la ficha de un negocio a partir de lo que dice el dueño."""
    nombres = [w["repo"] for w in mis_webs()]
    pedido = f"""El dueño quiere cambiar la ficha de uno de sus negocios. Negocios: {nombres}
Mensaje: {texto}
Devuelve SOLO un JSON con: "repo" (uno de la lista), "cambios" (objeto con solo los campos a cambiar,
usando estos nombres: nombre, tipo, descripcion, productos, idiomas, paises, publico, objetivo_mensual_eur,
autonomia {{mejora_diaria true/false, arreglos_automaticos true/false}}, stripe {{palabras: [...]}})"""
    r = a_json(gemini(pedido, solo_json=True))
    repo = r.get("repo")
    if repo not in nombres or not isinstance(r.get("cambios"), dict):
        return "No he entendido qué negocio o qué cambio. Dímelo así: «en la ficha de NOMBRE cambia ...»."
    f = ficha(repo, fresca=True) or borrador_ficha(next(w for w in mis_webs() if w["repo"] == repo))
    for k, v in r["cambios"].items():
        if k in ("autonomia", "stripe") and isinstance(v, dict):
            f.setdefault(k, {}).update(v)
        elif k in ("nombre", "tipo", "descripcion", "productos", "idiomas", "paises", "publico", "objetivo_mensual_eur"):
            f[k] = v
    f["revisada_por_dueno"] = True
    escribir(repo_completo(repo), FICHA_RUTA, json.dumps(f, ensure_ascii=False, indent=2), "Yarvis: ficha corregida por el dueño")
    _FICHAS[repo] = (time.time(), f)
    return "✅ Ficha actualizada.\n\n" + ver_ficha(repo)


# ================================================================ REVENUE INTELLIGENCE + SUSCRIPCIONES
# Lee Stripe (solo lectura) y reparte cada cobro y cada suscripción a SU negocio:
#  1) por el enlace de pago de la ficha (buy.stripe.com/...) → producto de Stripe;
#  2) por el producto de la suscripción;  3) por palabras de la ficha en la descripción.
def stripe_get(ruta, faltan):
    s, d = http("GET", "https://api.stripe.com/v1/" + ruta, None, {"Authorization": "Bearer " + STRIPE_KEY})
    if s in (401, 403):
        faltan.add(ruta.split("?")[0].split("/")[0])
        return None
    return d if s == 200 else None


def stripe_todo(ruta, faltan, maximo=1000):
    datos, despues = [], None
    while len(datos) < maximo:
        sep = "&" if "?" in ruta else "?"
        d = stripe_get(ruta + f"{sep}limit=100" + (f"&starting_after={despues}" if despues else ""), faltan)
        if not d:
            break
        datos += d.get("data", [])
        if not d.get("has_more") or not d.get("data"):
            break
        despues = d["data"][-1]["id"]
    return datos


def mensual(precio):
    """Cuánto aporta al mes una suscripción (normaliza semanas y años)."""
    if not precio:
        return 0.0
    rec = precio.get("recurring") or {}
    imp = (precio.get("unit_amount") or 0) / 100.0
    n = rec.get("interval_count") or 1
    return {"day": imp * 30 / n, "week": imp * 4.33 / n, "month": imp / n, "year": imp / 12 / n}.get(rec.get("interval"), 0.0)


def mapa_negocios_stripe(faltan):
    """Producto de Stripe → negocio, usando los enlaces de pago de cada ficha."""
    url_a_repo = {}
    palabras = {}
    for w in mis_webs():
        f = ficha(w["repo"]) or {}
        for u in f.get("enlaces_pago") or []:
            url_a_repo[u.split("?")[0].rstrip("/")] = w["repo"]
        for p in f.get("productos") or []:
            if p.get("enlace_pago"):
                url_a_repo[str(p["enlace_pago"]).split("?")[0].rstrip("/")] = w["repo"]
        pal = set((f.get("stripe") or {}).get("palabras") or []) | {w["repo"].lower()}
        if f.get("nombre"):
            pal.add(str(f["nombre"]).lower())
        palabras[w["repo"]] = [x.lower() for x in pal if x and len(x) > 3]
    producto_a_repo, link_a_repo = {}, {}
    for link in stripe_todo("payment_links", faltan, 300):
        repo = url_a_repo.get((link.get("url") or "").rstrip("/"))
        if not repo:
            continue
        link_a_repo[link["id"]] = repo
        d = stripe_get(f"payment_links/{link['id']}/line_items?limit=20", faltan) or {}
        for li in d.get("data", []):
            prod = (li.get("price") or {}).get("product")
            if prod:
                producto_a_repo[prod] = repo
    for w in mis_webs():
        for prod in ((ficha(w["repo"]) or {}).get("stripe") or {}).get("productos") or []:
            producto_a_repo[prod] = w["repo"]
    return producto_a_repo, link_a_repo, palabras


def por_palabras(texto, palabras):
    t = (texto or "").lower()
    for repo, pals in palabras.items():
        if any(p in t for p in pals):
            return repo
    return None


def analizar_ingresos(est):
    """Ventas, suscripciones, altas, bajas e ingresos mensuales de CADA negocio por separado."""
    if not STRIPE_KEY:
        return "💳 Para ver las ventas de cada negocio necesito tu llave de Stripe de solo lectura."
    faltan = set()
    prod_repo, link_repo, palabras = mapa_negocios_stripe(faltan)
    pi_repo = {}
    for ses in stripe_todo("checkout/sessions?status=complete", faltan, 1000):
        repo = link_repo.get(ses.get("payment_link") or "")
        if repo and ses.get("payment_intent"):
            pi_repo[ses["payment_intent"]] = repo
        if repo and ses.get("subscription"):
            pi_repo[ses["subscription"]] = repo
    ahora_s, mes = time.time(), hoy()[:7]
    N = {}

    def neg(repo):
        return N.setdefault(repo or "sin_asignar", {"ventas_total": 0.0, "ventas_30d": 0.0, "ventas_14d": 0.0,
                                                    "ventas_mes": 0.0, "cobros": 0, "clientes": set(),
                                                    "por_mes": {}, "subs_activas": 0, "mrr": 0.0,
                                                    "altas_30d": 0, "bajas_30d": 0, "ultima_venta": None})
    sub_repo = {}
    for sb in stripe_todo("subscriptions?status=all", faltan, 1000):
        items = (sb.get("items") or {}).get("data") or []
        repo = pi_repo.get(sb["id"]) or next((prod_repo.get((it.get("price") or {}).get("product")) for it in items
                                               if prod_repo.get((it.get("price") or {}).get("product"))), None) \
            or por_palabras(json.dumps(sb.get("metadata") or {}) + (sb.get("description") or ""), palabras)
        sub_repo[sb["id"]] = repo
        n = neg(repo)
        if sb.get("status") in ("active", "trialing", "past_due"):
            n["subs_activas"] += 1
            n["mrr"] += sum(mensual(it.get("price")) * (it.get("quantity") or 1) for it in items)
        if sb.get("created", 0) > ahora_s - 30 * 86400:
            n["altas_30d"] += 1
        if (sb.get("canceled_at") or 0) > ahora_s - 30 * 86400:
            n["bajas_30d"] += 1
    for c in stripe_todo("charges", faltan, 2000):
        if not (c.get("paid") and c.get("status") == "succeeded"):
            continue
        repo = pi_repo.get(c.get("payment_intent") or "") or \
            por_palabras(" ".join([c.get("description") or "", json.dumps(c.get("metadata") or {}),
                                   c.get("statement_descriptor") or "", c.get("calculated_statement_descriptor") or ""]), palabras)
        n = neg(repo)
        neto = (c.get("amount", 0) - c.get("amount_refunded", 0)) / 100.0
        t = c.get("created", 0)
        m = datetime.fromtimestamp(t, ZONA).strftime("%Y-%m")
        n["ventas_total"] += neto
        n["cobros"] += 1
        n["por_mes"][m] = round(n["por_mes"].get(m, 0) + neto, 2)
        if m == mes:
            n["ventas_mes"] += neto
        if t > ahora_s - 30 * 86400:
            n["ventas_30d"] += neto
        if t > ahora_s - 14 * 86400:
            n["ventas_14d"] += neto
        quien = (c.get("billing_details") or {}).get("email") or c.get("customer")
        if quien:
            n["clientes"].add(quien)
        if not n["ultima_venta"] or t > n["ultima_venta"]:
            n["ultima_venta"] = t
    visitas = (est.get("informe") or {}).get("por_web") or {}
    res = {}
    for repo, n in N.items():
        v = (visitas.get(repo) or {}).get("visitas")
        bajas, activas = n["bajas_30d"], n["subs_activas"]
        res[repo] = {
            "ventas_total": round(n["ventas_total"], 2), "ventas_30d": round(n["ventas_30d"], 2),
            "ventas_mes": round(n["ventas_mes"], 2), "cobros": n["cobros"], "clientes": len(n["clientes"]),
            "por_mes": dict(sorted(n["por_mes"].items())[-12:]), "subs_activas": activas,
            "mrr": round(n["mrr"], 2), "altas_30d": n["altas_30d"], "bajas_30d": bajas,
            "bajas_pct": round(100 * bajas / (activas + bajas), 1) if activas + bajas else 0,
            "ticket_medio": round(n["ventas_total"] / n["cobros"], 2) if n["cobros"] else 0,
            "visitas_14d": v, "ventas_14d": round(n["ventas_14d"], 2),
            "ultima_venta": datetime.fromtimestamp(n["ultima_venta"], ZONA).strftime("%Y-%m-%d") if n["ultima_venta"] else None,
        }
    est["revenue"] = {"fecha": ahora().isoformat()[:16], "negocios": res, "faltan_permisos": sorted(faltan),
                      "mapa": {k: v for k, v in list(prod_repo.items())[:200]},
                      "subs_vistas": est.get("revenue", {}).get("subs_vistas", [])}
    return None


def ver_ventas(est, texto=""):
    if not STRIPE_KEY:
        return "💳 Para ver las ventas necesito tu llave de Stripe de solo lectura."
    analizar_ingresos(est)
    rv = est.get("revenue") or {}
    neg = rv.get("negocios") or {}
    w = buscar_negocio(texto) if texto.strip() else None
    aviso = ""
    if rv.get("faltan_permisos"):
        aviso = ("\n\n🔐 Mi llave de Stripe aún no me deja ver: " + ", ".join(rv["faltan_permisos"]) +
                 ". Con una llave de solo lectura que incluya eso, lo veré todo.")
    if w:
        n = neg.get(w["repo"])
        if not n:
            return f"💳 {w['repo']}: aún no he encontrado ventas suyas en Stripe." + aviso
        conv = f"{100 * n['cobros'] / n['visitas_14d']:.2f} %" if n.get("visitas_14d") else "sin datos de visitas"
        return (f"💳 {w['repo']}\n\n💰 Total vendido: {euros(n['ventas_total'])} en {n['cobros']} cobros\n"
                f"📅 Este mes: {euros(n['ventas_mes'])} · últimos 30 días: {euros(n['ventas_30d'])}\n"
                f"🔁 Suscripciones activas: {n['subs_activas']} · ingresos fijos al mes: {euros(n['mrr'])}\n"
                f"➕ Altas 30 días: {n['altas_30d']} · ➖ bajas: {n['bajas_30d']} ({n['bajas_pct']} %)\n"
                f"🧾 Ticket medio: {euros(n['ticket_medio'])} · clientes: {n['clientes']}\n"
                f"👀 Visitas 14 días: {n.get('visitas_14d') or '-'} · conversión aproximada: {conv}\n"
                f"🕒 Última venta: {n.get('ultima_venta') or 'ninguna'}" + aviso)
    filas = sorted(neg.items(), key=lambda kv: -kv[1]["ventas_total"])
    total_mrr = sum(n["mrr"] for _, n in filas)
    cuerpo = "\n".join(f"• {r if r != 'sin_asignar' else '❔ sin asignar'}: {euros(n['ventas_total'])} total · "
                       f"{euros(n['ventas_30d'])} en 30 días · {n['subs_activas']} suscr." for r, n in filas) or "Aún no hay ventas."
    return (f"💳 VENTAS POR NEGOCIO\n\n{cuerpo}\n\n🔁 Ingresos fijos al mes (todas las suscripciones): {euros(total_mrr)}\n"
            "Para ver uno: /ventas nombre" + aviso)


def vigilar_suscripciones(est):
    """Te avisa al momento de cada suscripción nueva y de cada baja, diciendo de qué negocio es."""
    rv = est.setdefault("revenue", {})
    if not STRIPE_KEY or time.time() - rv.get("subs_mirado", 0) < 900:
        return
    rv["subs_mirado"] = time.time()
    faltan = set()
    d = stripe_get("subscriptions?status=all&limit=20", faltan)
    if not d:
        return
    vistas = set(rv.get("subs_vistas", []))
    primera = not vistas
    mapa = rv.get("mapa", {})
    for sb in d.get("data", []):
        items = (sb.get("items") or {}).get("data") or []
        prod = next(((it.get("price") or {}).get("product") for it in items), None)
        repo = mapa.get(prod) or "uno de tus negocios"
        mrr = sum(mensual(it.get("price")) for it in items)
        if sb["id"] not in vistas:
            vistas.add(sb["id"])
            if not primera:
                enviar(f"🎉 ¡NUEVA SUSCRIPCIÓN! {repo}\n💶 {euros(mrr)} al mes")
        baja = f"baja:{sb['id']}"
        if sb.get("canceled_at") and baja not in vistas:
            vistas.add(baja)
            if not primera and sb["canceled_at"] > time.time() - 86400:
                enviar(f"👋 Baja de una suscripción en {repo} (−{euros(mrr)} al mes). "
                       "Si quieres, te propongo cómo recuperarla: escribe /comercial " + str(repo))
    rv["subs_vistas"] = list(vistas)[-400:]


def revision_comercial(est, texto=""):
    """Una vez por semana (o cuando lo pidas): qué frena las ventas de cada negocio y qué hacer en ESA web."""
    analizar_ingresos(est)
    neg = (est.get("revenue") or {}).get("negocios") or {}
    visitas = (est.get("informe") or {}).get("por_web") or {}
    w1 = buscar_negocio(texto) if texto.strip() else None
    webs = [w1] if w1 else mis_webs()
    hechos = 0
    for w in webs:
        f = ficha(w["repo"])
        if not f:
            continue
        repo = repo_completo(w["repo"])
        html, _ = leer(repo, archivo_principal(repo) or "index.html")
        n = neg.get(w["repo"], {})
        pedido = f"""{REGLAS}
Eres el director comercial de Community16 LLC. Analiza SOLO este negocio, sin mezclarlo con otros.
Ficha: {json.dumps(f, ensure_ascii=False)[:4000]}
Ventas y suscripciones (Stripe): {json.dumps(n, ensure_ascii=False)}
Visitas últimos 14 días: {(visitas.get(w['repo']) or {}).get('visitas', 'sin datos')}
Página principal (resumen):
=====
{(html or '')[:15000]}
=====
Diagnostica por qué no vende más. Devuelve SOLO un JSON con:
"problema" (uno de: trafico, oferta, precio, confianza, boton_pago, producto, seguimiento),
"diagnostico" (2 frases sencillas en español),
"acciones" (lista de 3 acciones concretas para ESTA web, ordenadas por impacto),
"mejora_web" {{"resumen": "1 frase", "instrucciones": "cambio exacto en la web para vender más, sin tocar precios ni enlaces de pago"}}."""
        try:
            r = a_json(gemini(pedido, solo_json=True))
        except Ocupado:
            raise
        except Exception as e:
            registrar_error(est, f"Revisión comercial {w['repo']}: {e}")
            continue
        if isinstance(r, list):
            r = r[0] if r else {}
        est.setdefault("comercial", {})[w["repo"]] = {"fecha": hoy(), "problema": r.get("problema"),
                                                      "diagnostico": r.get("diagnostico", "")[:300],
                                                      "acciones": (r.get("acciones") or [])[:3]}
        acciones = "\n".join(f"{i + 1}. {a}" for i, a in enumerate((r.get("acciones") or [])[:3]))
        enviar(f"📊 REVISIÓN COMERCIAL · {w['repo']}\n\n💰 30 días: {euros(n.get('ventas_30d', 0))} · "
               f"suscripciones: {n.get('subs_activas', 0)} · ingresos fijos/mes: {euros(n.get('mrr', 0))}\n"
               f"🩺 {r.get('diagnostico', '')}\n\n🎯 Qué haría:\n{acciones}")
        mw = r.get("mejora_web") or {}
        if mw.get("instrucciones"):
            pedir_permiso(est, {"tipo": "mejorar_web", "repo": w["repo"], "resumen": f"[{w['repo']}] {mw.get('resumen', '')}",
                                "instrucciones": mw["instrucciones"]})
        hechos += 1
    return None if hechos else "📊 Aún no hay negocios con ficha para revisar. En unas horas estarán listas."


# ================================================================ DATA & QUALITY INTELLIGENCE
def pagina(url, espera=25):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Yarvis"})
        with urllib.request.urlopen(req, timeout=espera) as r:
            return r.status, r.read(600000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""


def revisar_calidad(nombre):
    """Revisión sin IA de una web: abre, Google, móvil, ancho completo, legal, pagos, enlaces e imágenes."""
    w = next((x for x in mis_webs() if x["repo"] == nombre), None)
    if not w:
        return None
    repo = repo_completo(nombre)
    st, html = pagina(w["url"])
    f = ficha(nombre) or {}
    archivos = set(lista_archivos(repo))
    fallos = []
    if st >= 400 or st == 0:
        fallos.append("la web no abre")
    h = html.lower()
    if html:
        if "<title" not in h or re.search(r"<title>\s*</title>", h):
            fallos.append("sin título para Google")
        if 'name="description"' not in h and "name='description'" not in h:
            fallos.append("sin descripción para Google")
        if 'name="viewport"' not in h:
            fallos.append("no está preparada para móvil")
        if "<html" in h and "lang=" not in h.split(">", 1)[0] + h[:400]:
            fallos.append("no indica el idioma")
        if not re.search(r"(aviso[-_ ]legal|legal|privacidad|privacy|terms)", h):
            fallos.append("no enlaza aviso legal y privacidad")
        anchos = [int(x) for x in re.findall(r"(?:body|main|\.container|\.wrap|#app)[^{]*\{[^}]*max-width\s*:\s*(\d{3,4})px", h)]
        if anchos and min(anchos) < 1100:
            fallos.append(f"no ocupa todo el ancho (limitada a {min(anchos)} px)")
        sin_alt = len(re.findall(r"<img(?![^>]*\balt=)[^>]*>", h))
        if sin_alt:
            fallos.append(f"{sin_alt} imagen(es) sin texto alternativo")
        rotos = []
        for ref in sorted(set(re.findall(r"""(?:href|src)=["']([^"'#?:]+\.(?:html|css|js|png|jpg|jpeg|webp|svg))["']""", html)))[:80]:
            ruta = ref.lstrip("./").lstrip("/")
            if ruta and ruta not in archivos and not ruta.startswith(nombre + "/"):
                rotos.append(ruta)
        if rotos:
            fallos.append(f"{len(rotos)} enlace(s) a archivos que no existen ({', '.join(rotos[:3])})")
    if f.get("tipo") in ("suscripcion", "tienda") and not f.get("enlaces_pago"):
        fallos.append("es de venta pero no tiene botón de pago")
    for u in (f.get("enlaces_pago") or [])[:6]:
        if not web_viva(u):
            fallos.append(f"enlace de pago que no abre: {u[:60]}")
    nota = max(0, 100 - 12 * len(fallos))
    return {"fecha": hoy(), "nota": nota, "fallos": fallos}


def calidad_diaria(est, cuantas=4):
    """Cada día revisa 4 webs (por turnos) y te avisa solo si algo está mal."""
    webs = mis_webs()
    if not webs:
        return None
    c = est.setdefault("calidad", {})
    turno = c.get("_turno", 0)
    for i in range(min(cuantas, len(webs))):
        w = webs[(turno + i) % len(webs)]
        r = revisar_calidad(w["repo"])
        if not r:
            continue
        antes = set((c.get(w["repo"]) or {}).get("fallos", []))
        c[w["repo"]] = r
        nuevos = [x for x in r["fallos"] if x not in antes]
        if nuevos:
            enviar(f"🔍 CALIDAD · {w['repo']} ({r['nota']}/100)\n" + "\n".join(f"• {x}" for x in r["fallos"]) +
                   "\n\nLo más importante lo corrige la mejora diaria; si quieres que lo arregle ya, dímelo.")
    c["_turno"] = (turno + cuantas) % len(webs)
    return None


def ver_calidad(est, texto=""):
    w = buscar_negocio(texto) if texto.strip() else None
    if w:
        r = revisar_calidad(w["repo"])
        est.setdefault("calidad", {})[w["repo"]] = r
        return (f"🔍 CALIDAD · {w['repo']}: {r['nota']}/100\n" +
                ("\n".join(f"• {x}" for x in r["fallos"]) or "✅ Todo correcto"))
    c = {k: v for k, v in est.get("calidad", {}).items() if not k.startswith("_")}
    if not c:
        return "🔍 Aún no he revisado ninguna web. Empiezo hoy; o escribe /calidad nombre."
    filas = sorted(c.items(), key=lambda kv: kv[1].get("nota", 0))
    return "🔍 CALIDAD DE TUS WEBS\n\n" + "\n".join(f"• {r}: {v.get('nota')}/100" + (f" – {v['fallos'][0]}" if v.get("fallos") else "")
                                                for r, v in filas) + "\n\nPara ver una: /calidad nombre"


# ================================================================ GLOBAL GROWTH
def plan_crecimiento(est, texto=""):
    """Busca en internet oportunidades reales de crecimiento para UN negocio (países, idiomas, búsquedas, canales gratis)."""
    w = buscar_negocio(texto) if texto.strip() else None
    if not w:
        neg = (est.get("revenue") or {}).get("negocios") or {}
        vis = (est.get("informe") or {}).get("por_web") or {}
        candidatos = sorted(mis_webs(), key=lambda x: -((vis.get(x["repo"]) or {}).get("visitas") or 0)
                            - 50 * ((neg.get(x["repo"]) or {}).get("ventas_30d") or 0))
        hechos = est.setdefault("crecimiento", {})
        w = next((x for x in candidatos if hechos.get(x["repo"], {}).get("fecha", "") < hoy()[:7]), None)
        if not w:
            return None
    f = ficha(w["repo"]) or {"nombre": w["repo"]}
    pedido = f"""{REGLAS}
Eres el director de crecimiento internacional de Community16 LLC. Investiga en internet (datos actuales)
oportunidades GRATUITAS para que crezca SOLO este negocio: {json.dumps(f, ensure_ascii=False)[:3000]}
Responde en español sencillo, máximo 12 líneas:
1) 2 países o idiomas donde tendría más demanda y por qué (con dato real).
2) 5 búsquedas de Google con demanda que su web debería responder.
3) 3 canales gratis concretos (comunidades, foros, directorios, redes) donde está su cliente.
4) La acción de esta semana con más impacto."""
    r = gemini(pedido, herramientas=[{"google_search": {}}])
    est.setdefault("crecimiento", {})[w["repo"]] = {"fecha": hoy(), "plan": r[:1500]}
    return f"🌍 CRECIMIENTO · {w['repo']}\n\n{r}"


# ================================================================ CONTINUOUS IMPROVEMENT
def anotar_experimento(est, repo, que):
    """Apunta cada mejora con las cifras de antes, para medir en 14 días si sirvió."""
    nombre = repo.split("/")[-1]
    vis = ((est.get("informe") or {}).get("por_web") or {}).get(nombre) or {}
    neg = ((est.get("revenue") or {}).get("negocios") or {}).get(nombre) or {}
    est.setdefault("experimentos", []).append({"fecha": hoy(), "repo": nombre, "que": str(que)[:160],
                                               "visitas_antes": vis.get("visitas"), "ventas_antes": neg.get("ventas_14d")})
    est["experimentos"] = est["experimentos"][-200:]


def evaluar_experimentos(est):
    """A los 14 días compara visitas y ventas con las de antes y aprende qué funciona en cada negocio."""
    limite = (ahora() - timedelta(days=14)).strftime("%Y-%m-%d")
    vis = (est.get("informe") or {}).get("por_web") or {}
    neg = (est.get("revenue") or {}).get("negocios") or {}
    buenos = []
    for x in est.get("experimentos", []):
        if x.get("resultado") or x["fecha"] > limite:
            continue
        v_d = (vis.get(x["repo"]) or {}).get("visitas")
        s_d = (neg.get(x["repo"]) or {}).get("ventas_14d")
        dv = (v_d - x["visitas_antes"]) if isinstance(v_d, (int, float)) and isinstance(x.get("visitas_antes"), (int, float)) else None
        ds = (s_d - x["ventas_antes"]) if isinstance(s_d, (int, float)) and isinstance(x.get("ventas_antes"), (int, float)) else None
        x["visitas_despues"], x["ventas_despues"] = v_d, s_d
        if (ds or 0) > 0 or (dv is not None and x["visitas_antes"] and dv > 0.15 * x["visitas_antes"]):
            x["resultado"] = "funcionó"
            buenos.append(x)
        elif (ds or 0) < 0 or (dv is not None and x["visitas_antes"] and dv < -0.15 * x["visitas_antes"]):
            x["resultado"] = "empeoró"
        else:
            x["resultado"] = "sin cambios"
    if buenos:
        enviar("🧪 MEJORAS QUE HAN FUNCIONADO\n\n" + "\n".join(
            f"• {x['repo']}: {x['que']} (visitas {x.get('visitas_antes')}→{x.get('visitas_despues')}, "
            f"ventas {euros(x.get('ventas_antes') or 0)}→{euros(x.get('ventas_despues') or 0)})" for x in buenos) +
            "\n\nLas tendré en cuenta para las próximas mejoras de cada web.")
    return None


def aprendido_de(est, repo):
    ex = [x for x in est.get("experimentos", []) if x["repo"] == repo.split("/")[-1] and x.get("resultado")]
    return "\n".join(f"- {x['que']}: {x['resultado']}" for x in ex[-12:]) or "(aún sin resultados medidos)"


def ver_aprendido(est):
    ex = [x for x in est.get("experimentos", []) if x.get("resultado")]
    pend = len([x for x in est.get("experimentos", []) if not x.get("resultado")])
    if not ex:
        return f"🧪 Aún no hay mejoras con resultado (tardan 14 días en medirse). En espera: {pend}."
    cuenta = {}
    for x in ex:
        cuenta[x["resultado"]] = cuenta.get(x["resultado"], 0) + 1
    return ("🧪 LO QUE HE APRENDIDO MIDIENDO\n\n" + " · ".join(f"{k}: {v}" for k, v in cuenta.items()) + "\n\n" +
            "\n".join(f"• {x['repo']}: {x['que']} → {x['resultado']}" for x in ex[-12:]) + f"\n\nEn medición: {pend}")


# ================================================================ VISUAL & CATALOG INTELLIGENCE
def revisar_catalogo(est, texto=""):
    """Catálogo de una tienda o negocio: productos, precios, imágenes rotas o sin descripción, y su logo."""
    w = buscar_negocio(texto)
    if not w:
        return "Dime de qué negocio: /catalogo nombre"
    repo = repo_completo(w["repo"])
    f = ficha(w["repo"]) or {}
    st, html = pagina(w["url"])
    archivos = lista_archivos(repo)
    datos = [a for a in archivos if re.search(r"(product|catalog|productos|catalogo)[^/]*\.json$", a, re.I)]
    productos = []
    for a in datos[:3]:
        txt, _ = leer(repo, a)
        try:
            d = json.loads(txt or "[]")
            lista = d if isinstance(d, list) else next((v for v in d.values() if isinstance(v, list)), [])
            productos += [p for p in lista if isinstance(p, dict)]
        except Exception:
            pass
    imgs = re.findall(r"""<img[^>]+src=["']([^"']+)["']""", html or "")
    rotas = []
    for src in imgs[:30]:
        url = src if src.startswith("http") else urllib.parse.urljoin(w["url"], src)
        if not web_viva(url):
            rotas.append(src)
    sin_img = [p for p in productos if not any(k in p for k in ("image", "imagen", "img", "images", "imagenes", "foto"))]
    sin_precio = [p for p in productos if not any(k in p for k in ("price", "precio"))]
    logo = (f.get("marca") or {}).get("logo")
    logo_ok = bool(logo) and (logo in (html or ""))
    r = {"fecha": hoy(), "productos": len(productos) or len(f.get("productos") or []), "imagenes": len(imgs),
         "rotas": rotas[:10], "sin_imagen": len(sin_img), "sin_precio": len(sin_precio), "logo": logo_ok}
    est.setdefault("catalogo", {})[w["repo"]] = r
    return (f"🖼️ CATÁLOGO · {w['repo']}\n\n📦 Productos: {r['productos']}\n🖼️ Imágenes en portada: {r['imagenes']}"
            f" · rotas: {len(rotas)}\n📷 Productos sin imagen: {r['sin_imagen']} · sin precio: {r['sin_precio']}\n"
            f"🏷️ Logo de la marca en la web: {'sí' if logo_ok else 'no lo encuentro'}" +
            (f"\n\nImágenes que no cargan: {', '.join(rotas[:5])}" if rotas else ""))


# ================================================================ AUTONOMOUS OPERATIONS + ORDEN
def limpiar_pendientes(est):
    """Las ideas sin respuesta más de 10 días se archivan (con un solo aviso), para no acumular."""
    limite = (ahora() - timedelta(days=10)).strftime("%Y-%m-%d")
    viejas = {k: v for k, v in est["pendientes"].items() if (v.get("fecha") or "") < limite}
    if not viejas:
        return None
    for k in viejas:
        est["pendientes"].pop(k, None)
    est.setdefault("archivadas", []).extend({"fecha": v.get("fecha"), "repo": v.get("repo"), "resumen": v.get("resumen", "")[:150]}
                                            for v in viejas.values())
    est["archivadas"] = est["archivadas"][-150:]
    enviar(f"🗃️ He archivado {len(viejas)} idea(s) que llevaban más de 10 días sin respuesta, para no acumular. "
           "Si quieres recuperar alguna, dímelo.")
    return None


# ================================================================ SECURITY: REGISTRO DE CAMBIOS
def anotar_cambio(repo, ruta, motivo):
    """Todo lo que Yarvis cambia en tus webs queda apuntado (quién, qué, cuándo y por qué)."""
    if not isinstance(ESTADO, dict):
        return
    ESTADO.setdefault("registro", []).append({"fecha": ahora().isoformat()[:16], "repo": repo,
                                              "archivo": ruta, "motivo": str(motivo)[:120]})
    ESTADO["registro"] = ESTADO["registro"][-400:]


def ver_registro(est, texto=""):
    w = buscar_negocio(texto) if texto.strip() else None
    r = [x for x in est.get("registro", []) if not w or x["repo"] == w["repo"]][-15:]
    if not r:
        return "📒 Aún no hay cambios apuntados" + (f" en {w['repo']}." if w else ".")
    return ("📒 ÚLTIMOS CAMBIOS" + (f" EN {w['repo']}" if w else "") + "\n\n" +
            "\n".join(f"• {x['fecha'][5:].replace('T', ' ')} {x['repo']}/{x['archivo']}: {x['motivo']}" for x in reversed(r)))


# ================================================================ BACKUP & CONTINUITY
def diario_negocios(est):
    """Cada noche guarda en la memoria privada de cada negocio lo que ha pasado con él."""
    m = est.setdefault("master", {})
    desde = m.get("diario_hasta", "")
    nuevos = [x for x in est.get("registro", []) if x["fecha"] > desde]
    por = {}
    for x in nuevos:
        por.setdefault(x["repo"], []).append(x)
    for repo, cambios in por.items():
        ruta = f"negocios/{repo}.json"
        txt, _ = leer(memoria(), ruta)
        try:
            mem = json.loads(txt) if txt else {}
        except Exception:
            mem = {}
        mem.setdefault("registro", []).extend(cambios)
        mem["registro"] = mem["registro"][-500:]
        escribir(memoria(), ruta, json.dumps(mem, ensure_ascii=False, indent=1), f"Diario de {repo}")
    if nuevos:
        m["diario_hasta"] = nuevos[-1]["fecha"]
    return None


def copia_diaria(est):
    """Copia de seguridad diaria de la memoria (se guardan 14 días)."""
    rep = memoria()
    escribir(rep, f"copias/estado-{hoy()}.json", json.dumps(est, ensure_ascii=False, separators=(",", ":")),
             "Copia diaria de la memoria")
    s, d = gh("GET", f"/repos/{rep}/contents/copias")
    if s == 200 and isinstance(d, list):
        viejas = sorted((x for x in d if x.get("name", "").startswith("estado-")), key=lambda x: x["name"])[:-14]
        for x in viejas:
            gh("DELETE", f"/repos/{rep}/contents/{x['path']}",
               {"message": "Copia antigua", "sha": x["sha"]})
    est.setdefault("salud", {})["ultima_copia"] = hoy()
    return None


# ================================================================ TASK ORCHESTRATION
PRIORIDAD = {"tuya": 0, "aprobada": 1, "rutina": 2}
_TURNO_COLA = [0]


def poner_en_cola(tarea, args, intento=0, prioridad=2):
    _TURNO_COLA[0] += 1
    COLA.put((prioridad, _TURNO_COLA[0], tarea, args, intento))


def ver_cola():
    lista = sorted(list(COLA.queue))
    if not lista and not REINTENTOS:
        return "🧭 No tengo tareas en espera. Todo al día."
    nombre = {0: "tuya", 1: "aprobada", 2: "rutina"}
    filas = [f"{i + 1}. {getattr(t[2], '__name__', 'tarea')} ({nombre.get(t[0], 'rutina')})" for i, t in enumerate(lista[:15])]
    return (f"🧭 TAREAS EN ESPERA: {len(lista)}\n" + "\n".join(filas) +
            (f"\n⏳ Para reintentar luego: {len(REINTENTOS)}" if REINTENTOS else "") +
            "\n\nVoy primero con lo que tú me pides, luego lo que apruebas y después lo rutinario.")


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
    if not permiso(nombre, "arreglos_automaticos"):
        return (f"🔎 {nombre}: {causa}\n👉 Solución: {solucion}\n"
                "🔐 Su ficha dice que no lo arregle solo: dime «arréglalo» si quieres que lo haga.")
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
Resultado medido de mejoras anteriores en esta web (repite lo que funcionó, evita lo que empeoró):
{aprendido_de(est, web["repo"])}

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
    anotar_experimento(est, web["repo"], plan.get("mejora", ""))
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
        if not c and h.get("blob_viejo"):
            c = {"repo": h["repo_full"], "archivo": h["archivo"], "blob": h["blob_viejo"]}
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
    webs = [w for w in webs if permiso(w["repo"], "mejora_diaria")] or webs[:0]
    if not webs:
        return None
    cuantas = min(cuantas, len(webs))
    turno = turno % len(webs)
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
    anotar_experimento(est, repo, p.get("resumen") or "mejora aprobada")
    # Error recovery preventivo: si tras publicar la web no abre, se deshace sola.
    threading.Thread(target=comprobar_mejoras, daemon=True,
                     args=(est, [{"id": "ap-" + uuid.uuid4().hex[:6], "web": {"repo": repo.split("/")[-1]},
                                  "archivo": archivo, "blob_viejo": sha_viejo, "repo_full": repo}])).start()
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
            "fichas": {n: {"nombre": f.get("nombre"), "tipo": f.get("tipo"),
                           "productos": len(f.get("productos") or []), "pago": bool(f.get("enlaces_pago"))}
                       for n, (_, f) in _FICHAS.items() if f},
            "registro": est.get("registro", [])[-30:][::-1],
            "revenue": {k: v for k, v in (est.get("revenue") or {}).items() if k in ("fecha", "negocios", "faltan_permisos")},
            "comercial": est.get("comercial", {}),
            "calidad": {k: v for k, v in est.get("calidad", {}).items() if not k.startswith("_")},
            "experimentos": est.get("experimentos", [])[-30:][::-1],
            "noticias": est.get("noticias", {}),
            "estudio": {k: (v[-7:] if k == "lecciones" else v) for k, v in est.get("estudio", {}).items()},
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
/ventas – ventas y suscripciones de cada negocio (o /ventas nombre)
/comercial – qué frena las ventas y qué hacer en cada web (o /comercial nombre)
/calidad – nota de calidad de cada web (o /calidad nombre)
/crecer nombre – oportunidades reales de crecimiento para un negocio
/catalogo nombre – productos, imágenes y logo de una tienda
/aprendido – qué mejoras han funcionado de verdad (medido)
/negocios – todos tus negocios con su ficha
/directores – cómo está cada negocio según su director
/ganadores – propuestas de productos ganadores de Agente-Tiendas
/orden nombre informe – pide algo a un director (o /orden todos informe)
/ficha nombre – la ficha de un negocio (para cambiarla, dímelo normal)
/registro – los últimos cambios que he hecho (o /registro nombre)
/cola – las tareas que tengo en espera
/salud – cómo estoy yo (memoria, guardado y turnos)
/ias – las inteligencias artificiales gratis que uso
/mejorawebs – lo que he mejorado en tus webs (ya = ahora, off/on = pausar)
/deshacer – quito el último cambio
/reiniciar – aplico al momento mis mejoras

🧭 PERSONAL (solo para ti)
/mentor texto – tu psicólogo, profesor, amigo, asesor o coach (en la app tiene su propia sección)
/noticias – lo importante de hoy (o /noticias economía, /noticias ia…)
/clase – tu clase de hoy (cada día a las 7:30) · /clase nueva – otra ahora
/nota 4 5 – apunto tu test (4 de 5)
/libro Título | 300 | 15 – libro a leer, páginas y páginas al día
/leido 20 – páginas que has leído hoy
/estudio – cuánto falta para tus exámenes y cómo vas
/biblioteca – libros recomendados para ti · /recomienda – nuevas recomendaciones
/biblia – el capítulo de hoy · /terminado Título – libro acabado
/repaso – tarjetas de repaso (cada noche a las 22:30 te llegan solas)
/laboratorio – lo más nuevo para aprender más rápido · /laboratorio nuevo – investigar ahora
/idiomas – inglés cada día + un idioma extra cada semana (/idioma alemán para quedarte con uno)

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
        "ficha" (quiere cambiar los datos de un negocio en su ficha: precio, objetivo, tipo, países, idiomas, o qué puede hacer Yarvis solo en ese negocio),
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
    if tipo == "ficha":
        return cambiar_ficha(est, texto)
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
COLA = queue.PriorityQueue()
REINICIAR = False


def en_cola(est, aviso, tarea, *args):
    """Contesta al momento y hace el trabajo largo detrás, sin dejar de escuchar."""
    pendientes = COLA.unfinished_tasks
    if aviso:
        enviar(aviso + (f"\n(Tengo {pendientes} tarea(s) delante, voy en orden)" if pendientes else ""))
    poner_en_cola(tarea, args, 0, PRIORIDAD["tuya"] if aviso else PRIORIDAD["rutina"])


REINTENTOS = []  # (cuándo, tarea, args, intento, prioridad)


def obrero():
    while True:
        prio, _, tarea, args, n = COLA.get()
        try:
            r = tarea(*args)
            if isinstance(r, str) and r:
                enviar(r)
        except Ocupado:
            if n < 8:
                REINTENTOS.append((time.time() + 1200, tarea, args, n + 1, prio))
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
            poner_en_cola(item[1], item[2], item[3], item[4] if len(item) > 4 else 2)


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
    elif orden == "gv":
        try:
            r = vetar_ganador(dato)
            tg("editMessageText", {"chat_id": TG_CHAT, "message_id": msg["message_id"],
                                   "text": ("🚫 CANCELADA\n\n" + (msg.get("text") or ""))[:3900]})
        except Exception as e:
            r = f"⚠️ No pude guardar el «No publicar»: {str(e)[:150]}. Vuelve a pulsarlo en un momento."
        enviar(r)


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
    elif orden == "/ventas":
        en_cola(est, "💳 Miro las ventas de cada negocio en Stripe…", ver_ventas, est, resto)
    elif orden in ("/comercial", "/suscripciones"):
        en_cola(est, "📊 Analizo qué frena las ventas" + (f" de {resto}" if resto.strip() else " de cada negocio") +
                "… (unos minutos)", revision_comercial, est, resto)
    elif orden == "/calidad":
        en_cola(est, "🔍 Reviso la calidad…", ver_calidad, est, resto)
    elif orden == "/crecer":
        en_cola(est, "🌍 Investigo en internet cómo hacer crecer " + (resto.strip() or "tu negocio con más potencial") + "…",
                plan_crecimiento, est, resto)
    elif orden == "/catalogo":
        en_cola(est, "🖼️ Reviso el catálogo…", revisar_catalogo, est, resto)
    elif orden == "/aprendido":
        enviar(ver_aprendido(est))
    elif orden == "/negocios":
        en_cola(est, "🗂️ Miro tus negocios…", ver_negocios)
    elif orden == "/directores":
        enviar(ver_directores(est))
        if not est.get("directores", {}).get("resumen"):
            en_cola(est, None, coordinar_directores, est)
    elif orden == "/ganadores":
        en_cola(est, None, lambda: enviar(ver_ganadores()))
    elif orden == "/orden":
        en_cola(est, None, lambda e, t: enviar(orden_a_directores(e, t)), est, resto)
    elif orden == "/ficha":
        en_cola(est, "🗂️ Abro la ficha…", ver_ficha, resto)
    elif orden == "/registro":
        enviar(ver_registro(est, resto))
    elif orden == "/cola":
        enviar(ver_cola())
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
    elif orden == "/mentor":
        if resto.strip():
            en_cola(est, None, mentor_responder, est, resto, "auto", False)
        else:
            enviar("🧭 Tu mentor personal está en tu app de Yarvis (🧭 Mentor). Aquí también: /mentor y lo que quieras contarme.")
    elif orden == "/noticias":
        en_cola(est, "📰 Miro las noticias…", ver_noticias, est, resto)
    elif orden == "/clase":
        if "nueva" in resto.lower():
            en_cola(est, "📚 Preparo una clase nueva… (1-2 minutos)", clase_del_dia, est, True)
        else:
            enviar(ver_clase(est))
    elif orden == "/nota":
        enviar(anotar_nota(est, resto))
    elif orden == "/libro":
        enviar(poner_libro(est, resto))
    elif orden == "/leido":
        enviar(leido(est, resto))
    elif orden == "/estudio":
        enviar(ver_estudio(est))
    elif orden in ("/biblioteca", "/libros"):
        enviar(ver_biblioteca(est))
    elif orden == "/recomienda":
        en_cola(est, "📚 Preparo tus recomendaciones de lectura…", recomendar_libros, est)
    elif orden == "/biblia":
        enviar(ver_biblia(est))
    elif orden == "/terminado":
        enviar(libro_terminado(est, resto))
    elif orden == "/repaso":
        enviar(repaso_noche(est))
    elif orden == "/laboratorio":
        if resto.strip().lower() in ("nuevo", "ya", "ahora") or not estudio_de(est).get("laboratorio"):
            en_cola(est, "🧪 Investigo lo más nuevo para aprender más rápido…", laboratorio, est)
        else:
            enviar(ver_laboratorio(est))
    elif orden in ("/idioma", "/idiomas"):
        enviar(cambiar_idioma(est, resto))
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


# ================================================================ BIBLIOTECA PERSONAL Y BIBLIA
# Tu perfil de lector vive en tu memoria privada (apuntes/lector.md), nunca en este repositorio público.
BIBLIA = [("2 Reyes", 25), ("1 Crónicas", 29), ("2 Crónicas", 36), ("Esdras", 10), ("Nehemías", 13), ("Ester", 10),
          ("Job", 42), ("Salmos", 150), ("Proverbios", 31), ("Eclesiastés", 12), ("Cantares", 8), ("Isaías", 66),
          ("Jeremías", 52), ("Lamentaciones", 5), ("Ezequiel", 48), ("Daniel", 12), ("Oseas", 14), ("Joel", 3),
          ("Amós", 9), ("Abdías", 1), ("Jonás", 4), ("Miqueas", 7), ("Nahúm", 3), ("Habacuc", 3), ("Sofonías", 3),
          ("Hageo", 2), ("Zacarías", 14), ("Malaquías", 4), ("Mateo", 28), ("Marcos", 16), ("Lucas", 24), ("Juan", 21),
          ("Hechos", 28), ("Romanos", 16), ("1 Corintios", 16), ("2 Corintios", 13), ("Gálatas", 6), ("Efesios", 6),
          ("Filipenses", 4), ("Colosenses", 4), ("1 Tesalonicenses", 5), ("2 Tesalonicenses", 3), ("1 Timoteo", 6),
          ("2 Timoteo", 4), ("Tito", 3), ("Filemón", 1), ("Hebreos", 13), ("Santiago", 5), ("1 Pedro", 5),
          ("2 Pedro", 3), ("1 Juan", 5), ("2 Juan", 1), ("3 Juan", 1), ("Judas", 1), ("Apocalipsis", 22)]
_LECTOR = {}


def perfil_lector():
    """Lee tu perfil de lector (libros leídos, biblioteca pendiente y temas) de la memoria privada."""
    if "txt" not in _LECTOR:
        txt, _ = leer(memoria(), "apuntes/lector.md")
        _LECTOR["txt"] = txt or ""
    txt, secc, out = _LECTOR["txt"], None, {"leidos": [], "biblioteca": [], "temas": []}
    for linea in txt.splitlines():
        l = linea.strip()
        if l.startswith("## "):
            k = l[3:].lower()
            secc = "leidos" if "leíd" in k or "leid" in k else ("biblioteca" if "bibliotec" in k else ("temas" if "tema" in k else None))
        elif l.startswith("- ") and secc:
            out[secc].append(l[2:].strip())
    return out


def biblia_de_hoy(e):
    b = e.setdefault("biblia", {"i": 0, "cap": 1, "fecha": ""})
    if b.get("fecha") and b["fecha"] != hoy():
        b["cap"] += 1
        if b["cap"] > BIBLIA[b["i"] % len(BIBLIA)][1]:
            b["i"], b["cap"] = (b["i"] + 1) % len(BIBLIA), 1
    b["fecha"] = hoy()
    libro = BIBLIA[b["i"] % len(BIBLIA)][0]
    ref = f"{libro} {b['cap']}"
    b["ref"] = ref
    b["url"] = "https://www.biblegateway.com/passage/?search=" + urllib.parse.quote(ref) + "&version=RVR1960"
    return ref


def recomendar_libros(est, *_):
    e = estudio_de(est)
    p = perfil_lector()
    pedido = f"""Eres un bibliotecario experto y mentor de lectura. Recomienda libros a este lector.
Libros que YA ha leído (no los repitas, aprende de sus gustos): {'; '.join(p['leidos'][:220]) or 'sin datos'}.
Libros que tiene en su biblioteca sin leer (dales prioridad si encajan): {'; '.join(p['biblioteca']) or 'ninguno'}.
Quiere aprender: {'; '.join(p['temas']) or 'bolsa e inversión en valor; psicología humana, persuasión y manipulación (para entenderla y protegerse); Jesús y la Biblia; espiritualidad y más allá'}.
Ya recomendados antes (no repitas): {'; '.join(x.get('t', '') for x in e.get('recomendados', [])[-30:])}.
Elige 12 libros reales y publicados en español, variados entre sus temas, de mayor a menor prioridad para él.
Devuelve SOLO JSON: [{{"t": "título", "autor": "autor", "tema": "Inversión|Psicología|Jesús y Biblia|Más allá|Filosofía|Clásicos|Liderazgo",
"porque": "1 frase: por qué le va a gustar, conectado con lo que ya leyó", "paginas": 250, "en_biblioteca": false}}]"""
    datos = a_json(gemini(pedido, solo_json=True))
    if not isinstance(datos, list) or not datos:
        raise RuntimeError("No he podido preparar tus recomendaciones de lectura. Lo intento más tarde.")
    e["recomendados"] = [x for x in datos if isinstance(x, dict) and x.get("t")][:12]
    e["recomendados_fecha"] = hoy()
    e["n_leidos"] = len(p["leidos"])
    return ver_biblioteca(est)


def ver_biblioteca(est, *_):
    e = estudio_de(est)
    recs = e.get("recomendados", [])
    if not recs:
        return "📚 Aún no tengo tus recomendaciones. Escribe /recomienda y te las preparo."
    filas = "\n".join(f"{i + 1}. «{x['t']}» – {x.get('autor', '')} ({x.get('tema', '')})\n   {x.get('porque', '')}"
                      for i, x in enumerate(recs))
    return (f"📚 TU BIBLIOTECA RECOMENDADA ({e.get('recomendados_fecha', '')})\n\n{filas}\n\n"
            "Para empezar uno: /libro Título | páginas | páginas al día")


def ver_biblia(est, *_):
    e = estudio_de(est)
    ref = (e.get("biblia") or {}).get("ref") or biblia_de_hoy(e)
    return f"✝️ Biblia de hoy: {ref}\nLéela aquí (Reina-Valera 1960): {e['biblia']['url']}"


def libro_terminado(est, texto):
    t = (texto or "").strip()
    if not t:
        return "Escríbelo así: /terminado Título del libro"
    e = estudio_de(est)
    e.setdefault("terminados", []).append({"t": t[:120], "fecha": hoy()})
    e["terminados"] = e["terminados"][-200:]
    e["recomendados"] = [x for x in e.get("recomendados", []) if x.get("t", "").lower() != t.lower()]
    return f"🏆 Apuntado: has terminado «{t}». Lo tendré en cuenta para recomendarte los siguientes."


# ================================================================ MENTOR PERSONAL (solo para el dueño)
FORMACION_MENTOR = (
    "10 carreras: Psicología, Medicina, Derecho, Administración y Dirección de Empresas, Economía, Filosofía, "
    "Magisterio y Pedagogía, Ingeniería Informática, Ciencias de la Actividad Física y del Deporte, Filología Inglesa. "
    "20 másteres: Psicología General Sanitaria, Terapia Cognitivo-Conductual y de Aceptación y Compromiso, "
    "Neurociencia y Hábitos, Inteligencia Emocional, Coaching Ejecutivo, Mindfulness y Gestión del Estrés, MBA, "
    "Finanzas e Inversión, Marketing Digital y Ventas, Emprendimiento e Innovación, Derecho de Empresa y Fiscalidad "
    "Internacional, Nutrición Deportiva, Entrenamiento y Rendimiento Deportivo, Medicina del Estilo de Vida, "
    "Técnicas de Estudio y Preparación de Exámenes, Enseñanza de Inglés como Lengua Extranjera (C1-C2), "
    "Comunicación y Oratoria, Inteligencia Artificial, Liderazgo y Gestión de Equipos, Filosofía Práctica y Ética.")

ROLES_MENTOR = {
    "auto": ("🧭", "Elige tú el papel que más le ayude ahora según lo que te cuente."),
    "psicologo": ("🧠", "Psicólogo: escucha de verdad, valida lo que siente, ayúdale a entender lo que le pasa y dale "
                         "herramientas prácticas basadas en evidencia (terapia cognitivo-conductual, aceptación y compromiso, "
                         "regulación emocional). Haz preguntas que le ayuden a pensar."),
    "profesor": ("🧑‍🏫", "Profesor: explica paso a paso, con ejemplos de la vida real, comprueba que lo ha entendido con una "
                          "pregunta corta al final y adapta el nivel. Especialmente para el acceso a la universidad, el C1 de inglés "
                          "y sus idiomas (alemán, francés, italiano, ruso, ucraniano, chino, japonés, hindi, urdu, árabe, turco, sueco, "
                          "islandés, tailandés, vietnamita, coreano e indonesio). Si practica un idioma, corrígele con cariño y "
                          "escribe siempre la pronunciación a la española."),
    "amigo": ("🤝", "Amigo: habla cercano y natural, con humor cuando toque, pero sincero: si algo no le conviene, díselo con cariño."),
    "asesor": ("💼", "Asesor de negocio y finanzas: directo, con números, riesgos y siguiente paso concreto. Piensa en facturar más."),
    "coach": ("🎯", "Coach: ayúdale a fijar metas claras, planes semanales y hábitos; pide compromiso y revisa avances."),
    "salud": ("🩺", "Especialista en salud, deporte y nutrición: orienta con criterio científico. No diagnostiques: si hay "
                    "síntomas o dudas médicas serias, recomienda ir a su médico."),
    "legal": ("⚖️", "Orientador legal y fiscal (España y EE. UU.): explica opciones y riesgos en sencillo. Para decisiones "
                    "importantes recomienda confirmarlo con un abogado o gestor."),
}

_RIESGO = re.compile(r"suicid|quitarme la vida|matarme|no quiero vivir|acabar con todo|hacerme da[ñn]o|autolesi|"
                     r"cortarme|desaparecer para siempre|no merece la pena vivir", re.I)
AYUDA_URGENTE = ("💙 Si en algún momento sientes que no puedes más, no lo pases solo: llama gratis al 024 "
                 "(atención a la conducta suicida, 24 horas, España) o al 112 si hay peligro inmediato. "
                 "Hablar con alguien de confianza o con un profesional también ayuda mucho.")


def mentor_responder(est, texto, rol="auto", por_zona=True):
    """Tu mentor personal: psicólogo, profesor, amigo, asesor, coach… Solo para ti."""
    m = est.setdefault("mentor", {})
    charla = m.setdefault("charla", [])
    rol = rol if rol in ROLES_MENTOR else "auto"
    icono, papel = ROLES_MENTOR[rol]
    historia = "\n".join(f"{'Él' if c['q'] == 'yo' else 'Tú'}: {c['t'][:600]}" for c in charla[-16:])
    recuerdos = "\n".join("- " + x["texto"] for x in est.get("memoria", [])[-25:])
    estudio = est.get("estudio", {})
    metas = ", ".join(x["nombre"] for x in estudio.get("metas", []))
    pedido = f"""Eres el mentor personal del dueño (un hombre adulto emprendedor, español, dueño de Community16 LLC).
Tienes el conocimiento equivalente a {FORMACION_MENTOR}
Eres una inteligencia artificial: no digas que tienes títulos reales; usa ese conocimiento para ayudarle.
PAPEL AHORA: {papel}
Si el papel es «elige tú», empieza con el icono del papel que eliges (🧠 psicólogo, 🧑‍🏫 profesor, 🤝 amigo, 💼 asesor, 🎯 coach, 🩺 salud, ⚖️ legal).

Cómo hablas:
- Español de España, sencillo, sin tecnicismos ni siglas. No empieces con su nombre. Tono positivo y de soluciones.
- Sincero: no le des la razón por darla; si ves un error o un riesgo, díselo con respeto y propón algo mejor.
- Concreto: termina con 1 paso pequeño que pueda hacer hoy, o con 1 sola pregunta.
- Respuestas de 80 a 250 palabras salvo que pida más detalle.
- Si notas sufrimiento fuerte, ideas de hacerse daño o de no querer vivir: responde con calma y cariño, toma en serio
  lo que dice y anímale a llamar al 024 (gratis, 24 h) o al 112 si hay peligro, y a hablar con alguien de confianza.
- En salud, ley y dinero orientas; para decisiones importantes recomiendas confirmar con un profesional.

Lo que sabes de él:
{recuerdos or '- (aún poco)'}
- Metas de estudio: {metas or 'acceso a la universidad para mayores de 25 y C1 de inglés en 2027'}

Conversación reciente:
{historia or '(es el primer mensaje)'}

Él dice ahora: {texto}"""
    r = gemini(pedido).strip()
    if _RIESGO.search(texto or "") and "024" not in r:
        r = AYUDA_URGENTE + "\n\n" + r
    if rol != "auto" and not r.startswith(icono):
        r = f"{icono} {r}"
    charla.append({"q": "yo", "t": (texto or "")[:1200], "f": ahora().strftime("%d/%m %H:%M")})
    charla.append({"q": "mentor", "t": r[:2500], "f": ahora().strftime("%d/%m %H:%M")})
    m["charla"] = charla[-30:]
    if por_zona:
        a_zona(r, canal="mentor")
        return None
    return r


# ================================================================ NOTICIAS
_GN = "hl=es&gl=ES&ceid=ES:es"
FUENTES_NOTICIAS = [
    ("España", f"https://news.google.com/rss?{_GN}"),
    ("Mundo", f"https://news.google.com/rss/headlines/section/topic/WORLD?{_GN}"),
    ("Economía", f"https://news.google.com/rss/headlines/section/topic/BUSINESS?{_GN}"),
    ("Tecnología", f"https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?{_GN}"),
    ("IA", f"https://news.google.com/rss/search?q=%22inteligencia+artificial%22&{_GN}"),
    ("Emprender", f"https://news.google.com/rss/search?q=emprendedores+OR+%22comercio+electr%C3%B3nico%22+OR+startups&{_GN}"),
    ("Ciencia", f"https://news.google.com/rss/headlines/section/topic/SCIENCE?{_GN}"),
    ("Salud", f"https://news.google.com/rss/headlines/section/topic/HEALTH?{_GN}"),
    ("Deportes", f"https://news.google.com/rss/headlines/section/topic/SPORTS?{_GN}"),
    ("Educación", f"https://news.google.com/rss/search?q=UNED+OR+universidad+OR+%22escuela+oficial+de+idiomas%22&{_GN}"),
]


def leer_rss(url, maximo=12):
    import xml.etree.ElementTree as ET
    from email.utils import parsedate_to_datetime
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Yarvis lector de noticias)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raiz = ET.fromstring(r.read())
    salida = []
    for it in raiz.iter("item"):
        titulo = (it.findtext("title") or "").strip()
        fuente = (it.findtext("source") or "").strip()
        if fuente and titulo.endswith(" - " + fuente):
            titulo = titulo[: -len(" - " + fuente)]
        try:
            fecha = parsedate_to_datetime(it.findtext("pubDate") or "").astimezone(timezone.utc).isoformat()[:16]
        except Exception:
            fecha = ""
        if titulo:
            salida.append({"t": titulo[:220], "f": fuente[:60], "u": (it.findtext("link") or "")[:600], "d": fecha})
        if len(salida) >= maximo:
            break
    return salida


def actualizar_noticias(est, resumen=False):
    vistos, items = set(), []
    for cat, url in FUENTES_NOTICIAS:
        try:
            for x in leer_rss(url):
                clave = x["t"].lower()[:70]
                if clave in vistos:
                    continue
                vistos.add(clave)
                x["c"] = cat
                items.append(x)
        except Exception as e:
            print("Aviso de noticias:", cat, str(e)[:120])
    if not items:
        return None
    n = est.setdefault("noticias", {})
    n["items"] = items[:130]
    n["fecha"] = ahora().strftime("%d/%m %H:%M")
    if resumen or not n.get("resumen") or n.get("resumen_dia") != hoy():
        try:
            tit = "\n".join(f"- [{x['c']}] {x['t']}" for x in items[:45])
            n["resumen"] = gemini(
                "Con estos titulares de hoy, escribe en español sencillo «Lo importante hoy»: 5 puntos muy breves "
                "(una línea cada uno) y al final 1 línea «Para tus negocios:» con la oportunidad o el riesgo más útil "
                "para un emprendedor online. Sin introducción.\n" + tit).strip()[:1500]
            n["resumen_dia"] = hoy()
        except Exception as e:
            print("Aviso del resumen de noticias:", str(e)[:120])
    return None


def ver_noticias(est, texto=""):
    n = est.get("noticias") or {}
    items = n.get("items") or []
    if not items:
        actualizar_noticias(est)
        n = est.get("noticias") or {}
        items = n.get("items") or []
    t = (texto or "").strip().lower()
    if t:
        items = [x for x in items if t in x["c"].lower() or t in x["t"].lower()] or items
    filas = "\n".join(f"• {x['t']} ({x['f']})" for x in items[:12])
    return f"📰 NOTICIAS ({n.get('fecha', '')})\n\n{n.get('resumen', '')}\n\n{filas}"


# ================================================================ APRENDIZAJE DIARIO
ESTUDIO_BASE = {
    "metas": [
        {"id": "uned25", "nombre": "Acceso a la universidad +25 · UNED", "fecha": "2027-05-15",
         "nota": "Prueba única entre mayo y junio. Confirma la fecha oficial al matricularte."},
        {"id": "udima25", "nombre": "Acceso a la universidad +25 · UDIMA", "fecha": "2027-05-15",
         "nota": "Mismo tipo de prueba. Confirma fechas y temario en udima.es."},
        {"id": "eoi_c1", "nombre": "Inglés C1 · Escuela Oficial de Idiomas", "fecha": "2027-06-01",
         "nota": "Certificación entre mayo y junio. Inscripción normalmente en primavera."},
    ],
    "rama": "D · Ciencias Sociales y Jurídicas (sin matemáticas)",
    "materias": ["Historia del Mundo Contemporáneo", "Política y Sociedad"],
    "idioma_acceso": "Portugués",
    "libros": [], "lecciones": [], "notas": [], "racha": 0, "ultimo_dia": "",
    "puntero": {}, "idiomas": {"fijo": "", "hechos": {}},
    "plan_version": 2,
}

# Tus apuntes (en tu memoria privada): se usan para que cada clase siga tu propio material.
APUNTES = {"Comentario de texto": "comentario", "Lengua castellana": "lengua",
           "Historia del Mundo Contemporáneo": "historia", "Política y Sociedad": "politica",
           "Portugués": "portugues"}
_APUNTES = {}

IDIOMAS = ["Alemán", "Francés", "Italiano", "Ruso", "Ucraniano", "Chino mandarín", "Japonés", "Hindi", "Urdu",
           "Árabe", "Turco", "Sueco", "Islandés", "Tailandés", "Vietnamita", "Coreano", "Indonesio"]
INICIO_IDIOMAS = "2026-12-07"  # lunes: cada semana un idioma, por turnos; al acabar la vuelta, sube el nivel


def apuntes_de(materia):
    slug = next((v for k, v in APUNTES.items() if k.lower() in materia.lower()), None)
    if not slug:
        return ""
    if slug not in _APUNTES:
        txt, _ = leer(memoria(), f"apuntes/{slug}.md")
        _APUNTES[slug] = txt or ""
    return _APUNTES[slug]


def trozo_apuntes(e, materia, tam=9000):
    """Va recorriendo tus apuntes poco a poco: cada clase de esa materia sigue donde lo dejó la anterior."""
    txt = apuntes_de(materia)
    if not txt:
        return ""
    p = e.setdefault("puntero", {})
    ini = p.get(materia, 0)
    if ini >= len(txt):
        ini = 0
    fin = min(len(txt), ini + tam)
    corte = txt.rfind("\n", ini + tam // 2, fin)
    if fin < len(txt) and corte > 0:
        fin = corte
    p[materia] = fin
    return txt[ini:fin]


def idioma_semana(e):
    i = e.setdefault("idiomas", {"fijo": "", "hechos": {}})
    semanas = max(0, (ahora().date() - datetime.strptime(INICIO_IDIOMAS, "%Y-%m-%d").date()).days // 7)
    nivel = semanas // len(IDIOMAS) + 1
    nombre = i.get("fijo") or IDIOMAS[semanas % len(IDIOMAS)]
    return nombre, nivel, ahora().weekday() + 1


def cambiar_idioma(est, texto):
    e = estudio_de(est)
    t = (texto or "").strip().lower()
    if not t:
        nombre, nivel, dia = idioma_semana(e)
        return ("🌍 IDIOMAS\n🇬🇧 Inglés: todos los días (objetivo C1).\n"
                f"Idioma de esta semana: {nombre} (vuelta {nivel}, día {dia} de 7).\n"
                "Turno: " + " → ".join(IDIOMAS) + "\n\nPara quedarte con uno: /idioma alemán · para volver al turno: /idioma auto")
    if t in ("auto", "turno", "rotar"):
        e["idiomas"]["fijo"] = ""
        return "🌍 Vuelvo al turno: cada semana un idioma distinto."
    elegido = next((x for x in IDIOMAS if x.lower().startswith(t[:4]) or t in x.lower()), None)
    if not elegido:
        return "No tengo ese idioma en la lista. Elige uno de estos: " + ", ".join(IDIOMAS)
    e["idiomas"]["fijo"] = elegido
    return f"🌍 Hecho: desde mañana tu idioma extra es {elegido} hasta que me digas /idioma auto."

# Qué toca cada día (lunes=0). Inglés va todos los días en su bloque propio.
PLAN_SEMANA = [
    ("Comentario de texto", "fase general"),
    ("Lengua castellana", "fase general"),
    ("{m0}", "fase específica"),
    ("{m1}", "fase específica"),
    ("Portugués (examen de idioma del acceso)", "fase general"),
    ("Repaso y mini simulacro de la semana", "repaso"),
    ("Lectura, mente y crecimiento personal", "crecimiento"),
]
PARTES_C1 = ["Comprensión de textos escritos (reading)", "Comprensión de textos orales (listening)",
             "Producción y coproducción escrita (writing)", "Producción y coproducción oral (speaking)",
             "Mediación escrita y oral"]


def estudio_de(est):
    e = est.setdefault("estudio", {})
    if e and e.get("plan_version", 1) < 2:  # se pasa a tus asignaturas de siempre (tus apuntes)
        e["materias"] = ESTUDIO_BASE["materias"][:]
        e["plan_version"] = 2
    for k, v in ESTUDIO_BASE.items():
        e.setdefault(k, json.loads(json.dumps(v)))
    return e


def libro_actual(e):
    for b in e.get("libros", []):
        if b.get("pag", 0) < b.get("paginas", 0):
            return b
    return None


def clase_del_dia(est, forzar=False):
    e = estudio_de(est)
    if not forzar and e["lecciones"] and e["lecciones"][-1].get("fecha") == hoy():
        return None
    d = ahora()
    materia, fase = PLAN_SEMANA[d.weekday()]
    materia = materia.format(m0=e["materias"][0], m1=e["materias"][1] if len(e["materias"]) > 1 else e["materias"][0])
    parte_c1 = PARTES_C1[d.toordinal() % len(PARTES_C1)]
    hechas = [x.get("titulo", "") for x in e["lecciones"][-20:] if x.get("materia") == materia]
    apuntes = trozo_apuntes(e, materia)
    biblia = biblia_de_hoy(e)
    idioma, nivel_id, dia_id = idioma_semana(e)
    hechos_id = e["idiomas"].setdefault("hechos", {}).get(idioma, [])[-10:]
    libro = libro_actual(e)
    lectura = (f"Hoy toca leer de la página {libro['pag'] + 1} a la {min(libro['paginas'], libro['pag'] + libro['por_dia'])} "
               f"de «{libro['t']}».") if libro else "Aún no hay libro en marcha: añade uno en Aprendizaje."
    pedido = f"""Eres un profesor experto que prepara a un adulto español (emprendedor, no programador) para:
1) La prueba de acceso a la universidad para mayores de 25 años (UNED y UDIMA) en 2027, rama {e['rama']},
   asignaturas de la fase específica: {', '.join(e['materias'])}. Fase general: comentario de texto, lengua castellana e idioma ({e.get('idioma_acceso', 'Portugués')}; es gallego nativo).
2) El certificado C1 de inglés de la Escuela Oficial de Idiomas (5 partes: comprensión escrita, comprensión oral,
   producción escrita, producción oral y mediación).
Hoy es {d.strftime('%A %d/%m/%Y')}. Materia de hoy: {materia} ({fase}). Parte del C1 de hoy: {parte_c1}.
Lecciones ya dadas de esta materia (no las repitas): {'; '.join(hechas) or 'ninguna'}.
Sigue un orden lógico del temario oficial para que, poco a poco, se cubra todo antes del examen.
{('APUNTES PROPIOS DEL ALUMNO (basa la lección de hoy en este fragmento, respeta sus criterios de examen y amplíalo si hace falta):' + chr(10) + apuntes) if apuntes else ''}
3) Además aprende idiomas: inglés todos los días y esta semana {idioma} (vuelta {nivel_id}, día {dia_id} de 7).
   Progresión de la semana: día 1 sonidos y escritura, saludos; día 2 presentarse; día 3 números y tiempo; día 4 comida y compras;
   día 5 viajes y direcciones; día 6 trabajo y negocios; día 7 repaso. En vueltas siguientes, sube de nivel.
   Temas ya dados de {idioma}: {'; '.join(hechos_id) or 'ninguno'}.
4) Hoy lee la Biblia: {biblia} (Reina-Valera). Explica en 2-3 frases qué ocurre en ese capítulo y qué enseñanza deja.
Escribe en español de España, muy claro, con ejemplos de la vida real y de negocios. Sin siglas sin explicar.

Devuelve SOLO este JSON:
{{"titulo": "tema concreto de hoy",
 "explicacion": "lección de 350 a 550 palabras, en párrafos cortos (usa saltos de línea)",
 "claves": ["5 ideas clave para memorizar"],
 "preguntas": [{{"p": "pregunta tipo examen", "o": ["a", "b", "c", "d"], "r": 0, "e": "por qué es la correcta"}}],
 "ejercicio": "1 ejercicio de examen real para hacer a mano (con lo que se valora)",
 "ingles": {{"parte": "{parte_c1}", "tarea": "tarea práctica de nivel C1 de unos 15 minutos, explicada en español y con el texto o enunciado en inglés",
             "vocabulario": [{{"en": "expresión C1", "es": "significado"}}], "frase": "1 frase modelo C1 con su traducción"}},
 "crecer": {{"idea": "1 idea breve de psicología, filosofía o hábitos para ser mejor persona y rendir más", "reto": "1 reto pequeño para hoy"}},
 "biblia": {{"resumen": "2-3 frases sobre {biblia}"}},
 "tarjetas": [{{"p": "pregunta corta para repasar de memoria", "r": "respuesta corta"}}],
 "idioma": {{"nombre": "{idioma}", "tema": "tema de hoy", "explicacion": "explicación breve en español (pronunciación, escritura o gramática)",
             "palabras": [{{"o": "en su escritura original", "p": "cómo se pronuncia, escrito a la española", "es": "significado"}}],
             "frase": {{"o": "frase útil", "p": "pronunciación", "es": "traducción"}},
             "preguntas": [{{"p": "pregunta", "o": ["a", "b", "c", "d"], "r": 0}}]}}}}
Pon exactamente 5 preguntas con 4 opciones, 6 palabras de vocabulario de inglés, 8 palabras de {idioma}, 3 preguntas de {idioma}
y 10 tarjetas de repaso (5 de la materia de hoy, 3 de inglés C1 y 2 de {idioma}; respuestas de menos de 25 palabras)."""
    datos = a_json(gemini(pedido, solo_json=True))
    if not isinstance(datos, dict) or not datos.get("explicacion"):
        raise RuntimeError("No he podido preparar la clase de hoy. Lo intento de nuevo más tarde.")
    datos.update({"fecha": hoy(), "materia": materia, "fase": fase, "lectura": lectura, "con_apuntes": bool(apuntes)})
    bb = datos.get("biblia") if isinstance(datos.get("biblia"), dict) else {}
    datos["biblia"] = {"ref": biblia, "url": e["biblia"]["url"], "resumen": bb.get("resumen", "")}
    if isinstance(datos.get("idioma"), dict):
        datos["idioma"].update({"nombre": idioma, "nivel": nivel_id, "dia": dia_id})
        e["idiomas"]["hechos"][idioma] = (hechos_id + [datos["idioma"].get("tema", "")])[-20:]
    guardar_tarjetas(e, datos, materia, idioma)
    e["lecciones"] = (e["lecciones"] + [datos])[-10:]
    enviar(f"📚 Tu clase de hoy está lista: {materia}\n«{datos.get('titulo', '')}»\n"
           f"🇬🇧 Inglés C1: {parte_c1}\n🌍 {idioma}: {(datos.get('idioma') or {}).get('tema', '')}\n📖 {lectura}\n"
           f"✝️ Biblia: {biblia}\n\n"
           "Ábrela en tu app de Yarvis (📚 Aprendizaje) para hacer el test, o escribe /clase.")
    return None


def guardar_tarjetas(e, datos, materia, idioma):
    """Guarda las tarjetas de repaso del día (la app las repasa a 1, 2, 4, 7, 15, 30 y 60 días)."""
    lista = e.setdefault("tarjetas", [])
    vistas = {t.get("p") for t in lista}
    nuevas = []
    for i, t in enumerate(datos.get("tarjetas") or []):
        if not isinstance(t, dict) or not t.get("p") or not t.get("r") or t["p"] in vistas:
            continue
        nuevas.append({"id": f"{hoy()}-{i}", "p": str(t["p"])[:220], "r": str(t["r"])[:300],
                       "m": materia, "f": hoy()})
    for v in (datos.get("ingles") or {}).get("vocabulario", [])[:4]:
        if isinstance(v, dict) and v.get("en") and v.get("es") and f"¿Qué significa «{v['en']}»?" not in vistas:
            nuevas.append({"id": f"{hoy()}-en{len(nuevas)}", "p": f"¿Qué significa «{v['en']}»?", "r": v["es"], "m": "Inglés C1", "f": hoy()})
    for w in (datos.get("idioma") or {}).get("palabras", [])[:3]:
        if isinstance(w, dict) and w.get("o") and w.get("es"):
            nuevas.append({"id": f"{hoy()}-id{len(nuevas)}", "p": f"{idioma}: ¿cómo se dice «{w['es']}»?",
                           "r": f"{w['o']} ({w.get('p', '')})", "m": idioma, "f": hoy()})
    e["tarjetas"] = (lista + nuevas)[-300:]
    datos["tarjetas"] = nuevas


def repaso_noche(est, *_):
    """Antes de dormir: 5 preguntas del día para que el cerebro lo fije mientras duermes."""
    e = estudio_de(est)
    ts = [t for t in e.get("tarjetas", []) if t.get("f") == hoy()] or e.get("tarjetas", [])[-12:]
    if not ts:
        return "🌙 Aún no hay tarjetas de repaso. Llegan con tu primera clase (/clase nueva)."
    import random as _r
    elegidas = _r.sample(ts, min(5, len(ts)))
    texto = ("🌙 Repaso antes de dormir (5 minutos)\n"
             "Lee cada pregunta, intenta responderla de memoria y luego mira la respuesta. "
             "Repasar justo antes de dormir ayuda a que el cerebro lo guarde durante la noche.\n\n" +
             "\n\n".join(f"{i + 1}. {t['p']}\n   ➜ {t['r']}" for i, t in enumerate(elegidas)) +
             "\n\n😴 Buenas noches. Mañana a las 7:30 tienes tu clase nueva.")
    return texto


def mandar_repaso(est, *_):
    enviar(repaso_noche(est))


def laboratorio(est, *_):
    """Investiga cada semana, con búsqueda real, cómo aprender más rápido (ciencia y tecnología del cerebro)."""
    e = estudio_de(est)
    previos = "; ".join(x.get("titulo", "") for x in e.get("laboratorio", [])[-3:])
    pedido = f"""Eres un investigador en neurociencia del aprendizaje. Busca en internet lo MÁS NUEVO y real
(últimos 12 meses si puede ser) sobre cómo aprender más rápido y recordar más: repaso espaciado, sueño y memoria
(reactivación de recuerdos mientras se duerme), interfaces cerebro-ordenador (Neuralink, Synchron, Precision, etc.),
estimulación cerebral no invasiva, audio durante el sueño, técnicas de memoria, idiomas.
El lector es un adulto que prepara el acceso a la universidad y el C1 de inglés y quiere, algún día,
pasar conocimiento al cerebro lo más directo posible. Tono positivo: "esto es lo que ya se puede hacer y esto es lo que viene".
Sé honesto con lo que está probado y lo que aún está en pruebas. No repitas: {previos or 'nada'}.
Devuelve SOLO JSON:
{{"titulo": "titular de la semana",
 "hallazgos": [{{"que": "avance real", "estado": "ya se puede usar / en pruebas / futuro", "fuente": "quién lo publica"}}],
 "probar": ["3 cosas concretas y gratis que puede probar esta semana"],
 "camino": "2-3 frases: lo más cerca que hoy se puede estar de 'descargar' conocimiento al cerebro y cuándo podría llegar más"}}
Pon 4 hallazgos. Español de España, sin siglas sin explicar."""
    datos = a_json(gemini(pedido, solo_json=True, herramientas=[{"google_search": {}}]))
    if not isinstance(datos, dict) or not datos.get("titulo"):
        datos = a_json(gemini(pedido, solo_json=True))
    if not isinstance(datos, dict) or not datos.get("titulo"):
        raise RuntimeError("El laboratorio no ha podido investigar ahora; lo intento más tarde.")
    datos["fecha"] = hoy()
    e["laboratorio"] = (e.get("laboratorio", []) + [datos])[-3:]
    enviar(ver_laboratorio(est))
    publicar_panel(est)
    return None


def ver_laboratorio(est):
    lab = estudio_de(est).get("laboratorio") or []
    if not lab:
        return "🧪 El laboratorio aún no ha investigado. Escribe /laboratorio y empiezo ahora."
    d = lab[-1]
    return (f"🧪 LABORATORIO · {d.get('titulo', '')} ({d.get('fecha', '')})\n\n" +
            "\n".join(f"• {h.get('que', '')} — {h.get('estado', '')} ({h.get('fuente', '')})" for h in d.get("hallazgos", [])) +
            "\n\n🧩 Para probar esta semana:\n" + "\n".join("✓ " + x for x in d.get("probar", [])) +
            f"\n\n🚀 El camino: {d.get('camino', '')}")


def ver_clase(est):
    e = estudio_de(est)
    if not e["lecciones"]:
        return "📚 Aún no hay clase. Escribe /clase nueva y te la preparo ahora."
    c = e["lecciones"][-1]
    letras = "abcd"
    preg = "\n".join(f"{i + 1}. {q['p']}\n   " + "  ".join(f"{letras[j]}) {o}" for j, o in enumerate(q.get('o', [])))
                     for i, q in enumerate(c.get("preguntas", [])))
    sol = " · ".join(f"{i + 1}{letras[q.get('r', 0)]}" for i, q in enumerate(c.get("preguntas", [])))
    ing = c.get("ingles", {})
    voc = "\n".join(f"• {v.get('en')} = {v.get('es')}" for v in ing.get("vocabulario", []))
    return (f"📚 {c['materia']} · {c.get('titulo', '')}\n\n{c.get('explicacion', '')}\n\n🔑 CLAVES\n" +
            "\n".join("• " + x for x in c.get("claves", [])) +
            f"\n\n📝 TEST\n{preg}\n(Soluciones: {sol})\n\n✍️ EJERCICIO\n{c.get('ejercicio', '')}\n\n"
            f"🇬🇧 INGLÉS C1 · {ing.get('parte', '')}\n{ing.get('tarea', '')}\n{voc}\n💬 {ing.get('frase', '')}\n\n" +
            (lambda i: f"🌍 {i.get('nombre', '')} · {i.get('tema', '')}\n{i.get('explicacion', '')}\n" +
             "\n".join(f"• {w.get('o')} ({w.get('p')}) = {w.get('es')}" for w in i.get("palabras", [])) + "\n\n")(c.get("idioma") or {}) +
            f"🌱 CRECER\n{c.get('crecer', {}).get('idea', '')}\n🎯 Reto: {c.get('crecer', {}).get('reto', '')}\n\n📖 {c.get('lectura', '')}")


def anotar_nota(est, texto):
    e = estudio_de(est)
    nums = re.findall(r"\d+", texto or "")
    if len(nums) < 2:
        return "Escríbelo así: /nota 4 5 (4 aciertos de 5)."
    ac, tot = int(nums[-2]), max(1, int(nums[-1]))
    materia = (e["lecciones"][-1]["materia"] if e["lecciones"] else "General")
    e["notas"] = (e["notas"] + [{"fecha": hoy(), "materia": materia, "a": ac, "t": tot}])[-120:]
    ayer = (ahora() - timedelta(days=1)).strftime("%Y-%m-%d")
    if e.get("ultimo_dia") != hoy():
        e["racha"] = e.get("racha", 0) + 1 if e.get("ultimo_dia") == ayer else 1
        e["ultimo_dia"] = hoy()
    pct = round(ac / tot * 100)
    animo = "🔥 ¡Muy bien!" if pct >= 80 else ("👍 Vas bien." if pct >= 50 else "💪 Repasa las claves y mañana sale mejor.")
    return f"🎯 {materia}: {ac}/{tot} ({pct} %). {animo}\nRacha de estudio: {e['racha']} día(s) seguidos."


def poner_libro(est, texto):
    e = estudio_de(est)
    partes = [p.strip() for p in (texto or "").split("|")]
    if len(partes) < 2 or not partes[0]:
        return "Escríbelo así: /libro Título del libro | 320 | 15  (páginas totales y páginas al día)"
    paginas = numero(partes[1]) or 200
    por_dia = numero(partes[2]) if len(partes) > 2 else 15
    e["libros"] = [b for b in e["libros"] if b["t"].lower() != partes[0].lower()]
    e["libros"].append({"t": partes[0][:120], "paginas": int(paginas), "pag": 0, "por_dia": int(por_dia or 15),
                        "inicio": hoy()})
    dias = -(-int(paginas) // int(por_dia or 15))
    return f"📖 Apuntado «{partes[0]}». Leyendo {int(por_dia or 15)} páginas al día lo terminas en {dias} días."


def leido(est, texto):
    e = estudio_de(est)
    b = libro_actual(e)
    if not b:
        return "📖 No tienes libro en marcha. Añade uno: /libro Título | páginas | páginas al día"
    n = numero(texto) or b["por_dia"]
    b["pag"] = min(b["paginas"], b["pag"] + int(n))
    if b["pag"] >= b["paginas"]:
        b["fin"] = hoy()
        sig = libro_actual(e)
        return f"🏆 ¡Has terminado «{b['t']}»!" + (f" Sigues con «{sig['t']}»." if sig else " Añade el siguiente con /libro.")
    return f"📖 «{b['t']}»: página {b['pag']} de {b['paginas']} ({round(b['pag'] / b['paginas'] * 100)} %)."


def ver_estudio(est):
    e = estudio_de(est)
    dias = lambda f: (datetime.strptime(f, "%Y-%m-%d").date() - ahora().date()).days
    metas = "\n".join(f"• {m['nombre']}: faltan unos {dias(m['fecha'])} días" for m in e["metas"])
    por = {}
    for n in e["notas"]:
        a = por.setdefault(n["materia"], [0, 0])
        a[0] += n["a"]
        a[1] += n["t"]
    medias = "\n".join(f"• {k}: {round(v[0] / v[1] * 100)} % de aciertos" for k, v in por.items()) or "• Aún sin tests hechos."
    b = libro_actual(e)
    return (f"📚 TU PLAN DE ESTUDIO\n{metas}\n\nRama: {e['rama']}\nAsignaturas: {', '.join(e['materias'])}\n"
            f"Racha: {e.get('racha', 0)} día(s)\n\n📊 Cómo vas\n{medias}\n\n📖 Lectura: " +
            (f"«{b['t']}» pág. {b['pag']}/{b['paginas']}" if b else "sin libro (usa /libro)") +
            "\n\nÓrdenes: /clase · /clase nueva · /nota 4 5 · /libro Título | 300 | 15 · /leido 20")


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


def a_zona(texto, botones=None, canal=None):
    if PANEL_CLAVE:
        ZONA_SALIDA.put((texto, botones, canal))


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
        texto, botones, canal = ZONA_SALIDA.get()
        try:
            teclas = []
            for filas in (botones or {}).get("inline_keyboard", []):
                teclas.append([{"t": b.get("text", ""), "d": b.get("callback_data"), "u": b.get("url")}
                               for b in filas])
            trozos = _trozos_bytes(texto or "")
            ident = uuid.uuid4().hex[:10]
            for n, trozo in enumerate(trozos):
                obj = {"i": ident, "n": n, "N": len(trozos), "t": trozo, "f": ahora().strftime("%d/%m %H:%M")}
                if canal:
                    obj["c"] = canal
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
            if d.get("m") == "mentor" and d.get("t"):
                poner_en_cola(mentor_responder, (est, d["t"], d.get("r") or "auto"), 0, PRIORIDAD["tuya"])
            elif d.get("b"):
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
    if (h.hour, h.minute) >= (7, 30) and marcas.get("clase") != dia:
        marcas["clase"] = dia
        en_cola(est, None, clase_del_dia, est)
    bloque = f"{dia} {h.hour // 2}"
    if marcas.get("noticias") != bloque:
        marcas["noticias"] = bloque
        en_cola(est, None, actualizar_noticias, est)
    if h.hour >= 11 and marcas.get("mejora_webs") != dia:
        marcas["mejora_webs"] = dia
        en_cola(est, None, mejora_webs_diaria, est)
    if h.hour >= 13 and marcas.get("mejora") != dia:
        marcas["mejora"] = dia
        en_cola(est, None, mejora_diaria, est)
    bloque3 = f"{dia} {h.hour // 3}"
    if marcas.get("directores") != bloque3:
        marcas["directores"] = bloque3
        en_cola(est, None, coordinar_directores, est)
    hora_k = h.strftime("%Y-%m-%d %H")
    if marcas.get("hora") != hora_k:
        marcas["hora"] = hora_k
        en_cola(est, None, avisar_ganadores, est)
        if est.get("master", {}).get("fichas_faltan", 1):
            en_cola(est, None, revisar_fichas, est)
    if h.hour >= 9 and marcas.get("calidad") != dia:
        marcas["calidad"] = dia
        en_cola(est, None, calidad_diaria, est)
        en_cola(est, None, evaluar_experimentos, est)
        en_cola(est, None, limpiar_pendientes, est)
    if ((h.weekday() == 6 and h.hour >= 9) or not est.get("estudio", {}).get("recomendados")) and marcas.get("biblioteca") != dia:
        marcas["biblioteca"] = dia
        en_cola(est, None, recomendar_libros, est)
    if (h.hour, h.minute) >= (22, 30) and marcas.get("repaso") != dia:
        marcas["repaso"] = dia
        en_cola(est, None, mandar_repaso, est)
    if ((h.weekday() == 5 and h.hour >= 10) or not est.get("estudio", {}).get("laboratorio")) and marcas.get("laboratorio") != dia:
        marcas["laboratorio"] = dia
        en_cola(est, None, laboratorio, est)
    if h.weekday() == 2 and h.hour >= 10 and marcas.get("crecer") != dia:
        marcas["crecer"] = dia
        en_cola(est, None, plan_crecimiento, est)
    if h.weekday() == 0 and h.hour >= 10 and marcas.get("comercial") != dia:
        marcas["comercial"] = dia
        en_cola(est, None, revision_comercial, est)
    if h.hour >= 3 and marcas.get("copia") != dia:
        marcas["copia"] = dia
        en_cola(est, None, copia_diaria, est)
    if (h.hour, h.minute) >= (23, 30) and marcas.get("diario") != dia:
        marcas["diario"] = dia
        en_cola(est, None, diario_negocios, est)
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
            poner_en_cola(ejecutar_aprobada, (pid, p, est), 0, PRIORIDAD["aprobada"])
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
                vigilar_suscripciones(est)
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
