"""Motor 19: junta todo en estado/INFORME.md."""
import os
from yarvis_motores import comun

NUMERO = 19
NOMBRE = "informe_yarvis"
FUNCION = "Escribe estado/INFORME.md en español sencillo con todo lo que han visto los demás motores"


def _g(ctx, motor, *ruta, defecto=None):
    d = ctx.resultados.get(motor, {}).get("datos", {})
    for k in ruta:
        if not isinstance(d, dict) or k not in d:
            return defecto
        d = d[k]
    return d


def run(ctx):
    r = ctx.resultados
    prios = _g(ctx, "aprendizaje", "prioridades", defecto=[])
    L = ["# Informe de YARVIS (motores de control)", "",
         f"Actualizado: {comun.iso()} · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.", ""]
    ok = sum(1 for v in r.values() if v.get("ok"))
    L += [f"**Motores en marcha esta vuelta:** {ok} de los {len(r)} anteriores funcionan; este informe es el motor 20 de 20.", ""]
    L += ["## Qué mirar primero (por negocio)", "", "| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |", "|---|---|---|---|---|---|---|---|"]
    caidos = _g(ctx, "salud_negocios", "por_negocio", defecto={})
    dirs = _g(ctx, "directores", "por_negocio", defecto={})
    prs = _g(ctx, "pr_abiertas", "por_negocio", defecto={})
    iss = _g(ctx, "issues", "por_negocio", defecto={})
    com = _g(ctx, "commits_negocio", "por_negocio", defecto={})
    red = _g(ctx, "publicar_redes", "valores", defecto={})
    orden = [p["negocio"] for p in prios] or comun.NOMBRES
    puntos = {p["negocio"]: p["puntos"] for p in prios}
    for n in orden:
        c = caidos.get(n, {})
        d = dirs.get(n, {})
        L.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
            n, puntos.get(n, "-"), len(c.get("fallando", [])) if c else "?",
            ("obsoleto " + comun.dias_texto(d.get("edad_horas"))) if d.get("obsoleto") else ("al día" if d.get("actualizado") else "sin archivo"),
            len(prs.get(n, [])) if n in prs else "?", len(iss.get(n, [])) if n in iss else "?",
            (str(com[n]["commits_7d"]) + ("+" if com[n]["commits_7d"] >= 100 else "")) if n in com else "?", red.get(n, "?")))
    L += ["", "## Lo que cuenta cada motor", ""]
    for m, v in sorted(r.items(), key=lambda kv: kv[1].get("numero", 99)):
        marca = "OK" if v.get("ok") else "FALLA"
        L.append(f"{v.get('numero', '?')}. **{m}** [{marca}] — {v.get('resumen', '')}")
    L += ["", "## Avisos activos", ""]
    avisos = [(m, t) for m, v in r.items() for _, t in (v.get("avisos") or [])]
    L += [f"- {t}" for _, t in avisos[:20]] or ["- Ninguno."]
    rep = _g(ctx, "fallos_repetidos", "repetidos", defecto=[])
    if rep:
        L += ["", "## Fallos que se repiten", ""] + [f"- {x['negocio']}: «{x['workflow']}» ({x['seguidos']} seguidos)" for x in rep[:10]]
    L += ["", "## Lo que han aprendido", ""]
    for m, v in sorted((_g(ctx, "aprendizaje", "motores", defecto={}) or {}).items()):
        L.append(f"- {m}: {v['aprendido']} · peso {v['peso']} · {'aporta datos nuevos' if v['informativo'] else 'sin cambios recientes'}")
    L.append("")
    ruta = os.path.join(ctx.carpeta, "estado", "INFORME.md")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return {"ok": True, "metrica": len(L), "resumen": f"Informe escrito ({len(L)} líneas) en yarvis_motores/estado/INFORME.md",
            "datos": {}, "avisos": [], "riesgo": {}, "aprendido": {}}
