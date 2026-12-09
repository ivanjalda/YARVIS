"""Motor: avisa de ramas con cambios por delante de main que no tienen PR abierta (rota 8 repos por pasada)."""
import urllib.parse

from motores import comun, util_negocio, util_t4

NOMBRE = "ramas_sin_pr"
FUNCION = "Busca ramas con cambios por delante de main que no tienen PR abierta (8 repos por pasada, rotando)"
METRICA = "ramas con cambios y sin PR abierta"
CADA_HORAS = 12
POR_PASADA = 8
MAX_RAMAS = 30


def run(ctx):
    todos = sorted(util_t4.lista_repos(ctx, con_yarvis=True), key=lambda n: n["repo"])
    if not todos:
        return {"ok": False, "metrica": 0, "detalle": "No hay repos que mirar", "avisos": []}
    mem = util_negocio.memoria(NOMBRE) or {}
    try:
        inicio = int(mem.get("indice", 0)) % len(todos)
    except (TypeError, ValueError):
        inicio = 0
    lote = [todos[(inicio + i) % len(todos)] for i in range(min(POR_PASADA, len(todos)))]

    def comprobar(n):
        repo = n["repo"]
        dueno = repo.split("/")[0]
        c, ramas = comun.gh(f"/repos/{repo}/branches?per_page=100")
        if c != 200 or not isinstance(ramas, list):
            return {"cargo": False}
        problemas = {}
        for r in ramas[:MAX_RAMAS]:
            rama = r.get("name", "") if isinstance(r, dict) else ""
            if not rama or rama in ("main", "master"):
                continue
            q = urllib.parse.quote(rama, safe="/")
            c1, cmp_ = comun.gh(f"/repos/{repo}/compare/main...{q}")
            if c1 != 200 or not isinstance(cmp_, dict) or not (cmp_.get("ahead_by") or 0) > 0:
                continue
            c2, prs = comun.gh(f"/repos/{repo}/pulls?head={dueno}:{q}&state=open")
            if c2 != 200 or not isinstance(prs, list) or prs:
                continue
            problemas["rama:" + rama] = f"La rama «{rama}» tiene {cmp_['ahead_by']} cambio(s) nuevos y todavía no tiene PR; conviene abrirla o limpiarla."
        return {"cargo": True, "problemas": problemas}

    siguiente = (inicio + len(lote)) % len(todos)
    r = util_t4.correr_repos(NOMBRE, comprobar, ctx, lote, que=f"repos de {len(todos)}",
                             extra_fn=lambda leidos: {"indice": siguiente}, metrica_total=True)
    return r
