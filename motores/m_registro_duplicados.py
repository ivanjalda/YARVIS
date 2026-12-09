"""Motor: avisa de líneas repetidas exactas en el «Registro de la noche» de noche/plan.md."""
import os

from motores import comun, util_t4

NOMBRE = "registro_duplicados"
FUNCION = "Busca líneas repetidas exactas en el «Registro de la noche» de noche/plan.md"
METRICA = "líneas distintas que aparecen repetidas en el registro"
CADA_HORAS = 12
RUTA = "noche/plan.md"
TITULO = "Registro de la noche"


def _leer(ctx):
    try:
        with open(os.path.join(comun.RAIZ, RUTA), encoding="utf-8") as f:
            return f.read()
    except Exception:  # noqa: BLE001
        pass
    try:
        return comun.raw((ctx or {}).get("repo", "ivanjalda/YARVIS"), RUTA)
    except Exception:  # noqa: BLE001
        return None


def _seccion(texto, titulo):
    out, dentro, hallada = [], False, False
    for l in texto.splitlines():
        if l.startswith("## "):
            if dentro:
                break
            dentro = hallada = l.startswith("## " + titulo)
            continue
        if dentro:
            out.append(l)
    return out, hallada


def run(ctx):
    texto = _leer(ctx)
    if not texto:
        return {"ok": False, "metrica": None, "detalle": f"No pude leer {RUTA}; no cambio nada", "avisos": []}
    lineas, hallada = _seccion(texto, TITULO)
    if not hallada:
        return {"ok": False, "metrica": None, "detalle": f"En {RUTA} no encuentro la sección «{TITULO}»", "avisos": []}
    cuenta = {}
    for l in lineas:
        t = l.strip()
        if t and not set(t) <= set("-_*= |"):
            cuenta[t] = cuenta.get(t, 0) + 1
    problemas = {f"registro|{util_t4.huella(t)}": f"Hay una línea repetida {n} veces en el registro: «{t[:70]}»."
                 for t, n in cuenta.items() if n > 1}
    return util_t4.resultado_simple(
        NOMBRE, problemas, {"registro"}, ctx, {"registro": "Registro de la noche"},
        f"{len(problemas)} líneas repetidas de {sum(cuenta.values())} en el registro de la noche", len(problemas))
