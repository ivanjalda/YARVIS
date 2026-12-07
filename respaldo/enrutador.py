#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enrutador propio de IA gratis para el turno de respaldo (no depende de Claude).
Prueba en orden: Gemini -> Cloudflare Workers AI -> Groq -> OpenRouter (modelos gratis) -> Mistral.
Si una falla, se agota o no tiene llave, salta a la siguiente. Una sola cuenta por servicio.
Todas se llaman con el formato compatible con OpenAI (chat/completions).
"""
import json
import os
import urllib.error
import urllib.request


def _proveedores():
    cf_cuenta = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    return [
        ("Gemini", "GEMINI_API_KEY",
         "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
         ["gemini-flash-latest", "gemini-2.5-flash", "gemini-2.0-flash"]),
        ("Cloudflare Workers AI", "CLOUDFLARE_AI_TOKEN",
         f"https://api.cloudflare.com/client/v4/accounts/{cf_cuenta}/ai/v1/chat/completions" if cf_cuenta else "",
         ["@cf/meta/llama-3.3-70b-instruct-fp8-fast", "@cf/meta/llama-3.1-8b-instruct"]),
        ("Groq", "GROQ_API_KEY", "https://api.groq.com/openai/v1/chat/completions",
         ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]),
        ("OpenRouter", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1/chat/completions",
         ["deepseek/deepseek-chat-v3-0324:free", "qwen/qwen3-235b-a22b:free",
          "meta-llama/llama-3.3-70b-instruct:free"]),
        ("Mistral", "MISTRAL_API_KEY", "https://api.mistral.ai/v1/chat/completions",
         ["mistral-small-latest"]),
    ]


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


def disponibles():
    """Nombres de las IA que tienen llave guardada (sin mostrar la llave)."""
    return [n for n, k, url, _ in _proveedores() if os.environ.get(k, "").strip() and url]


def preguntar(texto, sistema="", maximo=2500, falso=None):
    """Devuelve (respuesta, 'proveedor/modelo') o (None, motivo) si ninguna respondió.
    `falso` permite pruebas en seco: una función que recibe (proveedor, modelo) y devuelve (estado, datos)."""
    mensajes = ([{"role": "system", "content": sistema}] if sistema else []) + \
               [{"role": "user", "content": texto[:60000]}]
    fallos = []
    for nombre, clave, url, modelos in _proveedores():
        llave = os.environ.get(clave, "").strip()
        if not llave or not url:
            fallos.append(f"{nombre}: sin llave")
            continue
        for modelo in modelos:
            datos = {"model": modelo, "messages": mensajes, "temperature": 0.6, "max_tokens": maximo}
            s, d = falso(nombre, modelo) if falso else _post(url, datos, llave)
            if s == 200:
                try:
                    r = (d["choices"][0]["message"]["content"] or "").strip()
                except Exception:
                    r = ""
                if r:
                    return r, f"{nombre}/{modelo}"
                fallos.append(f"{nombre}/{modelo}: respuesta vacía")
                continue
            fallos.append(f"{nombre}/{modelo}: {s}")
            if s in (401, 403):
                break  # llave mala: no probar más modelos de este servicio
            # 404/400 (modelo retirado) -> siguiente modelo; 429/5xx/0 -> siguiente modelo y luego servicio
    return None, "; ".join(fallos)
