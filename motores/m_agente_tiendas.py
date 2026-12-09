"""Motor: lee el estado que deja el director del repo agente-tiendas y avisa de lo que falla."""
from motores import comun, util_negocio, util_t3

NOMBRE = "agente_tiendas"
FUNCION = "Lee yarvis/estado.json de agente-tiendas y avisa de automatizaciones que fallan o de un estado parado"
METRICA = "problemas del agente de tiendas"
CADA_HORAS = 12
REPO = "ivanjalda/agente-tiendas"
HORAS_PARADO = 8


def run(ctx):
    est = util_negocio.json_repo(REPO, "yarvis/estado.json")
    if not isinstance(est, dict):
        return {"ok": False, "metrica": 0, "detalle": "No pude leer yarvis/estado.json de agente-tiendas (repo privado: hace falta GH_TOKEN); no cambio nada", "avisos": []}
    problemas = {}
    ahora = comun.ahora()
    f = util_negocio.parse_fecha(est.get("actualizado"))
    if f is not None and (ahora - f).total_seconds() > HORAS_PARADO * 3600:
        problemas["agente|estado_viejo"] = f"su estado no se actualiza desde hace más de {HORAS_PARADO} h."
    ejec = est.get("ejecuciones") if isinstance(est.get("ejecuciones"), dict) else {}
    for wf, d in sorted(ejec.items()):
        if not isinstance(d, dict):
            continue
        cod = wf.replace(".yml", "").replace("|", "_")
        if d.get("resultado") not in (None, "success"):
            problemas[f"agente|falla_{cod}"] = f"la automatización {wf} terminó con «{d.get('resultado')}»."
        elif int(d.get("fallos_recientes") or 0) >= 3:
            problemas[f"agente|inestable_{cod}"] = f"la automatización {wf} ha fallado {d.get('fallos_recientes')} veces hace poco."
    extra = util_negocio.json_repo(REPO, "yarvis/extra_problemas.json")
    for i, p in enumerate((extra or {}).get("problemas", []) if isinstance(extra, dict) else []):
        if isinstance(p, dict):
            cod = str(p.get("codigo") or f"extra{i}").replace("|", "_")
            txt = str(p.get("texto") or cod)
        else:
            cod, txt = f"extra{i}", str(p)
        problemas[f"agente|{cod}"] = txt[:160]
    nuevas, arregladas, prev = util_t3.cambios(NOMBRE, problemas, (), ctx.get("seco", False))
    avisos = []
    if nuevas:
        avisos.append("Agente-Tiendas: " + " ".join(problemas[k] for k in nuevas[:5]) + (f" Y {len(nuevas) - 5} más." if len(nuevas) > 5 else ""))
    if arregladas:
        avisos.append("Agente-Tiendas: arreglado, antes: " + " ".join((prev.get(k) or k.split("|", 1)[-1]) for k in arregladas[:4]))
    return {"ok": True, "metrica": len(problemas),
            "detalle": f"{len(ejec)} automatizaciones vistas, {len(problemas)} problemas", "avisos": avisos}
