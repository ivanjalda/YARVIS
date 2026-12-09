"""Motor 20: resume lo que ha aprendido cada motor y ajusta las prioridades de revisión."""
from yarvis_motores import comun

NUMERO = 20
NOMBRE = "aprendizaje"
FUNCION = "Resume qué recuerda cada motor, pondera cuáles aportan información y ordena los negocios por prioridad de revisión"


def _resumen_memoria(ap):
    if not ap:
        return "todavía no recuerda nada"
    partes = []
    for k, v in sorted(ap.items())[:4]:
        n = len(v) if hasattr(v, "__len__") else 1
        partes.append(f"{k} ({n})")
    return "recuerda " + ", ".join(partes)


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    pesos = dict(mem.get("pesos", {}))
    hist_riesgo = dict(mem.get("riesgo_negocio", {}))
    motores = {}
    for nombre, prev in sorted(ctx.previo.items()):
        if nombre == NOMBRE:
            continue
        h = prev.get("historial", []) or []
        ult = h[-10:]
        valores = [x.get("metrica") for x in ult if isinstance(x.get("metrica"), (int, float))]
        informativo = len(set(valores)) > 1
        if len(ult) >= 3:
            p = pesos.get(nombre, 1.0)
            pesos[nombre] = round(min(1.5, p + 0.1) if informativo else max(0.3, p - 0.05), 2)
        pesos.setdefault(nombre, 1.0)
        oks = [1 if x.get("ok") else 0 for x in h]
        tendencia = None
        if len(valores) >= 6:
            mitad = len(valores) // 2
            tendencia = round(sum(valores[mitad:]) / (len(valores) - mitad) - sum(valores[:mitad]) / mitad, 2)
        ms = [x.get("ms") for x in h if isinstance(x.get("ms"), (int, float))]
        motores[nombre] = {"vueltas": len(h), "acierto": round(sum(oks) / len(oks), 2) if oks else None,
                           "ms_medio": round(sum(ms) / len(ms)) if ms else None, "informativo": informativo,
                           "tendencia": tendencia, "peso": pesos[nombre], "aprendido": _resumen_memoria(prev.get("aprendido", {}))}
    # puntos de riesgo por negocio con los pesos aprendidos
    puntos, motivos = {n: 0.0 for n in comun.NOMBRES}, {n: [] for n in comun.NOMBRES}
    for mnombre, res in ctx.resultados.items():
        for n, v in (res.get("riesgo") or {}).items():
            if n in puntos and v:
                aporte = v * pesos.get(mnombre, 1.0)
                puntos[n] += aporte
                motivos[n].append((aporte, mnombre))
    orden = sorted(comun.NOMBRES, key=lambda n: -puntos[n])
    prioridades = []
    for i, n in enumerate(orden):
        antes = hist_riesgo.get(n, puntos[n])
        hist_riesgo[n] = round(0.6 * antes + 0.4 * puntos[n], 2)   # media que va aprendiendo
        cada = 2 if (i < 4 and puntos[n] > 0) else (6 if puntos[n] > 0 else 24)
        prioridades.append({"negocio": n, "puntos": round(puntos[n], 1), "riesgo_suavizado": hist_riesgo[n],
                            "revisar_cada_horas": cada,
                            "por_que": [m for _, m in sorted(motivos[n], reverse=True)[:3]]})
    sin_info = [m for m, v in motores.items() if not v["informativo"] and v["vueltas"] >= 10]
    return {"ok": True, "metrica": len(motores),
            "resumen": f"{len(motores)} motores con memoria; primeros en prioridad: " + ", ".join(p['negocio'] for p in prioridades[:3]),
            "datos": {"motores": motores, "prioridades": prioridades, "motores_sin_cambios_en_10_vueltas": sin_info},
            "avisos": [], "riesgo": {}, "aprendido": {"pesos": pesos, "riesgo_negocio": hist_riesgo}}
