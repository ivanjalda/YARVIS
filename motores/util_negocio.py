"""Ayudas comunes de los motores de negocio (solo lectura, solo librería estándar).

No es un motor (no empieza por m_), así que ejecutar.py no lo carga como tal.
"""
import datetime as _dt
import fnmatch
import json
import os

from motores import comun, negocios


def repos():
    vistos, res = set(), []
    for n in negocios.NEGOCIOS:
        if n["repo"] not in vistos:
            vistos.add(n["repo"])
            res.append(n)
    return res


def corto(repo):
    return repo.split("/")[-1]


def ruta_memoria(nombre):
    return os.path.join(comun.ESTADO, nombre + "_datos.json")


def memoria(nombre):
    return comun.leer_json(ruta_memoria(nombre), None)


def guardar(nombre, datos, ctx):
    """Guarda la memoria del motor, salvo en modo seco."""
    if not (ctx or {}).get("seco"):
        datos = dict(datos)
        datos["ultima"] = comun.iso()
        comun.guardar_json(ruta_memoria(nombre), datos)


def arbol(repo):
    """Lista de rutas de archivos del repo, o None si no se pudo leer."""
    try:
        c, d = comun.gh(f"/repos/{repo}/git/trees/HEAD?recursive=1")
    except Exception:
        return None
    if c != 200 or not isinstance(d, dict):
        return None
    return [t.get("path", "") for t in d.get("tree", []) if t.get("type") == "blob"]


def filtrar(rutas, patrones):
    res = []
    for r in rutas or []:
        if any(fnmatch.fnmatch(r, p) for p in patrones):
            res.append(r)
    return sorted(res)


def json_repo(repo, ruta):
    """JSON de un archivo del repo, o None si no existe o no es JSON."""
    try:
        txt = comun.raw(repo, ruta)
    except Exception:
        return None
    if not txt:
        return None
    try:
        return json.loads(txt)
    except Exception:
        return None


def parse_fecha(valor):
    """Fecha ISO (con Z, con zona o solo día) a datetime UTC, o None."""
    if not isinstance(valor, str) or not valor.strip():
        return None
    t = valor.strip().replace("Z", "+00:00")
    try:
        d = _dt.datetime.fromisoformat(t)
    except Exception:
        try:
            d = _dt.datetime.fromisoformat(t[:19])
        except Exception:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=_dt.timezone.utc)
    return d.astimezone(_dt.timezone.utc)


def lista_de(obj, claves=("items", "cola", "posts", "publicaciones", "queue", "entradas")):
    """Saca la lista de elementos de un JSON que es lista o dict con una lista dentro."""
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for k in claves:
            if isinstance(obj.get(k), list):
                return obj[k]
    return []


def sin_red(repos_ok, detalle="No pude consultar GitHub (sin conexión o sin permiso)"):
    if repos_ok == 0:
        return {"ok": False, "metrica": 0, "detalle": detalle, "avisos": []}
    return None
