"""Motor 12: pull requests abiertas en los repos y su antigüedad."""
from yarvis_motores import comun

NUMERO = 12
NOMBRE = "pr_abiertas"
FUNCION = "Lista las pull requests abiertas de los 16 negocios con su antigüedad; las viejas pasan a riesgo"
VIEJA_H = 72


def run(ctx):
    por_neg, total, viejas, leidos, riesgo, avisos = {}, 0, [], 0, {}, []
    for nombre, repo, _ in comun.NEGOCIOS:
        prs = ctx.pulls(repo)
        if prs is None:
            continue
        leidos += 1
        lista = []
        for p in prs:
            h = comun.horas_desde(p.get("created_at"))
            lista.append({"numero": p.get("number"), "titulo": (p.get("title") or "")[:90], "borrador": bool(p.get("draft")),
                          "horas": round(h, 1) if h is not None else None})
            if h is not None and h > VIEJA_H:
                viejas.append((nombre, p.get("number"), h))
        por_neg[nombre] = lista
        total += len(lista)
        n_viejas = sum(1 for x in lista if (x["horas"] or 0) > VIEJA_H)
        if n_viejas:
            riesgo[nombre] = min(3, n_viejas)
    if leidos == 0:
        return {"ok": False, "metrica": 0, "resumen": "No pude leer GitHub", "datos": {}, "avisos": []}
    if viejas:
        mas = max(viejas, key=lambda x: x[2])
        avisos.append((f"pr_viejas:{len(viejas)}", f"Hay {len(viejas)} pull request(s) abiertas desde hace más de 3 días (la más antigua: {mas[0]} #{mas[1]}, {comun.dias_texto(mas[2])})."))
    return {"ok": True, "metrica": total, "resumen": f"{total} pull requests abiertas, {len(viejas)} con más de 3 días",
            "datos": {"por_negocio": por_neg}, "avisos": avisos, "riesgo": riesgo, "aprendido": {}}
