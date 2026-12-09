"""Motor 1: último éxito y último fallo de cada workflow de los 16 negocios."""
from yarvis_motores import comun

NUMERO = 1
NOMBRE = "salud_negocios"
FUNCION = "Último éxito y último fallo de cada workflow de los 16 negocios; aprende cuáles fallan de forma intermitente"


def run(ctx):
    previo = ctx.memoria(NOMBRE)
    fallando_antes = set(previo.get("fallando", []))
    por_neg, fallando, sin_lectura, riesgo = {}, [], [], {}
    intermit = dict(previo.get("tasa_fallo", {}))
    for nombre, repo, _ in comun.NEGOCIOS:
        runs = ctx.runs(repo)
        if runs is None:
            sin_lectura.append(nombre)
            continue
        wfs = []
        for (wid, wname), lista in comun.por_workflow(comun.runs_principales(runs)).items():
            if wname == "pages build and deployment":
                continue
            ok = next((r for r in lista if r.get("conclusion") == "success"), None)
            mal = next((r for r in lista if r.get("conclusion") in comun.MALOS), None)
            ultimo = lista[0]
            falla = ultimo.get("conclusion") in comun.MALOS
            clave = f"{repo}|{wname}"
            tasa = sum(1 for r in lista if r.get("conclusion") in comun.MALOS) / len(lista)
            intermit[clave] = round(tasa, 2)
            wfs.append({"workflow": wname, "ultimo": ultimo.get("conclusion"),
                        "ultimo_exito": ok.get("created_at") if ok else None,
                        "ultimo_fallo": mal.get("created_at") if mal else None, "falla_ahora": falla,
                        "tasa_fallo": round(tasa, 2)})
            if falla:
                fallando.append(clave)
                riesgo[nombre] = riesgo.get(nombre, 0) + 3
        por_neg[nombre] = {"workflows": len(wfs), "fallando": [w["workflow"] for w in wfs if w["falla_ahora"]],
                           "detalle": wfs}
    if len(sin_lectura) == len(comun.NEGOCIOS):
        return {"ok": False, "metrica": 0, "resumen": "No pude leer GitHub", "datos": {}, "avisos": []}
    avisos = []
    for k in sorted(set(fallando) - fallando_antes):
        repo, wf = k.split("|", 1)
        avisos.append((f"wf_cae:{k}", f"{comun.negocio_de_repo(repo)}: el proceso «{wf}» ha fallado en su última vuelta."))
    for k in sorted(fallando_antes - set(fallando)):
        repo, wf = k.split("|", 1)
        avisos.append((f"wf_ok:{k}", f"{comun.negocio_de_repo(repo)}: «{wf}» vuelve a funcionar."))
    total = sum(v["workflows"] for v in por_neg.values())
    return {"ok": True, "metrica": len(fallando),
            "resumen": f"{len(fallando)} procesos en fallo de {total} revisados en {len(por_neg)} negocios",
            "datos": {"por_negocio": por_neg, "sin_lectura": sin_lectura},
            "avisos": avisos[:6], "riesgo": riesgo,
            "aprendido": {"fallando": sorted(fallando), "tasa_fallo": intermit}}
