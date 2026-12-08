"""Motor: comprueba que cada director de repo ha escrito yarvis/estado.json hace menos de 6 h."""
import datetime as dt
import json
import os

from motores import comun, negocios

NOMBRE = "directores_frescos"
FUNCION = "Lista los repos cuyo director lleva más de 6 h sin actualizar yarvis/estado.json o no lo tiene"
METRICA = "directores sin actualizar"
CADA_HORAS = 3

MAX_HORAS = 6
CLAVES = ("actualizado", "updated", "updated_at", "ultima", "ultima_vez", "timestamp", "fecha", "generado", "ts", "hora")


def _fecha(texto):
    if not isinstance(texto, str):
        return None
    d = comun.desde_iso(texto)
    if d:
        return d
    try:
        d = dt.datetime.fromisoformat(texto.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except Exception:
        return None


def _edad_horas(repo):
    """Horas desde la última actualización, o None si no hay archivo."""
    txt = comun.raw(repo, "yarvis/estado.json")
    if txt is None:
        return None
    try:
        datos = json.loads(txt)
    except Exception:
        datos = None
    fecha = None
    if isinstance(datos, dict):
        for k in CLAVES:
            fecha = _fecha(datos.get(k))
            if fecha:
                break
    if not fecha:  # plan B: fecha del último cambio del archivo
        c, d = comun.gh(f"/repos/{repo}/commits?path=yarvis/estado.json&per_page=1")
        if c == 200 and isinstance(d, list) and d:
            fecha = _fecha(((d[0].get("commit") or {}).get("committer") or {}).get("date"))
    if not fecha:
        return 9999.0
    return max((comun.ahora() - fecha).total_seconds() / 3600, 0)


def run(ctx):
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    antes = (comun.leer_json(ruta, {}) or {}).get("tarde", {})
    tarde, ok_n, saltados = {}, 0, 0
    hay_token = bool(comun.env("GH_TOKEN"))
    for n in negocios.NEGOCIOS:
        if n.get("privado") and not hay_token:
            saltados += 1
            continue
        nombre = n["repo"].split("/")[-1]
        try:
            h = _edad_horas(n["repo"])
        except Exception as e:
            return {"ok": False, "metrica": 0, "detalle": f"Error leyendo {nombre}: {e}", "avisos": []}
        if h is None:
            tarde[nombre] = "no tiene yarvis/estado.json"
        elif h > MAX_HORAS:
            tarde[nombre] = "sin actualizar desde hace %d h" % min(h, 999) if h < 9999 else "estado.json sin fecha"
        else:
            ok_n += 1
    if ok_n == 0 and len(tarde) >= 5 and all(v.startswith("no tiene") for v in tarde.values()):
        return {"ok": False, "metrica": 0, "detalle": "No encuentro yarvis/estado.json en ningún repo: parece que no hay conexión con GitHub", "avisos": []}
    avisos = []
    nuevos = sorted(k for k in tarde if k not in antes)
    vueltos = sorted(k for k in antes if k not in tarde)
    if nuevos:
        avisos.append("Directores sin dar señales: " + "; ".join(f"{k} ({tarde[k]})" for k in nuevos[:10])
                      + (f" (y {len(nuevos) - 10} más)" if len(nuevos) > 10 else ""))
    if vueltos:
        avisos.append("Ya han vuelto a actualizar: " + ", ".join(vueltos[:10]))
    if not ctx.get("seco"):
        comun.guardar_json(ruta, {"tarde": tarde, "ultima": comun.iso()})
    det = f"{ok_n} directores al día, {len(tarde)} sin actualizar"
    if saltados:
        det += f" ({saltados} privados sin permiso, no revisados)"
    return {"ok": True, "metrica": len(tarde), "detalle": det, "avisos": avisos}
