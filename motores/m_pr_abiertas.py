"""Motor: PR abiertas en todos los repos y cuánto llevan esperando."""
import os

from motores import comun, negocios

NOMBRE = "pr_abiertas"
FUNCION = "Cuenta las PR abiertas de todos los repos y cuántas esperan más de 2 días; resume solo si cambia la lista"
METRICA = "PR esperando más de 2 días"
CADA_HORAS = 12

DIAS_ESPERA = 2


def run(ctx):
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    previo = comun.leer_json(ruta, {}) or {}
    antes = previo.get("lista", {})
    lista, errores, repos_ok = {}, [], 0
    for n in negocios.NEGOCIOS:
        repo = n["repo"]
        try:
            c, d = comun.gh(f"/repos/{repo}/pulls?state=open&per_page=50")
        except Exception as e:
            c, d = 0, str(e)
        if c != 200 or not isinstance(d, list):
            errores.append(repo.split("/")[-1])
            for k, v in antes.items():
                if k.startswith(repo.split("/")[-1] + "#"):
                    lista[k] = v
            continue
        repos_ok += 1
        nombre = repo.split("/")[-1]
        for p in d:
            creada = comun.desde_iso(p.get("created_at", ""))
            dias = (comun.ahora() - creada).total_seconds() / 86400 if creada else 0
            lista[f"{nombre}#{p.get('number')}"] = {"titulo": str(p.get("title", ""))[:60], "dias": round(dias, 1)}
    if repos_ok == 0:
        return {"ok": False, "metrica": 0, "detalle": "No pude consultar GitHub (sin conexión o sin permiso)", "avisos": []}
    viejas = {k: v for k, v in lista.items() if v["dias"] > DIAS_ESPERA}
    avisos = []
    if set(lista) != set(antes):
        if lista:
            partes = [f"{k} ({v['titulo']}, {int(v['dias'])} d)" for k, v in sorted(viejas.items())][:8]
            avisos.append(f"PR abiertas: {len(lista)}, esperando más de {DIAS_ESPERA} días: {len(viejas)}"
                          + (". " + "; ".join(partes) if partes else ""))
        else:
            avisos.append("Ya no queda ninguna PR abierta")
    if not ctx.get("seco"):
        comun.guardar_json(ruta, {"lista": lista, "ultima": comun.iso()})
    det = f"{len(lista)} PR abiertas, {len(viejas)} esperan más de {DIAS_ESPERA} días"
    if errores:
        det += f"; sin acceso a {len(errores)} repos"
    return {"ok": True, "metrica": len(viejas), "detalle": det, "avisos": avisos}
