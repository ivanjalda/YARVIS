#!/usr/bin/env python3
"""Ejecuta los motores de YARVIS que toca, guarda su resultado y avisa solo de lo nuevo.

Uso: python motores/ejecutar.py [--seco] [--todos] [--solo NOMBRE] [--carpeta RUTA]
"""
import argparse
import importlib.util
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from motores import comun  # noqa: E402

CAMPOS = ("NOMBRE", "FUNCION", "METRICA", "CADA_HORAS")


def cargar(carpeta):
    motores, errores = [], []
    for archivo in sorted(os.listdir(carpeta)):
        if not (archivo.startswith("m_") and archivo.endswith(".py")):
            continue
        ruta = os.path.join(carpeta, archivo)
        try:
            spec = importlib.util.spec_from_file_location("motores_" + archivo[:-3], ruta)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            falta = [c for c in CAMPOS if not hasattr(mod, c)] + ([] if callable(getattr(mod, "run", None)) else ["run"])
            if falta:
                errores.append(f"{archivo}: le falta {', '.join(falta)}")
                continue
            motores.append(mod)
        except Exception as e:
            errores.append(f"{archivo}: no carga ({e.__class__.__name__}: {e})")
    nombres = [m.NOMBRE for m in motores]
    dup = sorted({n for n in nombres if nombres.count(n) > 1})
    if dup:
        errores.append("nombres repetidos: " + ", ".join(dup))
    return motores, errores


def toca(mod, estado, todos):
    if todos:
        return True
    ultima = comun.desde_iso((estado or {}).get("ultima", ""))
    if not ultima:
        return True
    horas = max(float(getattr(mod, "CADA_HORAS", 1) or 1), 0.25)
    return (comun.ahora() - ultima).total_seconds() >= horas * 3600 - 300


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seco", action="store_true")
    ap.add_argument("--todos", action="store_true")
    ap.add_argument("--solo", default="")
    ap.add_argument("--carpeta", default=os.path.join(comun.RAIZ, "motores"))
    a = ap.parse_args(argv)
    seco = a.seco or comun.env("SECO") in ("1", "true", "si", "sí")

    motores, errores_carga = cargar(a.carpeta)
    comun.CACHE_ACTIVA = True
    resumen_ruta = os.path.join(comun.ESTADO, "resumen.json")
    previo = comun.leer_json(resumen_ruta, {}) or {}
    previos_fallan = set(previo.get("fallan", []))
    ctx = {"seco": seco, "repo": comun.env("GITHUB_REPOSITORY", "ivanjalda/YARVIS")}

    for mod in motores:
        if a.solo and mod.NOMBRE != a.solo:
            continue
        ruta = os.path.join(comun.ESTADO, mod.NOMBRE + ".json")
        est = comun.leer_json(ruta, {}) or {}
        if not toca(mod, est, a.todos or bool(a.solo)):
            continue
        t0 = time.time()
        try:
            res = mod.run(dict(ctx)) or {}
            ok = bool(res.get("ok", False))
            detalle = str(res.get("detalle", ""))[:500]
            metrica = res.get("metrica")
            for aviso in res.get("avisos", []) or []:
                comun.avisar(f"🤖 YARVIS · {mod.NOMBRE}: {aviso}", seco)
        except Exception as e:
            ok, metrica = False, None
            detalle = f"error: {e.__class__.__name__}: {e}"[:500]
            traceback.print_exc()
        if not ok and comun.CUPO_AGOTADO:
            # No es un fallo del motor: GitHub no deja más consultas esta hora. Se repite en la próxima pasada.
            print("ESPERA " + mod.NOMBRE + " · cupo de GitHub agotado; se repite en la próxima pasada")
            continue
        est.update({
            "nombre": mod.NOMBRE, "funcion": mod.FUNCION, "metrica_que_mide": mod.METRICA,
            "cada_horas": mod.CADA_HORAS, "ultima": comun.iso(), "ok": ok, "metrica": metrica,
            "detalle": detalle, "segundos": round(time.time() - t0, 1),
        })
        hist = (est.get("historial") or [])[-29:]
        hist.append({"t": est["ultima"], "ok": ok, "metrica": metrica})
        est["historial"] = hist
        comun.guardar_json(ruta, est)
        print(("OK  " if ok else "FALLA ") + mod.NOMBRE + " · " + detalle[:150])

    # Resumen de todos los motores registrados
    filas, fallan = [], []
    for mod in motores:
        est = comun.leer_json(os.path.join(comun.ESTADO, mod.NOMBRE + ".json"), {}) or {}
        filas.append({"nombre": mod.NOMBRE, "funcion": mod.FUNCION, "ok": est.get("ok"),
                      "ultima": est.get("ultima"), "metrica": est.get("metrica")})
        if est.get("ok") is False:
            fallan.append(mod.NOMBRE)
    resumen = {"fecha": comun.iso(), "total": len(motores),
               "funcionando": sum(1 for f in filas if f["ok"]), "fallan": sorted(fallan),
               "errores_carga": errores_carga, "motores": filas}
    comun.guardar_json(resumen_ruta, resumen)

    nuevos = sorted(set(fallan) - previos_fallan)
    vuelven = sorted(previos_fallan - set(fallan))
    if nuevos:
        comun.avisar("⚠️ YARVIS: motores con fallo nuevo: " + ", ".join(nuevos), seco)
    if vuelven:
        comun.avisar("✅ YARVIS: vuelven a funcionar: " + ", ".join(vuelven), seco)
    if errores_carga:
        comun.avisar("⚠️ YARVIS: motores que no cargan: " + "; ".join(errores_carga)[:500], seco)
    print(f"Motores: {resumen['funcionando']}/{resumen['total']} funcionando")
    return 0


if __name__ == "__main__":
    sys.exit(main())
