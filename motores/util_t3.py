"""Ayudas de la tercera tanda de motores (solo librería estándar).

No es un motor (no empieza por m_). Lo usan los motores nuevos de coordinación, calidad, técnica y datos.
Todo es de solo lectura. Las peticiones normales pasan por comun.http_json; las que necesitan
cabeceras pasan por cabs(), y las pruebas sustituyen las dos.
"""
import urllib.error
import urllib.request

from motores import comun, util_negocio, webs, webs2


def cabs(url, metodo="HEAD", espera=15, leer=0):
    """(codigo, cabeceras en minúscula, bytes leídos). codigo 0 = sin red. Sigue las redirecciones normales."""
    req = urllib.request.Request(url, headers={"User-Agent": webs.UA}, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=espera) as r:
            cab = {k.lower(): v for k, v in r.headers.items()}
            leidos = len(r.read(leer)) if (leer and metodo == "GET") else 0
            return r.status, cab, leidos
    except urllib.error.HTTPError as e:
        cab = {k.lower(): v for k, v in (e.headers.items() if e.headers else [])}
        e.close()
        return e.code, cab, 0
    except Exception:  # noqa: BLE001  red caída, certificado, tiempo…
        return 0, {}, 0


def peso_url(url):
    """Peso aproximado en bytes de un recurso (None si no se sabe). Primero HEAD; si falta, lee hasta 800 KB."""
    c, cab, _ = cabs(url, "HEAD")
    if c in (400, 403, 405, 501):
        c, cab, _ = cabs(url, "GET")
    if c == 0 or c >= 400:
        return None
    try:
        n = int(cab.get("content-length", ""))
        if n > 0:
            return n
    except ValueError:
        pass
    c, cab, leidos = cabs(url, "GET", leer=800000)
    return leidos if c and c < 400 else None


def correr_portada(nombre, analizar, ctx, suma=False):
    """analizar(negocio, html) -> {codigo: texto} o ({codigo: texto}, cuenta). Usa la pasada común de webs2."""
    def comprobar(n):
        r = webs.fetch(webs.portada(n))
        if not webs.cargada(r):
            return {"cargo": False}
        res = analizar(n, r["texto"])
        cuenta = 0
        if isinstance(res, tuple):
            res, cuenta = res
        return {"cargo": True, "problemas": res or {}, "cuenta": cuenta}
    return webs2.correr(nombre, comprobar, ctx, suma=suma)


def cambios(nombre, problemas, ausentes=(), seco=False):
    """Compara con la memoria. Devuelve (nuevas, arregladas, textos_antes) y apunta lo activo (no en modo seco).
    Las claves son 'quien|codigo'. Lo de quienes no se pudieron leer ('ausentes') se conserva."""
    mem = webs.memoria(nombre)
    previos = set(mem.get("activos", []))
    textos_prev = mem.get("textos", {}) or {}
    conservar = {k for k in previos if k.split("|")[0] in set(ausentes)}
    nuevas = sorted(set(problemas) - previos)
    arregladas = sorted(previos - set(problemas) - conservar)
    textos = dict(problemas)
    textos.update({k: textos_prev.get(k, "") for k in conservar})
    mem["activos"] = sorted(set(problemas) | conservar)
    mem["textos"] = textos
    webs.guardar(nombre, mem, seco)
    return nuevas, arregladas, textos_prev


def avisos_de(nuevas, arregladas, textos_prev, problemas, nombres, maximo=8):
    """Un aviso por 'quien' con lo nuevo, y una línea por lo arreglado."""
    por, avisos = {}, []
    for k in nuevas:
        por.setdefault(k.split("|")[0], []).append(problemas[k])
    for q in sorted(por):
        avisos.append(f"{nombres.get(q, q)}: " + " ".join(por[q]))
    if len(avisos) > maximo:
        resto = len(avisos) - maximo
        avisos = avisos[:maximo] + [f"Y {resto} más con problemas nuevos; mira el resumen de YARVIS."]
    arr = {}
    for k in arregladas:
        arr.setdefault(k.split("|")[0], []).append(textos_prev.get(k) or k.split("|", 1)[-1])
    lineas = [f"Arreglado en {nombres.get(q, q)}, antes: " + " ".join(t) for q, t in sorted(arr.items())]
    if len(lineas) > 4:
        lineas = lineas[:4] + [f"Y {len(arr) - 4} más arreglados."]
    return avisos + lineas


def correr_repos(nombre, comprobar, ctx, suma=False, que="repos", solo=None):
    """comprobar(negocio) -> {'cargo': bool, 'problemas': {codigo: texto}, 'cuenta': n}. Un repo por negocio.
    Si ningún repo se pudo leer: ok False sin tocar la memoria."""
    lista = [n for n in util_negocio.repos() if not solo or n["repo"] in solo]
    clave = {n["repo"]: util_negocio.corto(n["repo"]) for n in lista}
    nombres = {clave[n["repo"]]: n["nombre"] for n in lista}
    res = webs.paralelo(comprobar, lista)
    no_leidos, problemas, con, cuenta = [], {}, set(), 0
    for n, r in zip(lista, res):
        k = clave[n["repo"]]
        if not r or "_error" in r or not r.get("cargo"):
            no_leidos.append(k)
            continue
        for cod, txt in (r.get("problemas") or {}).items():
            problemas[f"{k}|{cod}"] = txt
            con.add(k)
        cuenta += r.get("cuenta", 0)
    leidos = len(lista) - len(no_leidos)
    if not lista or leidos == 0:
        return {"ok": False, "metrica": 0, "detalle": "No pude leer ningún repositorio (sin conexión o sin permiso); no cambio nada", "avisos": []}
    nuevas, arregladas, prev = cambios(nombre, problemas, no_leidos, ctx.get("seco", False))
    metrica = cuenta if suma else len(con)
    detalle = f"{leidos} {que} leídos, {metrica} " + ("avisos" if suma else "con problemas")
    if no_leidos:
        detalle += f"; sin leer: {len(no_leidos)}"
    return {"ok": True, "metrica": metrica, "detalle": detalle,
            "avisos": avisos_de(nuevas, arregladas, prev, problemas, nombres)}


def fecha_commit(repo, ruta=None):
    """Fecha (UTC) del último commit del repo, o de un archivo concreto. None si no se pudo leer."""
    q = f"/repos/{repo}/commits?per_page=1" + (f"&path={ruta}" if ruta else "")
    try:
        c, d = comun.gh(q)
    except Exception:  # noqa: BLE001
        return None
    if c != 200 or not isinstance(d, list) or not d:
        return None
    commit = d[0].get("commit", {}) if isinstance(d[0], dict) else {}
    return util_negocio.parse_fecha((commit.get("committer") or {}).get("date") or (commit.get("author") or {}).get("date"))
