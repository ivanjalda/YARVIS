"""Lanzador de los 20 motores de yarvis_motores.

    python yarvis_motores/ejecutar.py            # todos
    python yarvis_motores/ejecutar.py --solo cola # uno
Escribe yarvis_motores/estado/*.json, estado/INFORME.md, estado/avisos.json y la memoria en memoria/*.json.
Nunca envía Telegram, nunca escribe en otros repositorios.
"""
import importlib
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from yarvis_motores import comun  # noqa: E402

MODULOS = ["m01_salud_negocios", "m02_directores", "m03_ordenes", "m04_cola", "m05_cola_por_negocio",
           "m06_autorizaciones", "m07_propuestas_respaldo", "m08_registro_actividad", "m09_fallos_repetidos",
           "m10_duracion_workflows", "m11_commits_negocio", "m12_pr_abiertas", "m13_issues", "m14_telegram_ruido",
           "m15_secretos_faltantes", "m16_kits", "m17_publicar_redes", "m18_idiomas_webs",
           # el aprendizaje va antes que el informe para que el informe cuente lo último que se aprendió
           "m20_aprendizaje", "m19_informe_yarvis"]
MAX_HISTORIAL = 200
MAX_AVISOS = 12


def _guardar_compacto(ruta, datos):
    import json
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    os.replace(tmp, ruta)


def cargar_memoria(ctx):
    for m in MODULOS:
        mod = importlib.import_module("yarvis_motores." + m)
        ctx.previo[mod.NOMBRE] = comun.leer_json(os.path.join(ctx.carpeta, "memoria", mod.NOMBRE + ".json"), {}) or {}


def recoger_avisos(ctx, resultados):
    ruta = os.path.join(ctx.carpeta, "memoria", "_avisos_vistos.json")
    vistos = comun.leer_json(ruta, {}) or {}
    ahora = comun.iso()
    activos, textos = [], set()
    for nombre, res in resultados.items():
        for clave, texto in res.get("avisos") or []:
            if texto in textos:
                continue
            textos.add(texto)
            nuevo = clave not in vistos
            prev = vistos.get(clave, {})
            vistos[clave] = {"primera": prev.get("primera", ahora), "ultima": ahora}
            activos.append({"clave": clave, "motor": nombre, "texto": texto, "nuevo": nuevo, "desde": vistos[clave]["primera"]})
    # lo que dejó de estar activo se olvida a las 48 h (si vuelve, será un aviso nuevo)
    vistos = {k: v for k, v in vistos.items() if (comun.horas_desde(v.get("ultima")) or 0) < 48}
    comun.guardar_json(ruta, vistos)
    activos.sort(key=lambda a: (not a["nuevo"], a["desde"]))
    return activos[:MAX_AVISOS], len(activos)


def main(argv=None, ctx=None):
    argv = argv if argv is not None else sys.argv[1:]
    solo = argv[argv.index("--solo") + 1] if "--solo" in argv else None
    ctx = ctx or comun.Contexto()
    cargar_memoria(ctx)
    t0 = time.time()
    if not solo:
        ctx.precargar([r for _, r, _ in comun.NEGOCIOS])
    resultados, ok = {}, 0
    for m in MODULOS:
        mod = importlib.import_module("yarvis_motores." + m)
        if solo and solo not in (mod.NOMBRE, m):
            continue
        t = time.time()
        try:
            res = mod.run(ctx) or {}
            res.setdefault("ok", False)
        except Exception as e:  # un motor roto no para a los demás
            traceback.print_exc()
            res = {"ok": False, "metrica": 0, "resumen": f"Error: {type(e).__name__}: {e}"[:200], "datos": {}, "avisos": []}
        ms = int((time.time() - t) * 1000)
        res.update({"numero": mod.NUMERO, "nombre": mod.NOMBRE, "funcion": mod.FUNCION, "actualizado": comun.iso(), "ms": ms})
        res.setdefault("datos", {})
        res.setdefault("avisos", [])
        resultados[mod.NOMBRE] = res
        ctx.resultados[mod.NOMBRE] = res
        previo = ctx.previo.get(mod.NOMBRE, {})
        hist = (previo.get("historial") or []) + [{"t": res["actualizado"], "ok": bool(res["ok"]), "metrica": res.get("metrica"), "ms": ms}]
        aprendido = res.get("aprendido") if res["ok"] and "aprendido" in res else previo.get("aprendido", {})
        ctx.previo[mod.NOMBRE] = {"historial": hist[-MAX_HISTORIAL:], "aprendido": aprendido or {}}
        _guardar_compacto(os.path.join(ctx.carpeta, "memoria", mod.NOMBRE + ".json"), ctx.previo[mod.NOMBRE])
        publico = {k: v for k, v in res.items() if k != "aprendido"}
        comun.guardar_json(os.path.join(ctx.carpeta, "estado", mod.NOMBRE + ".json"), publico)
        ok += 1 if res["ok"] else 0
        print(f"{'ok ' if res['ok'] else 'FALLA'} {mod.NUMERO:>2} {mod.NOMBRE:<20} {ms:>5} ms  {res.get('resumen', '')[:110]}")
    if not solo:
        avisos, total_av = recoger_avisos(ctx, resultados)
        comun.guardar_json(os.path.join(ctx.carpeta, "estado", "avisos.json"), {
            "actualizado": comun.iso(), "total_activos": total_av, "avisos": avisos,
            "nota": "Los avisos con nuevo=true no se han dado antes; el coordinador solo debe enviar esos. Texto en español sencillo, sin datos personales."})
        comun.guardar_json(os.path.join(ctx.carpeta, "estado", "resumen.json"), {
            "actualizado": comun.iso(), "motores": len(resultados), "ok": ok, "llamadas_github": ctx.llamadas,
            "errores_github": ctx.errores_gh, "segundos": round(time.time() - t0, 1),
            "motores_lista": {n: {"ok": r["ok"], "metrica": r.get("metrica"), "resumen": r.get("resumen")} for n, r in resultados.items()}})
    print(f"\nOK {ok}/{len(resultados)} motores · {ctx.llamadas} consultas a GitHub ({ctx.errores_gh} con error) · {time.time() - t0:.1f} s")
    return 0 if ok == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
