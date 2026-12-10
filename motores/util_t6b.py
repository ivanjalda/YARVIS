"""Ayudas de la tanda 6b de motores de repositorios (solo librería estándar, solo lectura).

No es un motor (no empieza por m_). Todo pasa por comun.gh (que usa comun.http_json).
Nunca se lee el valor de un secreto: solo nombres de secretos, nombres de archivos y tamaños.
"""
import re

from motores import comun, util_negocio, util_t4, util_t5a, webs


def repo_ok(repo):
    """(True, datos_del_repo) si el repo se puede leer; si no, (False, None)."""
    try:
        c, d = comun.gh(f"/repos/{repo}")
    except Exception:  # noqa: BLE001
        return False, None
    if c == 200 and isinstance(d, dict):
        return True, d
    return False, None


def sin_comentarios(texto):
    """Quita las líneas que son solo comentario de un YAML."""
    return "\n".join(l for l in (texto or "").splitlines() if not l.lstrip().startswith("#"))


def workflows(repo):
    """(cargo, {archivo: texto}) de .github/workflows. cargo False si algo no se pudo leer.
    Sin carpeta de workflows (y el repo se lee bien): (True, {})."""
    try:
        c, d = comun.gh(f"/repos/{repo}/contents/.github/workflows")
    except Exception:  # noqa: BLE001
        return False, {}
    if c == 404:
        ok, _ = repo_ok(repo)  # un repo privado sin permiso también da 404: no es "sin workflows"
        return ok, {}
    if c != 200 or not isinstance(d, list):
        return False, {}
    res = {}
    for a in d:
        nombre = a.get("name", "") if isinstance(a, dict) else ""
        if not nombre.endswith((".yml", ".yaml")):
            continue
        texto = util_t5a.contenido(repo, ".github/workflows/" + nombre)
        if texto is None:
            return False, {}
        res[nombre] = texto
    return True, res


def arbol(repo):
    """Lista de blobs [{path,size}] de la rama principal, [] si el repo está vacío, None si no se pudo leer
    (o si el árbol vino recortado: mejor no opinar con datos a medias)."""
    ok, info = repo_ok(repo)
    if not ok:
        return None
    rama = info.get("default_branch") or "HEAD"
    try:
        c, t = comun.gh(f"/repos/{repo}/git/trees/{rama}?recursive=1")
    except Exception:  # noqa: BLE001
        return None
    if c == 409:
        return []
    if c != 200 or not isinstance(t, dict) or not isinstance(t.get("tree"), list) or t.get("truncated"):
        return None
    return [x for x in t["tree"] if isinstance(x, dict) and x.get("type") == "blob" and isinstance(x.get("path"), str)]


def correr(nombre, comprobar, ctx, que="repos", suma=False, linea_base=True):
    """comprobar(negocio) -> {'cargo': bool, 'problemas': {codigo: texto}, 'cuenta': n, 'sin_permiso': bool}.
    sin_permiso: GitHub contestó 403/404 por falta de permiso: no es fallo ni se cambia la memoria de ese repo.
    Red caída en todos: ok False sin tocar la memoria. linea_base False: avisa también de lo ya existente la 1.ª vez."""
    lista = util_t4.lista_repos(ctx, True)
    corto = {n["repo"]: util_negocio.corto(n["repo"]) for n in lista}
    nombres = {corto[n["repo"]]: n["nombre"] for n in lista}
    res = webs.paralelo(comprobar, lista)
    no_leidos, sin_perm, problemas, leidos, cuenta = [], [], {}, set(), 0
    for n, r in zip(lista, res):
        k = corto[n["repo"]]
        if not r or "_error" in r:
            no_leidos.append(k)
        elif r.get("sin_permiso"):
            sin_perm.append(k)
        elif not r.get("cargo"):
            no_leidos.append(k)
        else:
            leidos.add(k)
            cuenta += int(r.get("cuenta", 0) or 0)
            for cod, txt in (r.get("problemas") or {}).items():
                problemas[f"{k}|{cod}"] = txt
    if not lista or (not leidos and not sin_perm):
        return {"ok": False, "metrica": 0, "avisos": [],
                "detalle": util_t4.recortar("No pude leer ningún repositorio (sin conexión o sin permiso); no cambio nada"
                                            + (": " + ", ".join(no_leidos) if no_leidos else ""))}
    if not leidos:
        return {"ok": True, "metrica": 0, "avisos": [],
                "detalle": util_t4.recortar("Todavía no hay permiso de GitHub para consultar esto en " + ", ".join(sin_perm)
                                            + "; no cambio nada")}
    nuevas, arregladas, antes, _ = util_t4.cambios(nombre, problemas, leidos, ctx)
    if not linea_base:
        nuevas = sorted(k for k in problemas if k not in antes)
    con = sorted({util_t4.prefijo(k) for k in problemas})
    metrica = cuenta if suma else len(problemas)
    detalle = f"{len(leidos)} {que} leídos, " + (f"{metrica} en total" if suma else f"{len(problemas)} problemas")
    if con:
        detalle += " en " + ", ".join(con)
    if sin_perm:
        detalle += "; sin permiso: " + ", ".join(sin_perm)
    if no_leidos:
        detalle += "; sin leer: " + ", ".join(no_leidos)
    return {"ok": True, "metrica": metrica, "detalle": util_t4.recortar(detalle),
            "avisos": util_t4.textos_avisos(nuevas, arregladas, antes, problemas, nombres)}


def secretos_usados(texto):
    """Nombres de secretos usados con secrets.NOMBRE (sin GITHUB_*; sin los usos opcionales: if, ==, !=, ||)."""
    nombres = set()
    for linea in sin_comentarios(texto).splitlines():
        if re.search(r"\bif:|==|!=|\|\|", linea):
            continue
        for m in re.finditer(r"""\bsecrets(?:\.([A-Za-z_][A-Za-z0-9_]*)|\[\s*['"]([A-Za-z_][A-Za-z0-9_]*)['"]\s*\])""", linea):
            nom = (m.group(1) or m.group(2) or "").upper()
            if nom and not nom.startswith("GITHUB_"):
                nombres.add(nom)
    return nombres
