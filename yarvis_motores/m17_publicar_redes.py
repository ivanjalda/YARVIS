"""Motor 17: valor de publicar_redes en yarvis/negocio.json de cada negocio."""
from yarvis_motores import comun

NUMERO = 17
NOMBRE = "publicar_redes"
FUNCION = "Lee la regla de publicación en redes de cada negocio y avisa de las que no siguen la regla vigente"
VIGENTE = "auto_con_veto"


def _buscar(o, clave="publicar_redes", prof=0):
    if prof > 6:
        return None
    if isinstance(o, dict):
        if clave in o:
            return o[clave]
        for v in o.values():
            r = _buscar(v, clave, prof + 1)
            if r is not None:
                return r
    elif isinstance(o, list):
        for v in o:
            r = _buscar(v, clave, prof + 1)
            if r is not None:
                return r
    return None


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    antes = mem.get("valores", {})
    valores, distintos, sin, riesgo, avisos = {}, [], [], {}, []
    for nombre, repo, _ in comun.NEGOCIOS:
        d = ctx.json_archivo(repo, "yarvis/negocio.json")
        if d is None:
            sin.append(nombre)
            continue
        v = _buscar(d)
        valores[nombre] = v if v is not None else "sin_definir"
        if valores[nombre] != VIGENTE:
            distintos.append(nombre)
            riesgo[nombre] = 1
        if nombre in antes and antes[nombre] != valores[nombre]:
            avisos.append((f"redes_cambia:{nombre}:{valores[nombre]}", f"{nombre}: la regla de publicar en redes pasó de «{antes[nombre]}» a «{valores[nombre]}»."))
    if len(sin) == 16:
        return {"ok": False, "metrica": 0, "resumen": "No pude leer ningún negocio.json", "datos": {}, "avisos": []}
    cuenta = {}
    for v in valores.values():
        cuenta[str(v)] = cuenta.get(str(v), 0) + 1
    if distintos:
        avisos.append((f"redes_no_vigente:{','.join(sorted(distintos))[:60]}", f"{len(distintos)} negocios no tienen la regla «{VIGENTE}» en publicar_redes: {', '.join(sorted(distintos)[:6])}."))
    return {"ok": True, "metrica": len(distintos), "resumen": f"publicar_redes: " + ", ".join(f"{k} ×{v}" for k, v in sorted(cuenta.items())),
            "datos": {"valores": valores, "sin_archivo": sin}, "avisos": avisos[:4], "riesgo": riesgo, "aprendido": {"valores": valores}}
