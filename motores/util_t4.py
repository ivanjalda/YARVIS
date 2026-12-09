"""Ayudas de la tanda 4a de motores de coordinación y control (solo librería estándar).

No es un motor (no empieza por m_). Todo es de solo lectura. La memoria de cada motor es
comun.ESTADO/<nombre>_datos.json con:
    activos: {clave: texto}  problemas que seguían abiertos en la última pasada
    vistos:  [prefijos]      de qué repos/elementos ya hay línea base (la primera vez no se avisa)
Las claves son 'quien|codigo'. Solo se avisa de lo NUEVO y de lo ARREGLADO.
"""
import hashlib

from motores import comun, util_negocio, webs

MAX_DETALLE = 400


def prefijo(clave):
    return clave.split("|")[0]


def huella(texto, n=12):
    return hashlib.sha1((texto or "").encode("utf-8")).hexdigest()[:n]


def cambios(nombre, problemas, leidos, ctx, extra=None):
    """Compara con la memoria y la actualiza (no en modo seco).
    problemas: {clave: texto} de ahora. leidos: prefijos que se pudieron leer en esta pasada.
    Lo de quienes no se leyeron se conserva. Un prefijo visto por primera vez solo crea línea base.
    Devuelve (nuevas, arregladas, textos_antes, activos_finales)."""
    leidos = set(leidos)
    mem = util_negocio.memoria(nombre) or {}
    previos = mem.get("activos", {}) or {}
    if isinstance(previos, list):
        previos = {k: "" for k in previos}
    vistos = set(mem.get("vistos", []) or [])
    nuevas = sorted(k for k in problemas if k not in previos and prefijo(k) in vistos)
    arregladas = sorted(k for k in previos if k not in problemas and prefijo(k) in leidos)
    activos = {k: v for k, v in previos.items() if prefijo(k) not in leidos}
    activos.update(problemas)
    mem["activos"] = activos
    mem["vistos"] = sorted(vistos | leidos)
    if extra:
        mem.update(extra)
    util_negocio.guardar(nombre, mem, ctx)
    return nuevas, arregladas, previos, activos


def textos_avisos(nuevas, arregladas, antes, problemas, nombres, solo_nuevas=False, maximo=8):
    """Un aviso por 'quien' con lo nuevo y una línea por lo arreglado."""
    por, avisos = {}, []
    for k in nuevas:
        por.setdefault(prefijo(k), []).append(problemas[k])
    for q in sorted(por):
        avisos.append(f"{nombres.get(q, q)}: " + " ".join(por[q]))
    if len(avisos) > maximo:
        avisos = avisos[:maximo] + [f"Y {len(avisos) - maximo} más con novedades; mira el resumen de YARVIS."]
    if solo_nuevas:
        return avisos
    arr = {}
    for k in arregladas:
        arr.setdefault(prefijo(k), []).append(antes.get(k) or k.split("|", 1)[-1])
    lineas = [f"Arreglado en {nombres.get(q, q)}, antes: " + " ".join(t) for q, t in sorted(arr.items())]
    if len(lineas) > 4:
        lineas = lineas[:4] + [f"Y {len(arr) - 4} más arreglados."]
    return avisos + lineas


def recortar(texto, n=MAX_DETALLE):
    return texto if len(texto) <= n else texto[:n - 1] + "…"


def lista_repos(ctx, con_yarvis=False):
    """Negocios con repo único; con_yarvis añade el repo de YARVIS al principio."""
    lista = list(util_negocio.repos())
    if con_yarvis:
        yarvis = (ctx or {}).get("repo") or "ivanjalda/YARVIS"
        if yarvis not in {n["repo"] for n in lista}:
            lista.insert(0, {"nombre": "YARVIS", "repo": yarvis, "dominio": None, "privado": False})
    return lista


def correr_repos(nombre, comprobar, ctx, lista, que="repos", extra_fn=None, solo_nuevas=False, metrica_total=False):
    """comprobar(negocio) -> {'cargo': bool, 'problemas': {codigo: texto}}.
    Si ningún repo se pudo leer: ok False sin tocar la memoria."""
    corto = {n["repo"]: util_negocio.corto(n["repo"]) for n in lista}
    nombres = {corto[n["repo"]]: n["nombre"] for n in lista}
    res = webs.paralelo(comprobar, lista)
    no_leidos, problemas, leidos = [], {}, set()
    for n, r in zip(lista, res):
        k = corto[n["repo"]]
        if not r or "_error" in r or not r.get("cargo"):
            no_leidos.append(k)
            continue
        leidos.add(k)
        for cod, txt in (r.get("problemas") or {}).items():
            problemas[f"{k}|{cod}"] = txt
    if not lista or not leidos:
        return {"ok": False, "metrica": 0, "avisos": [],
                "detalle": recortar("No pude leer ningún repositorio (sin conexión o sin permiso); no cambio nada"
                                    + (": " + ", ".join(no_leidos) if no_leidos else ""))}
    extra = extra_fn(leidos) if extra_fn else None
    nuevas, arregladas, antes, activos = cambios(nombre, problemas, leidos, ctx, extra)
    con = sorted({prefijo(k) for k in problemas})
    metrica = len(activos) if metrica_total else len(problemas)
    detalle = f"{len(leidos)} {que} leídos, {len(problemas)} problemas"
    if con:
        detalle += " en " + ", ".join(con)
    if no_leidos:
        detalle += "; sin leer: " + ", ".join(no_leidos)
    return {"ok": True, "metrica": metrica, "detalle": recortar(detalle),
            "avisos": textos_avisos(nuevas, arregladas, antes, problemas, nombres, solo_nuevas)}


def resultado_simple(nombre, problemas, leidos, ctx, nombres, detalle, metrica, solo_nuevas=False, extra=None):
    """Para motores con un solo origen de datos (sin repos): cambios + avisos + resultado."""
    nuevas, arregladas, antes, _ = cambios(nombre, problemas, leidos, ctx, extra)
    return {"ok": True, "metrica": metrica, "detalle": recortar(detalle),
            "avisos": textos_avisos(nuevas, arregladas, antes, problemas, nombres, solo_nuevas)}
