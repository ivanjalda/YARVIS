"""Motor 7: noche/propuestas/ y respaldo/pendiente_revision.json (lo que Claude debe revisar)."""
import re
from yarvis_motores import comun

NUMERO = 7
NOMBRE = "propuestas_respaldo"
FUNCION = "Cuenta las propuestas que dejaron las IA de respaldo y siguen sin revisar por Claude, con su antigüedad"


def run(ctx):
    pend = ctx.local_json("respaldo/pendiente_revision.json", {}) or {}
    lista = pend.get("pendientes", []) if isinstance(pend, dict) else []
    archivos = [a for a in ctx.listar("noche/propuestas") if a.endswith(".md") and not a.endswith("LEEME.md")]
    por_dia = {}
    for a in archivos:
        m = re.search(r"propuestas/(\d{4}-\d{2}-\d{2})/", a)
        d = m.group(1) if m else "sin fecha"
        por_dia[d] = por_dia.get(d, 0) + 1
    ant = []
    por_neg = {}
    for p in lista:
        f = p.get("fecha")
        if f:
            ant.append(comun.horas_desde(comun.desde_iso(f + "T00:00:00Z")) or 0)
        for n in comun.reconocer((p.get("ruta", "") + " " + p.get("negocio", ""))):
            por_neg[n] = por_neg.get(n, 0) + 1
    mas_vieja = max(ant) if ant else 0
    avisos = []
    if lista and mas_vieja > 48:
        avisos.append((f"respaldo_sin_revisar:{len(lista)}", f"Hay {len(lista)} propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene {comun.dias_texto(mas_vieja)}."))
    return {"ok": True, "metrica": len(lista),
            "resumen": f"{len(lista)} propuestas pendientes de revisión de {len(archivos)} guardadas",
            "datos": {"pendientes": [p.get("ruta") for p in lista], "archivos_por_dia": por_dia, "por_negocio": por_neg,
                      "mas_antigua_horas": round(mas_vieja, 1)},
            "avisos": avisos, "riesgo": {n: 1 for n in por_neg}, "aprendido": {}}
