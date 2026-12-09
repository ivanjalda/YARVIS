"""Motor 13: issues abiertas en los repos de los negocios."""
from yarvis_motores import comun

NUMERO = 13
NOMBRE = "issues"
FUNCION = "Cuenta las issues abiertas (sin pull requests) por negocio y avisa de las nuevas"


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    vistas = set(mem.get("vistas", []))
    por_neg, total, nuevas, leidos, riesgo = {}, 0, [], 0, {}
    actuales = []
    for nombre, repo, _ in comun.NEGOCIOS:
        iss = ctx.issues(repo)
        if iss is None:
            continue
        leidos += 1
        lista = []
        for i in iss:
            k = f"{repo}#{i.get('number')}"
            actuales.append(k)
            h = comun.horas_desde(i.get("created_at"))
            lista.append({"numero": i.get("number"), "titulo": (i.get("title") or "")[:90],
                          "etiquetas": [l.get("name") for l in i.get("labels", []) if isinstance(l, dict)],
                          "horas": round(h, 1) if h is not None else None})
            if k not in vistas and vistas:
                nuevas.append((nombre, i.get("number"), (i.get("title") or "")[:70]))
        por_neg[nombre] = lista
        total += len(lista)
        if lista:
            riesgo[nombre] = min(2, len(lista))
    if leidos == 0:
        return {"ok": False, "metrica": 0, "resumen": "No pude leer GitHub", "datos": {}, "avisos": []}
    avisos = [(f"issue_nueva:{n}#{num}", f"{n}: nueva incidencia #{num} «{t}».") for n, num, t in nuevas[:4]]
    return {"ok": True, "metrica": total, "resumen": f"{total} issues abiertas en {leidos} repos, {len(nuevas)} nuevas",
            "datos": {"por_negocio": por_neg}, "avisos": avisos, "riesgo": riesgo, "aprendido": {"vistas": sorted(actuales)}}
