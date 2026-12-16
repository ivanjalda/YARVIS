#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enrutador propio de IA gratis para el turno de respaldo (no depende de Claude).
Prueba en orden: Gemini -> Cloudflare Workers AI -> Groq -> OpenRouter (modelos gratis) -> Mistral.
Si una falla, se agota o no tiene llave, salta a la siguiente. Gemini admite hasta tres llaves
(GEMINI_API_KEY, GEMINI_API_KEY_2, GEMINI_API_KEY_3): si una se agota o falla, prueba la siguiente antes de saltar de servicio.
Todas se llaman con el formato compatible con OpenAI (chat/completions).
"""
import json
import os
import urllib.error
import sys
import urllib.request

# Modelos gratis de OpenRouter: se leen de respaldo/modelos_openrouter.json (o de OPENROUTER_MODELS).
# Si el archivo falta o esta roto, se usa esta lista de reserva.
_RESERVA_OPENROUTER = ["openai/gpt-oss-120b:free", "z-ai/glm-4.5-air:free",
                       "qwen/qwen3-next-80b-a3b-instruct:free"]
_ARCHIVO_OPENROUTER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modelos_openrouter.json")


def modelos_openrouter():
    """Lista configurable de modelos :free de OpenRouter (variable de entorno > JSON > reserva)."""
    env = os.environ.get("OPENROUTER_MODELS", "")
    crudos = [m.strip() for m in env.split(",")] if env.strip() else None
    if crudos is None:
        try:
            with open(_ARCHIVO_OPENROUTER, encoding="utf-8") as f:
                crudos = json.load(f).get("modelos") or []
        except Exception as e:
            print(f"[enrutador] modelos_openrouter.json no se pudo leer ({e}); uso la lista de reserva", file=sys.stderr)
            crudos = []
    out = []
    for m in crudos:
        if isinstance(m, str) and m.strip().endswith(":free") and m.strip() not in out:
            out.append(m.strip())
    return out or list(_RESERVA_OPENROUTER)


def _proveedores():
    cf_cuenta = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    return [
        ("Gemini", "GEMINI_API_KEY",
         "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
         [m.strip() for m in os.environ.get("GEMINI_MODELS", "").split(",") if m.strip()]
         + ["gemini-flash-latest", "gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-lite-latest"]),
        ("Cloudflare Workers AI", "CLOUDFLARE_AI_TOKEN",
         f"https://api.cloudflare.com/client/v4/accounts/{cf_cuenta}/ai/v1/chat/completions" if cf_cuenta else "",
         ["@cf/meta/llama-3.3-70b-instruct-fp8-fast", "@cf/meta/llama-3.1-8b-instruct"]),
        ("Groq", "GROQ_API_KEY", "https://api.groq.com/openai/v1/chat/completions",
         ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "llama-3.3-70b-versatile", "llama-3.1-8b-instant"]),
        ("OpenRouter", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1/chat/completions",
         modelos_openrouter()),
        ("Mistral", "MISTRAL_API_KEY", "https://api.mistral.ai/v1/chat/completions",
         ["mistral-small-latest"]),
    ]


# Cada IA en lo que mejor hace (TECHNOLOGY_RADAR del CEO, punto 28 de la cola).
# La preferida va primero; si falla, se agota o no tiene llave, siguen las demás en el orden de siempre.
PREFERIDA = {
    "imagenes": "Gemini",                    # entiende y describe fotos
    "rapidez": "Groq",                       # respuestas cortas y rápidas
    "calculo": "OpenRouter",                 # razonamiento y números (DeepSeek gratis)
    "traduccion": "Mistral",                 # traducción ES/EN/FR
    "chat_web": "Cloudflare Workers AI",     # chats de las webs (misma cuenta que las webs)
}
# Qué tipo es cada tarea del turno de respaldo.
TIPO_DE_TAREA = {"revision": "calculo", "publicaciones": "rapidez"}


# Llaves extra por servicio (solo Gemini tiene varias). Se prueban en este orden.
CLAVES_EXTRA = {"GEMINI_API_KEY": ("GEMINI_API_KEY_2", "GEMINI_API_KEY_3")}


def claves(clave):
    """Llaves guardadas de un servicio, sin repetir y sin vacías: la principal y sus extras."""
    out = []
    for n in (clave,) + CLAVES_EXTRA.get(clave, ()):
        v = os.environ.get(n, "").strip()
        if v and v not in out:
            out.append(v)
    return out


def orden(tarea=None):
    """Lista de proveedores con la preferida de esa tarea primero. Tarea desconocida = orden de siempre."""
    lista = _proveedores()
    tipo = TIPO_DE_TAREA.get(tarea, tarea)
    quien = PREFERIDA.get(tipo)
    if not quien:
        return lista
    if tipo == "calculo":  # modelos de razonamiento (gpt-oss, deepseek) primero dentro de OpenRouter
        lista = [(n, k, u, sorted(m, key=lambda x: not any(t in x for t in ("gpt-oss", "deepseek"))) if n == "OpenRouter" else m)
                 for n, k, u, m in lista]
    return [p for p in lista if p[0] == quien] + [p for p in lista if p[0] != quien]


def _post(url, datos, llave, espera=120):
    req = urllib.request.Request(
        url, data=json.dumps(datos).encode(), method="POST",
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + llave,
                 "User-Agent": "YARVIS-respaldo/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=espera) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read()[:300].decode("utf-8", "replace")
        except Exception:
            return e.code, ""
    except Exception as e:  # red, tiempo de espera...
        return 0, str(e)[:300]


def _get(url, llave, espera=30):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + llave,
                                                "User-Agent": "YARVIS-respaldo/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=espera) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, {}
    except Exception:
        return 0, {}


_MALOS = ("lite", "image", "tts", "audio", "live", "embed", "exp", "robotics", "whisper", "guard",
          "vision", "nano", "learnlm", "gemma", "computer", "search", "transcribe", "moderation")


def elegir_modelos(nombre, ids, ya, cuantos=3):
    """De la lista real de modelos del servicio, los mejores para texto que aún no se probaron."""
    ids = [i.split("/", 1)[1] if nombre == "Gemini" and i.startswith("models/") else i for i in ids]
    buenos = [i for i in ids if i not in ya and not any(x in i.lower() for x in _MALOS)]
    if nombre == "Gemini":
        buenos = [i for i in buenos if "flash" in i]
        buenos.sort(key=lambda n: ("preview" not in n, "latest" in n, n), reverse=True)
    elif nombre == "OpenRouter":
        buenos = [i for i in buenos if i.endswith(":free")]
    else:
        buenos.sort(key=lambda n: (any(x in n for x in ("70b", "versatile", "gpt-oss-120b", "large", "medium")), n),
                    reverse=True)
    return buenos[:cuantos]


def descubrir(nombre, url, llave, ya, falso_modelos=None):
    """Pregunta al servicio qué modelos tiene hoy (los fijos se retiran con el tiempo)."""
    if falso_modelos is not None:
        ids = falso_modelos(nombre)
    else:
        s, d = _get(url.rsplit("/chat/completions", 1)[0] + "/models", llave)
        ids = [m.get("id", "") for m in (d.get("data") or [])] if s == 200 and isinstance(d, dict) else []
    return elegir_modelos(nombre, [i for i in ids if i], set(ya))


def disponibles():
    """Nombres de las IA que tienen llave guardada (sin mostrar la llave)."""
    return [n for n, k, url, _ in _proveedores() if claves(k) and url]


# Qué IA se probaron sin éxito en la última llamada (proveedor/modelo: código). Sin llaves.
ULTIMOS_FALLOS = []


def preguntar(texto, sistema="", maximo=2500, falso=None, falso_modelos=None, tarea=None):
    """Devuelve (respuesta, 'proveedor/modelo') o (None, motivo) si ninguna respondió.
    `falso` permite pruebas en seco: una función que recibe (proveedor, modelo) y devuelve (estado, datos).
    Si los modelos fijos de un servicio ya no existen (404/400), pregunta al servicio cuáles tiene hoy.
    `tarea` (imagenes, rapidez, calculo, traduccion, chat_web, o revision/publicaciones) pone primero la IA que mejor la hace."""
    mensajes = ([{"role": "system", "content": sistema}] if sistema else []) + \
               [{"role": "user", "content": texto[:60000]}]
    fallos = ULTIMOS_FALLOS
    fallos.clear()
    for nombre, clave, url, modelos in orden(tarea):
        lista_llaves = claves(clave)
        if not lista_llaves or not url:
            fallos.append(f"{nombre}: sin llave")
            continue
        for num_llave, llave in enumerate(lista_llaves, 1):
            r = _probar(nombre, url, modelos, llave, mensajes, maximo, falso, falso_modelos, fallos,
                        f" (llave {num_llave})" if len(lista_llaves) > 1 else "")
            if r:
                return r
    return None, "; ".join(fallos)


def _probar(nombre, url, modelos, llave, mensajes, maximo, falso, falso_modelos, fallos, etiqueta=""):
    """Prueba los modelos de un servicio con UNA llave. Devuelve (respuesta, 'servicio/modelo') o None."""
    cola, probados, descubiertos, llave_mala = list(modelos), [], False, False
    while cola:
        modelo = cola.pop(0)
        probados.append(modelo)
        datos = {"model": modelo, "messages": mensajes, "temperature": 0.6, "max_tokens": maximo}
        s, d = falso(nombre, modelo) if falso else _post(url, datos, llave)
        if s == 200:
            try:
                r = (d["choices"][0]["message"]["content"] or "").strip()
            except Exception:
                r = ""
            if r:
                return r, f"{nombre}/{modelo}"
            fallos.append(f"{nombre}/{modelo}{etiqueta}: respuesta vacía")
            continue
        motivo = f" ({str(d)[:60]})" if s == 0 and d else ""
        fallos.append(f"{nombre}/{modelo}{etiqueta}: {s}{motivo}")
        if s in (400, 404):
            print(f"[enrutador] {nombre}/{modelo} no esta disponible ({s}); salto al siguiente", file=sys.stderr)
        if s in (401, 403):
            llave_mala = True
            break  # llave mala: no probar más modelos con esta llave
        # 404/400 (modelo retirado) -> siguiente modelo; 429/5xx/0 -> siguiente modelo y luego llave/servicio
        if s in (400, 404) and not cola and not descubiertos and not llave_mala:
            descubiertos = True
            nuevos = descubrir(nombre, url, llave, probados, falso_modelos)
            if nuevos:
                fallos.append(f"{nombre}: modelos de hoy {', '.join(nuevos)}")
            cola.extend(nuevos)
    return None
