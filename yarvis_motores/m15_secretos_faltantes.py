"""Motor 15: secretos (solo nombres) que usan los workflows frente a lo que consta en autorizaciones."""
import re
from concurrent.futures import ThreadPoolExecutor
from yarvis_motores import comun

NUMERO = 15
NOMBRE = "secretos_faltantes"
FUNCION = "Lista los nombres de secretos que usa cada repo y cuáles constan como pendientes en autorizaciones.md (nunca valores)"
RE_SEC = re.compile(r"secrets\.([A-Za-z0-9_]+)")
RE_NOMBRE = re.compile(r"\b([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)\b")
IGNORAR = {"GITHUB_TOKEN"}


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    cache = dict(mem.get("por_sha", {}))   # sha del workflow -> secretos que usa
    aut = ctx.local("noche/autorizaciones.md") or ""
    constan = set(RE_NOMBRE.findall(aut))
    por_neg, riesgo, leidos, nuevos_sha, pendientes_total = {}, {}, 0, {}, 0
    # pide en paralelo solo los workflows que han cambiado desde la última vuelta
    faltan = []
    for _n, repo, _ in comun.NEGOCIOS:
        for ruta, sha in (ctx.arbol(repo) or {}).items():
            if ruta.startswith(".github/workflows/") and ruta.endswith((".yml", ".yaml")) and sha not in cache:
                faltan.append((repo, ruta))
    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(lambda rr: ctx.archivo(*rr), faltan))
    for nombre, repo, _ in comun.NEGOCIOS:
        arbol = ctx.arbol(repo)
        if arbol is None:
            continue
        leidos += 1
        usados = {}
        for ruta, sha in arbol.items():
            if not (ruta.startswith(".github/workflows/") and ruta.endswith((".yml", ".yaml"))):
                continue
            if sha in cache:
                secs = cache[sha]
            else:
                t = ctx.archivo(repo, ruta)
                if t is None:
                    continue
                secs = sorted(set(RE_SEC.findall(t)) - IGNORAR)
            nuevos_sha[sha] = secs
            for s in secs:
                usados.setdefault(s, []).append(ruta.split("/")[-1])
        pendientes = sorted(s for s in usados if s in constan)
        por_neg[nombre] = {"usados": sorted(usados), "constan_como_pendientes": pendientes,
                           "workflows_que_los_usan": {s: sorted(set(v))[:4] for s, v in usados.items() if s in constan}}
        pendientes_total += len(pendientes)
        if pendientes:
            riesgo[nombre] = 1
    if leidos == 0:
        return {"ok": False, "metrica": 0, "resumen": "No pude leer GitHub", "datos": {}, "avisos": []}
    todos = sorted({s for v in por_neg.values() for s in v["usados"]})
    return {"ok": True, "metrica": pendientes_total,
            "resumen": f"{len(todos)} nombres de secretos distintos en uso; {pendientes_total} usos de secretos que constan como pendientes en autorizaciones.md",
            "datos": {"por_negocio": por_neg, "nombres_que_constan": len(constan)}, "avisos": [], "riesgo": riesgo,
            "aprendido": {"por_sha": nuevos_sha}}
