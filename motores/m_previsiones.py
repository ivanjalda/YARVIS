"""Motor: previsiones semanales que dejan los repos de los negocios."""
import datetime as _dt

from motores import comun, util_negocio as u

NOMBRE = "previsiones"
FUNCION = "Reúne las previsiones semanales de los repos (data/prediccion*.json, kit/...) y cuenta las que tienen datos reales"
METRICA = "negocios con previsión con datos reales"
CADA_HORAS = 24

PATRONES = ["data/prediccion*.json", "data/prevision*.json", "kit/*prediccion*.json", "kit/*prevision*.json"]
DIAS_MAX = 10
CAMPOS_FECHA = ("fecha", "generado", "generado_en", "actualizado", "updated_at", "ultima")


def con_datos_reales(obj):
    """True si el JSON trae algo y no está marcado como demo/simulado/ejemplo."""
    if not obj:
        return False, None
    fecha = None
    if isinstance(obj, dict):
        for k in ("demo", "simulado", "ejemplo", "placeholder", "mock"):
            if obj.get(k) is True:
                return False, None
        if obj.get("datos_reales") is False:
            return False, None
        for k in CAMPOS_FECHA:
            fecha = u.parse_fecha(obj.get(k))
            if fecha:
                break
    if fecha and comun.ahora() - fecha > _dt.timedelta(days=DIAS_MAX):
        return False, fecha
    return True, fecha


def run(ctx):
    previo = u.memoria(NOMBRE)
    antes = set((previo or {}).get("con_prevision", []))
    ahora_con, sin_datos, errores, repos_ok = set(), 0, [], 0
    for n in u.repos():
        repo = n["repo"]
        rutas = u.arbol(repo)
        if rutas is None:
            errores.append(u.corto(repo))
            if repo in antes:
                ahora_con.add(repo)
            continue
        repos_ok += 1
        archivos = u.filtrar(rutas, PATRONES)
        if not archivos:
            continue
        bueno = False
        for ruta in archivos:
            ok, _ = con_datos_reales(u.json_repo(repo, ruta))
            bueno = bueno or ok
        if bueno:
            ahora_con.add(repo)
        else:
            sin_datos += 1
    fallo = u.sin_red(repos_ok)
    if fallo:
        return fallo
    avisos = []
    if previo is not None:
        nuevos = sorted(ahora_con - antes)
        if nuevos:
            avisos.append("Previsión semanal con datos reales en: " + ", ".join(u.corto(r) for r in nuevos[:8]))
    u.guardar(NOMBRE, {"con_prevision": sorted(ahora_con)}, ctx)
    det = f"{len(ahora_con)} negocios con previsión con datos reales; {sin_datos} con previsión vacía, vieja o de prueba"
    if errores:
        det += f"; sin acceso a {len(errores)} repos"
    return {"ok": True, "metrica": len(ahora_con), "detalle": det, "avisos": avisos}
