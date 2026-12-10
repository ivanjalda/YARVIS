"""Motor: avisa de los repos sin .gitignore o con uno que no protege .env ni __pycache__."""
import base64
import fnmatch

from motores import comun, util_t6b

NOMBRE = "gitignore_basico"
FUNCION = "Comprueba que cada repo tiene .gitignore y que protege .env o __pycache__"
METRICA = "repos sin .gitignore útil"
CADA_HORAS = 24


def _patrones(texto):
    res = []
    for l in (texto or "").splitlines():
        l = l.strip()
        if not l or l.startswith("#") or l.startswith("!"):
            continue
        while l.startswith("**/") or l.startswith("/"):
            l = l[3:] if l.startswith("**/") else l[1:]
        res.append(l.rstrip("/"))
    return res


def ignora(texto, nombre, extras=()):
    """True si alguna línea del .gitignore cubre ese nombre (o alguno de 'extras')."""
    cand = (nombre,) + tuple(extras)
    return any(p and any(fnmatch.fnmatch(c, p) for c in cand) for p in _patrones(texto))


def run(ctx):
    def comprobar(n):
        repo = n["repo"]
        c, d = comun.gh(f"/repos/{repo}/contents/.gitignore")
        if c == 404:
            ok, info = util_t6b.repo_ok(repo)
            if not ok:
                return {"cargo": False}
            if not info.get("size"):  # repo vacío: todavía no toca
                return {"cargo": True, "problemas": {}}
            return {"cargo": True, "problemas": {"sin": "No tiene archivo .gitignore; conviene crearlo para no subir claves ni archivos temporales."}}
        if c != 200 or not isinstance(d, dict) or not isinstance(d.get("content"), str):
            return {"cargo": False}
        try:
            texto = base64.b64decode(d["content"]).decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            return {"cargo": False}
        if ignora(texto, ".env") or ignora(texto, "__pycache__", ("x.pyc",)):
            return {"cargo": True, "problemas": {}}
        return {"cargo": True, "problemas": {
            "basico": "Su .gitignore no protege .env ni __pycache__; conviene añadirlos para no subir claves ni archivos temporales."}}

    return util_t6b.correr(NOMBRE, comprobar, ctx)
