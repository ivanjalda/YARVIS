"""Motor 14: mensajes repetidos o demasiados avisos (sin enviar nada)."""
import hashlib
import re
from yarvis_motores import comun

NUMERO = 14
NOMBRE = "telegram_ruido"
FUNCION = "Detecta avisos repetidos en los estados de los negocios y de YARVIS y demasiados envíos en 24 h"


def _textos(obj, salida, prof=0):
    """Busca listas llamadas avisos/alertas/mensajes con textos dentro de un JSON."""
    if prof > 6:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("avisos", "alertas", "mensajes", "telegram") and isinstance(v, list):
                for x in v:
                    if isinstance(x, str):
                        salida.append(x)
                    elif isinstance(x, dict):
                        for kk in ("texto", "mensaje", "text", "msg"):
                            if isinstance(x.get(kk), str):
                                salida.append(x[kk])
            else:
                _textos(v, salida, prof + 1)
    elif isinstance(obj, list):
        for x in obj[:200]:
            _textos(x, salida, prof + 1)


def _norm(t):
    t = re.sub(r"\d+", "#", comun.sin_acentos(t.lower()))
    return re.sub(r"\s+", " ", t).strip()[:140]


def run(ctx):
    textos, fuentes = [], 0
    for nombre, repo, _ in comun.NEGOCIOS:
        d = ctx.json_archivo(repo, "yarvis/estado.json")
        if d is not None:
            fuentes += 1
            antes = len(textos)
            _textos(d, textos)
    for a in ctx.listar("motores/estado"):
        if a.endswith(".json") and not a.endswith("_avisos.json"):
            d = ctx.local_json(a)
            if d is not None:
                fuentes += 1
                _textos(d, textos)
    cuenta = {}
    for t in textos:
        cuenta[_norm(t)] = cuenta.get(_norm(t), 0) + 1
    repetidos = {k: v for k, v in cuenta.items() if v >= 3}
    envios = ctx.local_json("motores/estado/_avisos.json", {}) or {}
    en_24h = sum(1 for v in envios.values() if (comun.horas_desde(v) or 999) < 24)
    avisos = []
    if repetidos:
        top = max(repetidos.items(), key=lambda kv: kv[1])
        avisos.append((f"ruido_repetido:{hashlib.sha1(top[0].encode()).hexdigest()[:8]}", f"Un mismo aviso aparece {top[1]} veces en los estados: «{top[0][:70]}». Conviene que no se repita."))
    if en_24h > 25:
        avisos.append((f"ruido_volumen:{en_24h//10}", f"Se enviaron {en_24h} avisos a Telegram en 24 h: es mucho ruido; hay que agruparlos."))
    mem = ctx.memoria(NOMBRE)
    return {"ok": True, "metrica": len(repetidos) + (1 if en_24h > 25 else 0),
            "resumen": f"{len(textos)} avisos leídos en {fuentes} estados; {len(repetidos)} repetidos 3+ veces; {en_24h} envíos en 24 h",
            "datos": {"repetidos": dict(sorted(repetidos.items(), key=lambda kv: -kv[1])[:8]), "envios_24h": en_24h},
            "avisos": avisos, "riesgo": {}, "aprendido": {"max_envios_24h": max(mem.get("max_envios_24h", 0), en_24h)}}
