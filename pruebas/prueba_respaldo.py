#!/usr/bin/env python3
"""Pruebas en seco del turno de respaldo (sin red ni IA reales)."""
import json, os, sys, tempfile
from datetime import datetime, timezone, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "respaldo"))
import enrutador, turno

fallos = 0
def ok(cond, nombre):
    global fallos
    print(("✅ " if cond else "❌ ") + nombre)
    fallos += 0 if cond else 1

for k in ("GEMINI_API_KEY", "CLOUDFLARE_AI_TOKEN", "CLOUDFLARE_ACCOUNT_ID", "GROQ_API_KEY", "OPENROUTER_API_KEY", "MISTRAL_API_KEY"):
    os.environ.pop(k, None)

# 1. Sin llaves: no responde nadie y no rompe
r, q = enrutador.preguntar("hola", falso=lambda p, m: (200, {}))
ok(r is None and "sin llave" in q, "sin llaves no responde y explica por qué")

# 2. Orden: Gemini agotado -> salta a Cloudflare si tiene cuenta y token
os.environ.update(GEMINI_API_KEY="x", CLOUDFLARE_AI_TOKEN="y", CLOUDFLARE_ACCOUNT_ID="z", GROQ_API_KEY="w")
vistos = []
def falso(p, m):
    vistos.append(p)
    return (429, "agotado") if p == "Gemini" else (200, {"choices": [{"message": {"content": "hola " + p}}]})
r, q = enrutador.preguntar("hola", falso=falso)
ok(q.startswith("Cloudflare Workers AI") and vistos[0] == "Gemini", "si Gemini se agota pasa a Cloudflare")

# 3. Llave mala (401) no repite modelos del mismo servicio
vistos.clear()
r, q = enrutador.preguntar("hola", falso=lambda p, m: (vistos.append(p), (401, "") if p != "Groq" else (200, {"choices": [{"message": {"content": "ok"}}]}))[1])
ok(vistos.count("Gemini") == 1 and q.startswith("Groq"), "llave mala salta al siguiente servicio")

# 4. Cloudflare sin cuenta queda fuera
os.environ.pop("CLOUDFLARE_ACCOUNT_ID")
ok("Cloudflare Workers AI" not in enrutador.disponibles(), "Cloudflare sin cuenta no se usa")

# 4b. Modelos fijos retirados (404): pregunta al servicio cuáles tiene hoy y usa uno bueno
os.environ.update(GEMINI_API_KEY="x")
for k in ("CLOUDFLARE_AI_TOKEN", "GROQ_API_KEY"):
    os.environ.pop(k, None)
vistos = []
def falso404(p, m):
    vistos.append(m)
    return (200, {"choices": [{"message": {"content": "ok"}}]}) if m == "gemini-3-flash" else (404, "no existe")
r, q = enrutador.preguntar("hola", falso=falso404, falso_modelos=lambda p: [
    "models/gemini-3-flash", "models/gemini-3-flash-lite", "models/gemini-3-flash-image", "models/text-embedding-005"])
ok(q == "Gemini/gemini-3-flash" and "gemini-3-flash-lite" not in vistos, "si retiran los modelos, encuentra el de hoy (sin lite/imagen)")
ok(enrutador.elegir_modelos("OpenRouter", ["a/b", "a/c:free"], set()) == ["a/c:free"], "OpenRouter solo modelos gratis")
os.environ.update(CLOUDFLARE_AI_TOKEN="y", GROQ_API_KEY="w")

# 5. Prueba en seco completa: archivo creado, llave oculta, precio marcado
with tempfile.TemporaryDirectory() as d:
    negocios = json.load(open(os.path.join(os.path.dirname(turno.__file__), "negocios.json")))["negocios"]
    ruta, hubo = turno.trabajar("revision", negocios[0], d, seco=True)
    t = open(ruta, encoding="utf-8").read()
    ok(hubo and os.path.exists(ruta), "crea la propuesta en su carpeta del día")
    ok("sk_live_ABCDEF" not in t and "[OCULTO]" in t, "oculta cualquier llave")
    ok("⚠️ REVISAR" in t, "marca las líneas que hablan de precio")
    ok("SIN REVISAR" in t and "no es Claude" in t, "avisa de que es borrador sin revisar")

# 6. Rotación: en 30 horas pasan todos los negocios y las dos tareas
negocios = json.load(open(os.path.join(os.path.dirname(turno.__file__), "negocios.json")))["negocios"]
base = datetime(2026, 12, 8, 0, tzinfo=timezone.utc)
vist = {turno.elegir(base + timedelta(hours=h), negocios) [1]["nombre"] for h in range(30)}
tareas = {turno.elegir(base + timedelta(hours=h), negocios)[0] for h in range(4)}
ok(len(vist) == len(negocios) and tareas == {"revision", "publicaciones"}, "rota por todos los negocios y tareas")
ok(all("aurora" not in n["nombre"].lower() for n in negocios), "Aurora Alma fuera (solo seguridad)")

