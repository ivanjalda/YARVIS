"""Motor: qué gancho, formato y hora funcionan mejor en cada negocio (solo informa)."""
import hashlib

from motores import comun, util_negocio as u

NOMBRE = "viralidad"
FUNCION = "Lee data/viralidad.json de cada repo y resume el gancho, formato y hora que mejor funcionan y si hay datos suficientes"
METRICA = "negocios con datos de viralidad suficientes"
CADA_HORAS = 24

MIN_MUESTRAS = 20
CAMPOS = ("gancho", "formato", "hora")


def _mejor(obj, campo):
    v = obj.get("mejor_" + campo)
    if v is None and isinstance(obj.get("mejores"), dict):
        v = obj["mejores"].get(campo)
    if v is not None:
        return str(v.get("nombre", v) if isinstance(v, dict) else v)[:40]
    for clave in (campo + "s", campo + "es"):
        datos = obj.get(clave)
        if isinstance(datos, dict) and datos:
            numeros = {k: x for k, x in datos.items() if isinstance(x, (int, float)) and not isinstance(x, bool)}
            if numeros:
                return str(max(numeros, key=numeros.get))[:40]
        if isinstance(datos, list) and datos:
            mejor, punt = None, None
            for e in datos:
                if isinstance(e, dict):
                    p = e.get("puntuacion", e.get("score", e.get("media", e.get("engagement"))))
                    nom = e.get("nombre", e.get(campo))
                    if isinstance(p, (int, float)) and nom is not None and (punt is None or p > punt):
                        mejor, punt = nom, p
            if mejor is not None:
                return str(mejor)[:40]
    return None


def _muestras(obj):
    for k in ("muestras", "n", "total_publicaciones", "publicaciones", "total"):
        v = obj.get(k)
        if isinstance(v, list):
            return len(v)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return int(v)
    return 0


def run(ctx):
    previo = u.memoria(NOMBRE)
    resumen, suficientes, errores, repos_ok = {}, 0, [], 0
    for n in u.repos():
        repo = n["repo"]
        rutas = u.arbol(repo)
        if rutas is None:
            errores.append(u.corto(repo))
            continue
        repos_ok += 1
        if "data/viralidad.json" not in rutas:
            continue
        obj = u.json_repo(repo, "data/viralidad.json")
        if not isinstance(obj, dict):
            continue
        m = _muestras(obj)
        suf = obj.get("suficiente") is True or m >= MIN_MUESTRAS
        partes = [f"{c} {_mejor(obj, c)}" for c in CAMPOS if _mejor(obj, c)]
        if suf:
            suficientes += 1
        resumen[u.corto(repo)] = {"muestras": m, "suficiente": suf, "mejor": partes}
    fallo = u.sin_red(repos_ok)
    if fallo:
        return fallo
    lineas = []
    for nombre, r in sorted(resumen.items()):
        if r["suficiente"] and r["mejor"]:
            lineas.append(f"{nombre}: " + ", ".join(r["mejor"]) + f" ({r['muestras']} publicaciones)")
        else:
            lineas.append(f"{nombre}: aún pocos datos ({r['muestras']} de {MIN_MUESTRAS})")
    firma = hashlib.sha1("|".join(lineas).encode("utf-8")).hexdigest()
    avisos = []
    if lineas and (previo or {}).get("firma") != firma:
        avisos.append("Qué funciona mejor en redes. " + "; ".join(lineas[:8]))
    u.guardar(NOMBRE, {"firma": firma}, ctx)
    det = f"{suficientes} de {len(resumen)} negocios con datos de viralidad suficientes"
    if not resumen:
        det = "Ningún negocio tiene todavía data/viralidad.json"
    if errores:
        det += f"; sin acceso a {len(errores)} repos"
    return {"ok": True, "metrica": suficientes, "detalle": det, "avisos": avisos}
