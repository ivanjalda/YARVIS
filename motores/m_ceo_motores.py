"""Motor: lista los motores del repo del CEO y mira si cada uno deja su estado al día."""
import re

from motores import comun, util_negocio, util_t3

NOMBRE = "ceo_motores"
FUNCION = "Lista los motores del CEO-Community16 y avisa de los que no dejan estado o lo tienen parado"
METRICA = "motores del CEO sin estado o con estado parado"
CADA_HORAS = 12
REPO = "ivanjalda/CEO-Community16"
HORAS_PARADO = 36
CLAVES_FECHA = ("revisado", "actualizado", "fecha", "ultima", "generado")
NO_MOTORES = {"comun", "__init__"}


def _fecha_estado(d):
    if isinstance(d, dict):
        for k in CLAVES_FECHA:
            f = util_negocio.parse_fecha(d.get(k))
            if f:
                return f
    return None


def run(ctx):
    rutas = util_negocio.arbol(REPO)
    if rutas is None:
        return {"ok": False, "metrica": 0, "detalle": "No pude leer el repo del CEO (es privado: hace falta GH_TOKEN); no cambio nada", "avisos": []}
    motores = sorted(re.sub(r"\.py$", "", r.split("/")[-1]) for r in util_negocio.filtrar(rutas, ["ceo/motores/*.py"]))
    motores = [m for m in motores if m not in NO_MOTORES]
    if not motores:
        return {"ok": True, "metrica": 0, "detalle": "El repo del CEO no expone motores en ceo/motores", "avisos": []}
    estados = set(re.sub(r"\.json$", "", r.split("/")[-1]) for r in util_negocio.filtrar(rutas, ["estado/*.json"]))
    ahora = comun.ahora()
    problemas = {}
    for m in motores:
        if m not in estados:
            problemas[f"ceo|sin_{m}"] = f"el motor «{m}» no deja estado en estado/{m}.json."
            continue
        f = _fecha_estado(util_negocio.json_repo(REPO, f"estado/{m}.json"))
        if f is not None and (ahora - f).total_seconds() > HORAS_PARADO * 3600:
            problemas[f"ceo|viejo_{m}"] = f"el motor «{m}» no actualiza su estado desde hace más de {HORAS_PARADO} h."
    nuevas, arregladas, prev = util_t3.cambios(NOMBRE, problemas, (), ctx.get("seco", False))
    avisos = []
    if nuevas:
        lista = [problemas[k] for k in nuevas]
        avisos.append("CEO: " + " ".join(lista[:5]) + (f" Y {len(lista) - 5} más." if len(lista) > 5 else ""))
    if arregladas:
        avisos.append("CEO: vuelven a estar al día " + str(len(arregladas)) + " motor(es) que antes fallaban.")
    return {"ok": True, "metrica": len(problemas),
            "detalle": f"{len(motores)} motores del CEO, {len(problemas)} sin estado o parados", "avisos": avisos}
