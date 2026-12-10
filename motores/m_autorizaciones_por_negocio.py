"""Motor: cuenta los puntos pendientes de autorizaciones.md que nombran cada marca."""
import os
import re
import unicodedata

from motores import comun, negocios, util_t4, util_t6e

NOMBRE = "autorizaciones_por_negocio"
FUNCION = "Cuenta los puntos de noche/autorizaciones.md que nombran cada marca y avisa si una pasa de 10 pendientes"
METRICA = "marcas con más de 10 puntos pendientes"
CADA_HORAS = 24
LIMITE = 10
PUNTO = re.compile(r"^\s*(\d+)\.\s+\S")
SEP = r"[\s\-_]*"


def _norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode()
    return t.lower()


def _regex(n):
    """Expresión que reconoce el nombre de la marca (con espacios o guiones) o su dominio."""
    partes = []
    palabras = [re.escape(p) for p in re.split(r"[\s\-_]+", _norm(n["nombre"])) if p]
    if palabras:
        partes.append(SEP.join(palabras))
    if n.get("dominio"):
        partes.append(re.escape(_norm(n["dominio"])))
    return re.compile(r"(?<![a-z0-9])(?:" + "|".join(partes) + r")(?![a-z0-9])")


def _leer(ctx):
    try:
        with open(os.path.join(comun.RAIZ, "noche", "autorizaciones.md"), encoding="utf-8") as f:
            return f.read()
    except Exception:  # noqa: BLE001
        pass
    try:
        return comun.raw((ctx or {}).get("repo", "ivanjalda/YARVIS"), "noche/autorizaciones.md")
    except Exception:  # noqa: BLE001
        return None


def puntos(texto):
    """Textos de los puntos numerados pendientes (con sus líneas de detalle); lo de '## Hecho' no cuenta."""
    res, en_hecho, abierto = [], False, False
    for l in texto.splitlines():
        if l.startswith("#"):
            abierto = False
            if l.startswith("## "):
                en_hecho = l.startswith("## Hecho")
            continue
        if en_hecho:
            continue
        if PUNTO.match(l):
            res.append(l)
            abierto = True
        elif abierto and l.strip():
            res[-1] += " " + l.strip()
    return res


def run(ctx):
    texto = _leer(ctx)
    if not texto:
        return {"ok": False, "metrica": 0, "detalle": "No pude leer noche/autorizaciones.md; no cambio nada", "avisos": []}
    pend = [_norm(p) for p in puntos(texto)]
    marcas = [n for n in negocios.NEGOCIOS if len(n["nombre"]) >= 4]  # «CEO» es interno, no una marca
    cuentas, nombres = {}, {}
    for n in marcas:
        rx = _regex(n)
        clave = n["repo"].split("/")[-1]
        cuentas[clave] = sum(1 for p in pend if rx.search(p))
        nombres[clave] = n["nombre"]
    altas = {k: c for k, c in cuentas.items() if c > LIMITE}
    problemas = {f"{k}|pendientes": f"Tiene {c} puntos esperando tu sí; conviene resolverlos juntos." for k, c in altas.items()}
    top = sorted(((c, nombres[k]) for k, c in cuentas.items() if c), reverse=True)[:5]
    det = f"{len(pend)} puntos pendientes, {len(altas)} marcas con más de {LIMITE}"
    if top:
        det += ". Más puntos: " + ", ".join(f"{n} ({c})" for c, n in top)
    nuevas, arregladas, antes, _ = util_t4.cambios(NOMBRE, problemas, set(cuentas), ctx)
    return {"ok": True, "metrica": len(altas), "detalle": util_t4.recortar(det),
            "avisos": util_t4.textos_avisos(nuevas, arregladas, antes, problemas, nombres)}
