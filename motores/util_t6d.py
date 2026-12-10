"""Ayudas de la tanda 6d de motores (solo librería estándar, solo lectura). No es un motor (no empieza por m_).

Webs: todo pasa por webs.fetch (comun.http_json). Repos: comun.gh y comun.raw.
"""
import json
import re
import unicodedata

from motores import comun, util_negocio, util_t3, util_t4, util_t5b, webs2

MAX_JSON = 15
TAM_MAX = 2000000


# ---------------------------------------------------------------- webs
def sin_comentarios(html):
    return re.sub(r"(?s)<!--.*?-->", "", html or "")


def sin_scripts(html):
    """HTML sin comentarios ni <script>/<style>/<noscript>: lo que son etiquetas reales de la página."""
    t = sin_comentarios(html)
    return re.sub(r"(?is)<(script|style|noscript|template)\b.*?</\1>", " ", t)


def es_html(texto):
    t = (texto or "")[:3000].lower()
    return t.lstrip().startswith("<") or any(x in t for x in ("<!doctype html", "<html", "<head", "<body"))


def textos_scripts(n, html):
    """([textos de scripts en línea y propios], todos_leidos)."""
    _, linea = webs2.scripts(sin_comentarios(html))
    propios, todos = util_t5b.scripts_propios(n, html)
    return list(linea) + list(propios), todos


def correr_web(nombre, analizar, ctx, suma=False):
    r = util_t3.correr_portada(nombre, analizar, ctx, suma=suma)
    r["detalle"] = util_t4.recortar(r["detalle"])
    return r


# ---------------------------------------------------------------- repos
def listar_data(n):
    """Archivos .json de data/ del repo: lista de rutas (puede ser vacía) o None si no se pudo leer."""
    c, d = comun.gh(f"/repos/{n['repo']}/contents/data")
    if c == 404:
        return None if n.get("privado") else []  # privado sin permiso también da 404: no se sabe
    if c != 200 or not isinstance(d, list):
        return None
    sal = []
    for e in d:
        if not isinstance(e, dict) or e.get("type") != "file":
            continue
        nom = str(e.get("name", ""))
        tam = e.get("size")
        if not nom.lower().endswith(".json") or (isinstance(tam, int) and tam > TAM_MAX):
            continue
        sal.append("data/" + nom)
    return sorted(sal)[:MAX_JSON]


def texto_json(repo, ruta):
    """Texto del archivo (sin BOM) o None si no se pudo leer."""
    try:
        t = comun.raw(repo, ruta)
    except Exception:  # noqa: BLE001
        return None
    if t is None:
        return None
    return t.lstrip("﻿")


def leer_data(n, comprobar_texto):
    """Lee los json de data/ del repo y devuelve {'cargo','problemas'}.
    comprobar_texto(ruta, texto) -> texto del problema o None."""
    rutas = listar_data(n)
    if rutas is None:
        return {"cargo": False}
    problemas, leidos = {}, 0
    for ruta in rutas:
        t = texto_json(n["repo"], ruta)
        if t is None:
            continue
        leidos += 1
        msg = comprobar_texto(ruta, t)
        if msg:
            problemas[ruta.replace("|", "_")] = msg
    if rutas and leidos == 0:
        return {"cargo": False}
    return {"cargo": True, "problemas": problemas}


def correr_data(nombre, comprobar_texto, ctx, lista):
    """Pasada común de json_invalidos y datos_vacios (línea base por repo; solo lo nuevo y lo arreglado)."""
    todos = {}

    def comprobar(n):
        r = leer_data(n, comprobar_texto)
        if r.get("cargo"):
            for ruta in r["problemas"]:
                todos[(util_negocio.corto(n["repo"]), ruta)] = True
        return r
    r = util_t4.correr_repos(nombre, comprobar, ctx, lista, que="repos")
    if r["ok"] and todos:
        det = r["detalle"] + " · " + ", ".join(f"{k}: {ruta}" for (k, ruta) in sorted(todos)[:12])
        r["detalle"] = util_t4.recortar(det)
    return r


# ---------------------------------------------------------------- nombres y dominios
def norm_dominio(v):
    d = str(v or "").strip().lower()
    d = re.sub(r"^[a-z]+://", "", d)
    d = d.split("/")[0].split("?")[0].split(":")[0]
    return d[4:] if d.startswith("www.") else d


def norm_nombre(v):
    t = unicodedata.normalize("NFKD", str(v or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", t)


def json_cargado(texto):
    try:
        return json.loads((texto or "").lstrip("\ufeff"))
    except Exception:  # noqa: BLE001
        return None
