"""Motor 9: workflows que fallan 3 o más veces seguidas."""
from yarvis_motores import comun

NUMERO = 9
NOMBRE = "fallos_repetidos"
FUNCION = "Detecta procesos con 3+ fallos seguidos y recuerda desde cuándo fallan"
UMBRAL = 3


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    desde = dict(mem.get("desde", {}))
    rep, avisos, riesgo, leidos = [], [], {}, 0
    for nombre, repo, _ in comun.NEGOCIOS:
        runs = ctx.runs(repo)
        if runs is None:
            continue
        leidos += 1
        for (wid, wname), lista in comun.por_workflow(comun.runs_principales(runs)).items():
            if wname == "pages build and deployment":
                continue
            racha = 0
            for r in lista:
                if r.get("conclusion") in comun.MALOS:
                    racha += 1
                elif r.get("conclusion") in ("cancelled", "skipped"):
                    continue
                else:
                    break
            if racha >= UMBRAL:
                k = f"{repo}|{wname}"
                desde.setdefault(k, comun.iso())
                rep.append({"negocio": nombre, "workflow": wname, "seguidos": racha,
                            "primer_fallo_visto": lista[racha - 1].get("created_at"), "url": lista[0].get("html_url")})
                riesgo[nombre] = riesgo.get(nombre, 0) + 3
                avisos.append((f"fallos_seguidos:{k}", f"{nombre}: «{wname}» lleva {racha} fallos seguidos."))
    activos = {f"{comun.repo_de(r['negocio'])}|{r['workflow']}" for r in rep}
    desde = {k: v for k, v in desde.items() if k in activos}
    if leidos == 0:
        return {"ok": False, "metrica": 0, "resumen": "No pude leer GitHub", "datos": {}, "avisos": []}
    return {"ok": True, "metrica": len(rep), "resumen": f"{len(rep)} procesos con {UMBRAL}+ fallos seguidos en {leidos} repos",
            "datos": {"repetidos": rep}, "avisos": avisos[:6], "riesgo": riesgo, "aprendido": {"desde": desde}}
