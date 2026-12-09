"""Motor 10: tiempos de los workflows y los que se alargan."""
from yarvis_motores import comun

NUMERO = 10
NOMBRE = "duracion_workflows"
FUNCION = "Mide cuánto tarda cada proceso, guarda su tiempo normal y avisa de los que se alargan"


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    base = dict(mem.get("tiempos", {}))   # clave -> últimas duraciones (segundos)
    lentos, total, avisos, riesgo, leidos = [], 0, [], {}, 0
    for nombre, repo, _ in comun.NEGOCIOS:
        runs = ctx.runs(repo)
        if runs is None:
            continue
        leidos += 1
        for (wid, wname), lista in comun.por_workflow(comun.runs_principales(runs)).items():
            if wname == "pages build and deployment":
                continue
            ds = [comun.duracion_s(r) for r in lista if r.get("conclusion") == "success"]
            ds = [d for d in ds if d is not None]
            if len(ds) < 2:
                continue
            total += 1
            k = f"{repo}|{wname}"
            reciente = comun.mediana(ds[:3])
            viejo = comun.mediana(base.get(k) or ds[3:] or ds)
            if viejo and reciente > 1.5 * viejo and reciente - viejo > 60:
                lentos.append({"negocio": nombre, "workflow": wname, "normal_s": round(viejo), "ahora_s": round(reciente)})
                riesgo[nombre] = riesgo.get(nombre, 0) + 1
                avisos.append((f"workflow_lento:{k}", f"{nombre}: «{wname}» tarda {round(reciente/60,1)} min y lo normal eran {round(viejo/60,1)} min."))
            # aprende el tiempo normal: mezcla lo guardado con lo nuevo (hasta 30 valores)
            base[k] = (base.get(k, []) + ds[:3])[-30:]
    if leidos == 0:
        return {"ok": False, "metrica": 0, "resumen": "No pude leer GitHub", "datos": {}, "avisos": []}
    return {"ok": True, "metrica": len(lentos), "resumen": f"{len(lentos)} procesos más lentos de lo normal de {total} medidos",
            "datos": {"alargados": lentos, "medidos": total}, "avisos": avisos[:4], "riesgo": riesgo, "aprendido": {"tiempos": base}}
