import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.update({"TELEGRAM_CHAT_ID": "1", "TELEGRAM_BOT_TOKEN": "x", "GH_TOKEN": "x", "GEMINI_API_KEY": "x"})
import motor as m
repo_files = {"ganadores/cola.json": {"propuestas": [
    {"id": "dazmond-2026-12-06-1", "estado": "revisada", "tienda_nombre": "DAZMOND & Co.", "seccion_nombre": "Hombre › Sudaderas",
     "tipo": "destacar", "demanda": [{"fuente": "Amazon · Más vendidos · Moda", "posicion": 2, "titulo": "Hanes Men's Sweatshirt",
                                      "detalle": {"valoraciones": 143168}}],
     "productos": [{"nombre": "Sudadera Maison Crest", "precio": {"valor": 46.99}, "coste": {"valor": 25.71},
                    "envio": {"valor": 8.79}, "margen_neto_usd": 8.48, "margen_neto_pct": 18.0}]},
    {"id": "dazpremiumfit-2026-12-06-1", "estado": "parada", "tienda_nombre": "DAZ Premium Fit"}]}}
escritos, enviados = {}, []
m.json_de_repo = lambda repo, ruta: json.loads(json.dumps(escritos.get(ruta) or repo_files.get(ruta))) if (escritos.get(ruta) or repo_files.get(ruta)) else None
m.escribir = lambda repo, ruta, contenido, msg: escritos.__setitem__(ruta, json.loads(contenido))
m.repo_completo = lambda n: "ivanjalda/" + n
m.tg = lambda metodo, datos: (enviados.append((metodo, datos)), {"ok": True})[1]
est = {}
n = m.avisar_ganadores(est)
assert n == 1, n
assert enviados[0][1]["reply_markup"]["inline_keyboard"][0][0]["callback_data"] == "gv:dazmond-2026-12-06-1"
print(enviados[0][1]["text"])
assert "dazmond-2026-12-06-1" in escritos["ganadores/vetos.json"]["avisadas"]
assert m.avisar_ganadores(est) == 0          # no repite
m.enviar = lambda t, b=None: enviados.append(("enviar", t))
m.boton(est, {"id": "c1", "data": "gv:dazmond-2026-12-06-1", "message": {"message_id": 5, "text": "hola"}})
assert "dazmond-2026-12-06-1" in escritos["ganadores/vetos.json"]["canceladas"]
assert any(e[0] == "editMessageText" and e[1]["text"].startswith("🚫 CANCELADA") for e in enviados)
print(m.ver_ganadores())
# directores extra
m.mis_webs = lambda: [{"repo": "dazmond-store"}]
vistos = []
m.json_de_repo = lambda repo, ruta: (vistos.append(repo), None)[1]
m.leer = lambda repo, ruta: (None, None)
m.memoria = lambda: "ivanjalda/memoria-yarvis"
m.coordinar_directores({})
assert "agente-tiendas" in vistos, vistos
print("OK pruebas YARVIS")
