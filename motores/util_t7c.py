"""Ayudas de la tanda 7c de motores de repositorios y automatizaciones (solo librería estándar, solo lectura).

No es un motor (no empieza por m_). Todo pasa por comun.gh / comun.raw (que usan comun.http_json).
Nunca se muestra el valor de una clave: solo repo y archivo.
"""
import re

from motores import comun, util_negocio, util_t4, util_t6b


def por_workflow(nombre, codigo, evaluar, ctx, linea_base=True):
    """evaluar(archivo, texto) -> texto del problema o None. Un problema por archivo de workflow."""
    def comprobar(n):
        cargo, wfs = util_t6b.workflows(n["repo"])
        if not cargo:
            return {"cargo": False}
        problemas = {}
        for arch, texto in sorted(wfs.items()):
            msg = evaluar(arch, texto)
            if msg:
                problemas[f"{codigo}:{arch}"] = msg
        return {"cargo": True, "problemas": problemas}
    return util_t6b.correr(nombre, comprobar, ctx, linea_base=linea_base)


def sin_comentarios_fin(texto):
    """Quita comentarios de línea completa y los de final de línea (espacio + #)."""
    sal = []
    for l in util_t6b.sin_comentarios(texto).splitlines():
        sal.append(re.sub(r"\s#.*$", "", l))
    return "\n".join(sal)


def codigo_seguro(ruta):
    return ruta.replace("|", "%7C")


def previos(nombre, repo, prefijo):
    """Códigos (con el prefijo dado) que el motor tenía marcados en este repo en la pasada anterior."""
    mem = util_negocio.memoria(nombre) or {}
    act = mem.get("activos", {}) or {}
    k = util_negocio.corto(repo) + "|" + prefijo
    return {c[len(util_negocio.corto(repo)) + 1 + len(prefijo):] for c in act if c.startswith(k)}


def leer_textos(repo, rutas):
    """{ruta: texto} leyendo con comun.raw, o None si alguna no se pudo leer (mejor no opinar con datos a medias)."""
    ok, info = util_t6b.repo_ok(repo)
    if not ok:
        return None
    rama = info.get("default_branch") or "main"
    res = {}
    for r in rutas:
        try:
            t = comun.raw(repo, r, rama)
        except Exception:  # noqa: BLE001
            return None
        if t is None:
            return None
        res[r] = t
    return res


def elegir(rutas, previas, maximo):
    """Primero lo que ya estaba marcado (para poder ver si se arregló), luego el resto en orden."""
    marcadas = [r for r in rutas if codigo_seguro(r) in previas]
    resto = [r for r in rutas if r not in marcadas]
    return (marcadas + resto)[:max(maximo, len(marcadas))]


# --- claves escritas a mano (nunca se guarda ni se muestra el valor)
_RAROS = re.compile(r"^(?:x+|X+|\*+|\.+|0+|_+|-+|1+|a+)$")
PATRONES = [
    re.compile(r"ghp_([A-Za-z0-9]{30,})"),
    re.compile(r"github_pat_([A-Za-z0-9_]{20,})"),
    re.compile(r"sk_live_([A-Za-z0-9]{10,})"),
    re.compile(r"rk_live_([A-Za-z0-9]{10,})"),
    re.compile(r"xox[bp]-([A-Za-z0-9-]{10,})"),
    re.compile(r"AKIA([0-9A-Z]{16})"),
]
PATRON_AIZA = re.compile(r"AIza([0-9A-Za-z_-]{35})")


def _falsa(cuerpo):
    c = cuerpo.replace("_", "").replace("-", "")
    return bool(_RAROS.match(cuerpo)) or len(set(c)) <= 2 or "EXAMPLE" in cuerpo.upper() or "XXXX" in cuerpo.upper()


def tiene_clave(texto, ignorar_aiza_firebase=False):
    """True si el texto parece contener una clave escrita a mano. No devuelve el valor."""
    texto = texto or ""
    for p in PATRONES:
        for m in p.finditer(texto):
            if not _falsa(m.group(1)):
                return True
    if not (ignorar_aiza_firebase and "firebase" in texto.lower()):
        for m in PATRON_AIZA.finditer(texto):
            if not _falsa(m.group(1)):
                return True
    return False
