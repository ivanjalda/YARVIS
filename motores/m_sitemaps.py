"""Motor: comprueba /sitemap.xml de cada dominio y cuántas URLs tiene."""
import os
import re

from motores import comun, negocios

NOMBRE = "sitemaps"
FUNCION = "Comprueba el sitemap.xml de cada web, cuenta sus URLs, guarda la serie y avisa si baja más de un 20 %"
METRICA = "URLs totales en sitemaps"
CADA_HORAS = 24

LOC = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>", re.I)
MAX_SERIE = 30


def _contar(dominio):
    """Número de URLs del sitemap, o None si no responde bien."""
    c, cuerpo = comun.http_json(f"https://{dominio}/sitemap.xml", espera=20)
    if c != 200 or not isinstance(cuerpo, str):
        return None
    locs = LOC.findall(cuerpo)
    if "<sitemapindex" in cuerpo.lower():
        total = 0
        for sub in locs[:10]:
            c2, b2 = comun.http_json(sub, espera=20)
            if c2 == 200 and isinstance(b2, str):
                total += len(LOC.findall(b2))
        return total
    return len(locs)


def run(ctx):
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    datos = comun.leer_json(ruta, {}) or {}
    series = datos.get("series", {})
    caidos_antes = set(datos.get("caidos", []))
    hoy = comun.iso()[:10]
    caidos, total_urls, total, avisos, consultados = [], 0, 0, [], 0
    bajadas, nuevos_series = [], {}
    for n in negocios.NEGOCIOS:
        d = n.get("dominio")
        if not d:
            continue
        total += 1
        cuenta = _contar(d)
        serie = list(series.get(d, []))
        if cuenta is None or cuenta == 0:
            caidos.append(d)
            nuevos_series[d] = serie
            continue
        consultados += 1
        total_urls += cuenta
        previas = [p for p in serie if p.get("dia") != hoy]
        if previas and previas[-1]["n"] > 0 and cuenta < previas[-1]["n"] * 0.8:
            bajadas.append(f"{d} ({previas[-1]['n']} → {cuenta})")
        serie = previas + [{"dia": hoy, "n": cuenta}]
        nuevos_series[d] = serie[-MAX_SERIE:]
    if total and consultados == 0 and len(caidos) == total:
        return {"ok": False, "metrica": 0, "detalle": "No pude leer ningún sitemap (sin conexión o todas las webs fallan)", "avisos": []}
    nuevos = sorted(d for d in caidos if d not in caidos_antes)
    vueltos = sorted(d for d in caidos_antes if d not in caidos)
    if nuevos:
        avisos.append("Sitemap que no responde o está vacío: " + ", ".join(nuevos))
    if vueltos:
        avisos.append("Sitemap que vuelve a funcionar: " + ", ".join(vueltos))
    if bajadas:
        avisos.append("El sitemap ha perdido más de un 20 % de páginas: " + "; ".join(bajadas))
    if not ctx.get("seco"):
        comun.guardar_json(ruta, {"series": nuevos_series, "caidos": sorted(caidos), "ultima": comun.iso()})
    return {"ok": True, "metrica": total_urls,
            "detalle": f"{consultados} de {total} sitemaps leídos, {total_urls} URLs en total"
                       + (f"; sin sitemap: {', '.join(sorted(caidos))}" if caidos else ""),
            "avisos": avisos}