# 7. Cada IA en lo que mejor hace (punto 28), y si la preferida falla, siguen las demás
os.environ.update(GEMINI_API_KEY="x", CLOUDFLARE_AI_TOKEN="y", CLOUDFLARE_ACCOUNT_ID="z", GROQ_API_KEY="w",
                  OPENROUTER_API_KEY="o", MISTRAL_API_KEY="m")
primera = lambda t: enrutador.orden(t)[0][0]
ok(primera("imagenes") == "Gemini" and primera("rapidez") == "Groq" and primera("calculo") == "OpenRouter"
   and primera("traduccion") == "Mistral" and primera("chat_web") == "Cloudflare Workers AI", "cada tarea va primero a su IA")
ok(primera(None) == "Gemini" and len(enrutador.orden("traduccion")) == 5, "sin tarea, orden de siempre y ninguna IA se pierde")
ok(any(t in enrutador.orden("calculo")[0][3][0] for t in ("gpt-oss", "deepseek")), "cálculo empieza por un modelo de razonamiento (gpt-oss/DeepSeek)")
ok(primera("revision") == "OpenRouter" and primera("publicaciones") == "Groq", "las tareas del turno usan su tipo")
vistos = []
def falso_tr(p, m):
    vistos.append(p)
    return (429, "agotado") if p == "Mistral" else (200, {"choices": [{"message": {"content": "ok"}}]})
r, q = enrutador.preguntar("hola", falso=falso_tr, tarea="traduccion")
ok(vistos[0] == "Mistral" and q.startswith("Gemini"), "si la preferida se agota, salta a la siguiente")

# Rotación de llaves de Gemini: si la 1 y la 2 se agotan, responde la 3 (sin saltar de servicio)
for k in ("GROQ_API_KEY", "CLOUDFLARE_AI_TOKEN", "OPENROUTER_API_KEY", "MISTRAL_API_KEY"):
    os.environ.pop(k, None)
os.environ.update(GEMINI_API_KEY="k1", GEMINI_API_KEY_2="k2", GEMINI_API_KEY_3="k3")
usadas = []
def post_falso(url, datos, llave):
    usadas.append(llave)
    return (200, {"choices": [{"message": {"content": "ok"}}]}) if llave == "k3" else (429, "agotado")
_orig_post = enrutador._post
enrutador._post = post_falso
r, q = enrutador.preguntar("hola")
enrutador._post = _orig_post
orden_usado = [x for i, x in enumerate(usadas) if x not in usadas[:i]]
ok(r == "ok" and q.startswith("Gemini") and orden_usado == ["k1", "k2", "k3"], "rota GEMINI_API_KEY, _2 y _3 en orden")
ok(enrutador.claves("GEMINI_API_KEY") == ["k1", "k2", "k3"] and enrutador.claves("GROQ_API_KEY") == [], "claves() lista solo las guardadas")
for k in ("GEMINI_API_KEY", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3"):
    os.environ.pop(k, None)

# Turnos perdidos: con una propuesta de hace 5 h se hacen 3 turnos; con una de hace 10 min, 1
with tempfile.TemporaryDirectory() as tmp:
    ahora = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)  # 13:00 Madrid
    os.makedirs(os.path.join(tmp, "2026-12-09"))
    ok(turno.turnos_perdidos(tmp, ahora) == 1, "sin propuestas recientes no inventa turnos")
    open(os.path.join(tmp, "2026-12-09", "0800-x-revision.md"), "w").write("x")
    ok(turno.turnos_perdidos(tmp, ahora) == 3, "5 h sin propuesta: recupera 2 turnos más (3 en total)")
    open(os.path.join(tmp, "2026-12-09", "1250-y-publicaciones.md"), "w").write("y")
    ok(turno.turnos_perdidos(tmp, ahora) == 1, "propuesta reciente: solo el turno de ahora")

# 6. Modelos de OpenRouter configurables y robustos
lista = enrutador.modelos_openrouter()
ok(lista and all(m.endswith(":free") for m in lista), "OpenRouter: lista del JSON, solo :free")
ok(not any(x in " ".join(lista) for x in ("deepseek-chat-v3-0324", "qwen3-235b-a22b", "llama-3.3-70b-instruct:free")), "OpenRouter: ya no usa los 3 modelos retirados")
os.environ["OPENROUTER_MODELS"] = "x/uno:free, y/dos:free, z/sin-gratis"
ok(enrutador.modelos_openrouter() == ["x/uno:free", "y/dos:free"], "OpenRouter: OPENROUTER_MODELS manda y descarta lo que no es :free")
del os.environ["OPENROUTER_MODELS"]
os.environ["OPENROUTER_API_KEY"] = "o"
vistos = []
def f404(p, m):
    vistos.append(m)
    return (200, {"choices": [{"message": {"content": "ok"}}]}) if m == lista[-1] else (404, "retirado")
r, q = enrutador.preguntar("hola", falso=f404)
ok(q == "OpenRouter/" + lista[-1] and vistos == lista, "OpenRouter: 404 salta al siguiente modelo hasta dar con uno vivo")
os.environ.pop("OPENROUTER_API_KEY", None)

print("\nFALLOS:", fallos)
sys.exit(1 if fallos else 0)
