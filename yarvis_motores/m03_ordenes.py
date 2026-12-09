"""Motor 3: órdenes (yarvis/ordenes.json) y resultados (yarvis/resultados.json) de cada negocio."""
from yarvis_motores import comun

NUMERO = 3
NOMBRE = "ordenes"
FUNCION = "Cuenta órdenes pendientes y sin respuesta de cada negocio y aprende cuánto tarda cada director en contestar"

PENDIENTE = ("pendiente", "nueva", "requiere_autorizacion", "esperando", "")
HECHA = ("hecha", "hecho", "ok", "completada", "ejecutada", "terminada", "done")


def _lista(d, claves):
    if isinstance(d, list):
        return d
    if isinstance(d, dict):
        for k in claves:
            if isinstance(d.get(k), list):
                return d[k]
    return []


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    primera = dict(mem.get("primera_vez", {}))
    por_neg, avisos, riesgo = {}, [], {}
    pendientes_total = sin_resp_total = 0
    for nombre, repo, _ in comun.NEGOCIOS:
        o = ctx.json_archivo(repo, "yarvis/ordenes.json")
        r = ctx.json_archivo(repo, "yarvis/resultados.json")
        if o is None:
            por_neg[nombre] = {"ordenes": None, "nota": "sin ordenes.json"}
            continue
        ordenes = _lista(o, ("ordenes", "items"))
        resultados = _lista(r, ("resultados", "items")) if r is not None else []
        ids_res = {str(x.get("id") or x.get("orden")) for x in resultados if isinstance(x, dict)}
        pend, sin_resp = [], []
        for i, x in enumerate(ordenes):
            if not isinstance(x, dict):
                continue
            oid = str(x.get("id") or x.get("orden") or i)
            est = str(x.get("estado", "")).lower()
            if est in HECHA:
                continue
            if est in PENDIENTE or est not in HECHA:
                pend.append(oid)
                clave = f"{repo}:{oid}"
                primera.setdefault(clave, comun.iso())
                if oid not in ids_res:
                    sin_resp.append(oid)
        por_neg[nombre] = {"ordenes": len(ordenes), "resultados": len(resultados), "pendientes": pend,
                           "sin_respuesta": sin_resp, "tiene_resultados": r is not None}
        pendientes_total += len(pend)
        sin_resp_total += len(sin_resp)
        viejas = [k for k in sin_resp if (comun.horas_desde(primera.get(f"{repo}:{k}")) or 0) > 24]
        if viejas:
            riesgo[nombre] = riesgo.get(nombre, 0) + 2
            avisos.append((f"orden_sin_respuesta:{nombre}:{len(viejas)}",
                           f"{nombre}: {len(viejas)} orden(es) llevan más de un día sin respuesta de su director."))
    leidos = [v for v in por_neg.values() if v.get("ordenes") is not None]
    return {"ok": True, "metrica": sin_resp_total,
            "resumen": f"{pendientes_total} órdenes pendientes, {sin_resp_total} sin respuesta; {len(leidos)} negocios con ordenes.json",
            "datos": {"por_negocio": por_neg}, "avisos": avisos[:5], "riesgo": riesgo,
            "aprendido": {"primera_vez": {k: v for k, v in primera.items() if comun.horas_desde(v) is not None and comun.horas_desde(v) < 24 * 30}}}
