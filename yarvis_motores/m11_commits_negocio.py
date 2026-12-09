"""Motor 11: actividad (commits) por negocio."""
from yarvis_motores import comun

NUMERO = 11
NOMBRE = "commits_negocio"
FUNCION = "Cuenta commits de los últimos 7 días por negocio, quién los hace y aprende el ritmo normal de cada uno"


def _es_robot(c):
    a = (c.get("author") or {}).get("login", "") or ""
    n = ((c.get("commit") or {}).get("author") or {}).get("name", "") or ""
    return a.endswith("[bot]") or "yarvis" in n.lower() or "github-actions" in n.lower() or "bot" == a.lower()[-3:]


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    ritmo = dict(mem.get("ritmo_7d", {}))
    por_neg, quietos, avisos, riesgo, leidos = {}, [], [], {}, 0
    for nombre, repo, _ in comun.NEGOCIOS:
        cs = ctx.commits(repo, 7)
        if cs is None:
            continue
        leidos += 1
        robots = sum(1 for c in cs if _es_robot(c))
        ult = max(((c.get("commit") or {}).get("author", {}).get("date", "") for c in cs), default="")
        h = comun.horas_desde(ult) if ult else None
        normal = ritmo.get(nombre, len(cs))
        ritmo[nombre] = round(0.8 * normal + 0.2 * len(cs), 1)
        por_neg[nombre] = {"commits_7d": len(cs), "automaticos": robots, "personas_o_conversacion": len(cs) - robots,
                           "ultimo": ult or None, "horas_desde_ultimo": round(h, 1) if h is not None else None,
                           "ritmo_normal_7d": ritmo[nombre]}
        if len(cs) == 0:
            quietos.append(nombre)
            riesgo[nombre] = riesgo.get(nombre, 0) + 2
            avisos.append((f"sin_commits:{nombre}", f"{nombre}: ningún cambio en su repositorio en 7 días."))
        elif normal >= 10 and len(cs) < normal / 4:
            riesgo[nombre] = riesgo.get(nombre, 0) + 1
    if leidos == 0:
        return {"ok": False, "metrica": 0, "resumen": "No pude leer GitHub", "datos": {}, "avisos": []}
    total = sum(v["commits_7d"] for v in por_neg.values())
    return {"ok": True, "metrica": total, "resumen": f"{total} commits en 7 días; {len(quietos)} negocios sin cambios",
            "datos": {"por_negocio": por_neg}, "avisos": avisos[:3], "riesgo": riesgo, "aprendido": {"ritmo_7d": ritmo}}
