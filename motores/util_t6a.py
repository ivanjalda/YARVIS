"""Ayudas de la tanda 6a de motores de control de YARVIS (solo librería estándar, solo lectura).

No es un motor (no empieza por m_). Todo pasa por comun.gh / comun.raw (nunca por otra vía).
La memoria de cada motor es comun.ESTADO/<nombre>_datos.json (la mueve util_t4.cambios / util_negocio).
"""
import datetime as _dt
import os
import re
import unicodedata

from motores import comun, util_negocio, util_t4, webs

YARVIS = "ivanjalda/YARVIS"
# autores que son máquinas (se comparan sin mayúsculas ni signos)
BOTS = ("yarvismotores", "yarvisrespaldo", "ceocommunity16", "githubactions")


# ---------- texto ----------
def norm(texto):
    t = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in t if not unicodedata.combining(c)).lower()


def palabras(texto):
    return re.sub(r"[^a-z0-9]+", " ", norm(texto)).strip()


def compacto(texto):
    return re.sub(r"[^a-z0-9]+", "", norm(texto))


# ---------- YARVIS y sus commits ----------
def repo_yarvis(ctx):
    return (ctx or {}).get("repo") or YARVIS


def lista_yarvis(ctx):
    return [{"nombre": "YARVIS", "repo": repo_yarvis(ctx), "dominio": None, "privado": False}]


def prefijo_yarvis(ctx):
    return util_negocio.corto(repo_yarvis(ctx))


def sin_red(que="GitHub"):
    return {"ok": False, "metrica": 0, "avisos": [],
            "detalle": f"No pude leer {que} (sin conexión o sin permiso); no cambio nada"}


def info(item):
    """Lo que importa de un commit de la API: sha corto, mensaje, fecha (UTC), autor y usuario."""
    commit = item.get("commit") or {}
    a = commit.get("author") or {}
    cm = commit.get("committer") or {}
    return {"sha": str(item.get("sha", ""))[:7], "msg": str(commit.get("message") or ""),
            "fecha": util_negocio.parse_fecha(cm.get("date") or a.get("date")),
            "autor": str(a.get("name") or ""), "login": str((item.get("author") or {}).get("login") or "")}


def es_bot(i):
    for t in (i.get("autor", ""), i.get("login", "")):
        c = compacto(t)
        if any(b in c for b in BOTS):
            return True
    return i.get("login", "").endswith("[bot]")


def commits(repo, paginas=1, hasta=None):
    """(lista de commits info, completo). lista None si no se pudo leer la primera página.
    Con 'hasta' (datetime) sigue por más páginas, hasta 'paginas', mientras el más viejo sea más nuevo que 'hasta'.
    'completo' es True si se cubre hasta esa fecha (o se llegó al principio del historial)."""
    res = []
    for p in range(1, paginas + 1):
        ruta = f"/repos/{repo}/commits?per_page=100" + (f"&page={p}" if p > 1 else "")
        try:
            c, d = comun.gh(ruta)
        except Exception:  # noqa: BLE001
            c, d = 0, None
        if c != 200 or not isinstance(d, list):
            return (None, False) if p == 1 else (res, False)
        res.extend(info(x) for x in d if isinstance(x, dict))
        if hasta is None or len(d) < 100:
            return res, True
        fechas = [x["fecha"] for x in res if x["fecha"]]
        if fechas and min(fechas) <= hasta:
            return res, True
    return res, False


_TURNO = re.compile(r"^\s*turno\s+(\d{1,2}):(\d{2})\s*[:\-–—]\s*(.*)$")


def turno_de(msg):
    """(HH:MM, resto normalizado) si alguna línea del mensaje empieza por «Turno HH:MM: …», si no None."""
    for linea in (msg or "").splitlines():
        m = _TURNO.match(norm(linea))
        if m:
            return f"{int(m.group(1)):02d}:{m.group(2)}", m.group(3)
    return None


# ---------- archivos de la noche ----------
def leer_noche(ctx, ruta):
    """Texto de un archivo del repo (primero la copia local, luego GitHub). None si no se pudo leer."""
    try:
        with open(os.path.join(comun.RAIZ, ruta), encoding="utf-8") as f:
            return f.read()
    except Exception:  # noqa: BLE001
        pass
    try:
        return comun.raw(repo_yarvis(ctx), ruta)
    except Exception:  # noqa: BLE001
        return None


_PUNTO = re.compile(r"^ {0,1}(\d+)\.\s+(\S.*)$")


def _titulo(resto):
    r = resto.strip()
    if r.startswith("**"):
        fin = r.find("**", 2)
        t = r[2:fin] if fin > 2 else r[2:]
    else:
        t = r.split(" · ")[0]
    t = t.replace("*", "").replace("`", "").strip(" :-")
    return t[:70] or "sin título"


def puntos_autorizaciones(texto):
    """([{'num','titulo','texto'}], hechos). Solo puntos pendientes: no cuenta la sección «Hecho»."""
    lista, hechos, en_hecho, actual = [], 0, False, None
    for l in (texto or "").splitlines():
        if l.startswith("## "):
            en_hecho, actual = norm(l).startswith("## hecho"), None
            continue
        if en_hecho:
            if re.match(r"^\s*[-*]\s+", l):
                hechos += 1
            continue
        m = _PUNTO.match(l)
        if m:
            resto = m.group(2)
            if resto.lstrip().startswith(("✅", "~~")):  # ya resuelto en la propia línea
                actual = None
                continue
            actual = {"num": m.group(1), "titulo": _titulo(resto), "texto": resto}
            lista.append(actual)
        elif actual is not None and l.strip():
            if l[:1] in (" ", "\t"):
                actual["texto"] += " " + l.strip()
            else:
                actual = None
    return lista, hechos


