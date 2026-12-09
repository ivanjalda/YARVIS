"""Motor: comprueba que el vigilante del CEO se ha ejecutado en las últimas 3 horas y sin fallo."""
from motores import comun, util_t4, util_t5a

NOMBRE = "vigilante_ceo"
FUNCION = "Comprueba que el vigilante del CEO corrió en las últimas 3 h y que su última ejecución no falló"
METRICA = "problemas del vigilante del CEO"
CADA_HORAS = 2
REPO = "ivanjalda/CEO-Community16"
MAX_HORAS = 3


def run(ctx):
    c, lista = util_t5a.workflows(REPO)
    if c != 200:
        return {"ok": False, "metrica": None, "detalle": "No pude leer los procesos del CEO; no cambio nada", "avisos": []}
    vig = [w for w in lista if "vigilante" in (str(w.get("name", "")) + " " + str(w.get("path", ""))).lower()]
    if not vig:
        return {"ok": True, "metrica": 0, "detalle": "No veo todavía el vigilante en el repo del CEO", "avisos": []}
    c2, d = comun.gh(f"/repos/{REPO}/actions/workflows/{vig[0].get('id')}/runs?per_page=10")
    if c2 != 200 or not isinstance(d, dict) or not isinstance(d.get("workflow_runs"), list):
        return {"ok": False, "metrica": None, "detalle": "No pude leer las ejecuciones del vigilante; no cambio nada", "avisos": []}
    fin = [r for r in d["workflow_runs"] if isinstance(r, dict) and r.get("status") == "completed"]
    if not fin:
        return {"ok": True, "metrica": 0, "detalle": "El vigilante todavía no tiene ejecuciones terminadas", "avisos": []}
    fin.sort(key=lambda r: r.get("updated_at") or r.get("created_at") or "", reverse=True)
    ultima = fin[0]
    f = comun.desde_iso(ultima.get("updated_at") or ultima.get("created_at") or "")
    problemas = {}
    if f is not None and (comun.ahora() - f).total_seconds() / 3600 > MAX_HORAS:
        problemas["vigilante|parado"] = f"El vigilante del CEO lleva {int((comun.ahora() - f).total_seconds() // 3600)} horas sin ejecutarse; conviene revisarlo."
    if ultima.get("conclusion") == "failure":
        problemas["vigilante|fallo"] = "La última ejecución del vigilante del CEO falló."
    nombre = vig[0].get("name") or "vigilante"
    return util_t4.resultado_simple(
        NOMBRE, problemas, {"vigilante"}, ctx, {"vigilante": "Vigilante del CEO"},
        f"Vigilante «{nombre}»: " + (" ".join(problemas.values()) if problemas else "ejecutado hace poco y sin fallos"),
        len(problemas))
