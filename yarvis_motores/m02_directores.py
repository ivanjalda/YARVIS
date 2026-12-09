"""Motor 2: frescura de yarvis/estado.json (informe del director) de cada negocio."""
from yarvis_motores import comun

NUMERO = 2
NOMBRE = "directores"
FUNCION = "Mide cuánto hace que cada director actualizó su estado y aprende su ritmo normal para saber cuándo es raro"


def _fecha(d):
    if not isinstance(d, dict):
        return None
    for k in ("actualizado", "updated", "fecha", "ultima_actualizacion", "generado"):
        if isinstance(d.get(k), str):
            f = comun.desde_iso(d[k]) or comun.desde_iso(d[k][:19])
            if f:
                return f
    return None


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    vistas = dict(mem.get("fechas", {}))    # negocio -> lista de fechas distintas vistas
    por_neg, riesgo, avisos, obsoletos, sin = {}, {}, [], 0, []
    for nombre, repo, _ in comun.NEGOCIOS:
        d = ctx.json_archivo(repo, "yarvis/estado.json")
        if d is None:
            sin.append(nombre)
            por_neg[nombre] = {"estado": "sin yarvis/estado.json"}
            riesgo[nombre] = riesgo.get(nombre, 0) + 2
            continue
        f = _fecha(d)
        hist = sorted(set(vistas.get(nombre, []) + ([comun.iso(f)] if f else [])))[-30:]
        vistas[nombre] = hist
        ts = [comun.desde_iso(x) for x in hist]
        saltos = [(b - a).total_seconds() / 3600 for a, b in zip(ts, ts[1:]) if a and b]
        ritmo = comun.mediana(saltos)
        edad = comun.horas_desde(f) if f else None
        limite = max(36.0, 3 * ritmo) if ritmo else 48.0
        viejo = edad is None or edad > limite
        por_neg[nombre] = {"actualizado": comun.iso(f) if f else None, "edad_horas": round(edad, 1) if edad is not None else None,
                           "ritmo_normal_horas": round(ritmo, 1) if ritmo else None, "limite_horas": round(limite, 1),
                           "obsoleto": viejo}
        if viejo:
            obsoletos += 1
            riesgo[nombre] = riesgo.get(nombre, 0) + 2
            avisos.append((f"director_viejo:{nombre}",
                           f"{nombre}: su director no se actualiza desde hace {comun.dias_texto(edad)}."))
    return {"ok": len(sin) < len(comun.NEGOCIOS), "metrica": obsoletos,
            "resumen": f"{obsoletos} directores sin actualizar a tiempo; {len(sin)} sin archivo de estado",
            "datos": {"por_negocio": por_neg}, "avisos": avisos[:6], "riesgo": riesgo,
            "aprendido": {"fechas": vistas}}