def filas_cola(texto):
    """Filas de la tabla de la sección «## Cola…» de plan.md: [{'id','tarea','repo','estado'}]."""
    filas, dentro = [], False
    for l in (texto or "").splitlines():
        if l.startswith("## "):
            if dentro:
                break
            dentro = l.startswith("## Cola")
            continue
        if not dentro or not l.startswith("|"):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) < 4 or c[0] in ("#", "") or set(c[0]) <= set("-: "):
            continue
        filas.append({"id": c[0], "tarea": c[1], "repo": c[2], "estado": " | ".join(c[3:])})
    return filas


# ---------- cierre común: memoria + avisos ----------
def cerrar(nombre, problemas, leidos, ctx, nombres, detalle, metrica, solo_nuevas=False, extra=None, arreglo_valido=None):
    """Compara con la memoria (línea base la primera vez) y arma el resultado.
    arreglo_valido(clave) -> bool deja fuera los «arreglados» que solo desaparecieron de la vista (no es un arreglo real)."""
    nuevas, arregladas, antes, _ = util_t4.cambios(nombre, problemas, leidos, ctx, extra)
    if arreglo_valido is not None:
        arregladas = [k for k in arregladas if arreglo_valido(k)]
    return {"ok": True, "metrica": metrica, "detalle": util_t4.recortar(detalle),
            "avisos": util_t4.textos_avisos(nuevas, arregladas, antes, problemas, nombres, solo_nuevas)}


# ---------- pull requests (rotando, máximo por pasada) ----------
def correr_prs(nombre, ctx, revisar, que_falla, maximo=20):
    """revisar(repo, pr) -> ('mal', texto) | ('bien', '') | None (no se sabe: se conserva lo anterior).
    Revisa como mucho 'maximo' PR por pasada, empezando donde se quedó la anterior (memoria 'cursor')."""
    lista = util_t4.lista_repos(ctx, True)
    corto = {n["repo"]: util_negocio.corto(n["repo"]) for n in lista}
    nombres = {corto[n["repo"]]: n["nombre"] for n in lista}

    def listar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/pulls?state=open&per_page=50")
        if c != 200 or not isinstance(d, list):
            return {"cargo": False}
        return {"cargo": True, "prs": [p for p in d if isinstance(p, dict) and p.get("number") is not None]}

    res = webs.paralelo(listar, lista)
    leidos, no_leidos, abiertas = set(), [], []
    for n, r in zip(lista, res):
        k = corto[n["repo"]]
        if not r or "_error" in r or not r.get("cargo"):
            no_leidos.append(k)
            continue
        leidos.add(k)
        abiertas.extend((k, int(p["number"]), n["repo"], p) for p in r["prs"])
    if not leidos:
        return sin_red("ningún repositorio")
    abiertas.sort(key=lambda x: (x[0], x[1]))
    mem = util_negocio.memoria(nombre) or {}
    previos = mem.get("activos", {}) or {}
    if isinstance(previos, list):
        previos = {k: "" for k in previos}
    cur = mem.get("cursor")
    cur = (str(cur[0]), int(cur[1])) if isinstance(cur, list) and len(cur) == 2 else None
    despues = [x for x in abiertas if cur is not None and (x[0], x[1]) > cur]
    antes_ = [x for x in abiertas if not (cur is not None and (x[0], x[1]) > cur)]
    lote = (despues + antes_)[:maximo]
    resultados = webs.paralelo(lambda x: revisar(x[2], x[3]), lote)
    problemas, buenos, revisados = {}, set(), 0
    for x, r in zip(lote, resultados):
        clave = f"{x[0]}|pr{x[1]}"
        if isinstance(r, tuple) and len(r) == 2 and r[0] in ("mal", "bien"):
            revisados += 1
            if r[0] == "mal":
                problemas[clave] = r[1]
            else:
                buenos.add(clave)
    # lo que no se pudo mirar ahora (PR fuera del lote o sin respuesta) conserva lo de la pasada anterior
    for x in abiertas:
        clave = f"{x[0]}|pr{x[1]}"
        if clave not in problemas and clave not in buenos and clave in previos:
            problemas[clave] = previos[clave]
    nuevo_cursor = [lote[-1][0], lote[-1][1]] if lote and len(lote) < len(abiertas) else None
    detalle = f"{len(abiertas)} PR abiertas, {revisados} revisadas ahora, {len(problemas)} {que_falla}"
    if problemas:
        detalle += ": " + ", ".join(f"{k.split('|')[0]}#{k.split('|')[1][2:]}" for k in sorted(problemas))
    if no_leidos:
        detalle += "; sin leer: " + ", ".join(no_leidos)
    return cerrar(nombre, problemas, leidos, ctx, nombres, detalle, len(problemas),
                  extra={"cursor": nuevo_cursor}, arreglo_valido=lambda k: k in buenos)


def horas_desde(fecha, ahora=None):
    if fecha is None:
        return None
    return max(((ahora or comun.ahora()) - fecha).total_seconds() / 3600, 0.0)


def hace(horas):
    return _dt.timedelta(hours=horas)
