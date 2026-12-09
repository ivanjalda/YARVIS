"""Motor: sigue cuántas URLs tiene el sitemap de cada web y manda un resumen de crecimiento una vez por semana."""
import datetime as _dt
import re

from motores import comun, util_negocio, webs

NOMBRE = "crecimiento_paginas"
FUNCION = "Cuenta las URLs del sitemap de cada negocio y manda un resumen semanal de cuánto crecen"
METRICA = "páginas nuevas en los sitemaps en 7 días"
CADA_HORAS = 24
LOC = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>", re.I)
MAX_SERIE = 60


def _contar(dominio):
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


def _semana(d):
    a, s, _ = d.isocalendar()
    return f"{a}-W{s:02d}"


def run(ctx):
    mem = util_negocio.memoria(NOMBRE) or {}
    series = mem.get("series", {})
    hoy = comun.ahora()
    dia = comun.iso(hoy)[:10]
    negocios = webs.negocios()
    nombres = {n["dominio"]: n["nombre"] for n in negocios}
    lectura = {}
    for n in negocios:
        c = _contar(n["dominio"])
        if c:
            lectura[n["dominio"]] = c
    if not lectura:
        return {"ok": False, "metrica": 0, "detalle": "No pude leer ningún sitemap (sin conexión); no cambio nada", "avisos": []}
    for d, c in lectura.items():
        series[d] = ([p for p in series.get(d, []) if p.get("dia") != dia] + [{"dia": dia, "n": c}])[-MAX_SERIE:]
    limite = (hoy - _dt.timedelta(days=7)).strftime("%Y-%m-%d")
    filas = []
    for d, serie in series.items():
        if d not in lectura:
            continue
        base = [p for p in serie if p.get("dia", "9") <= limite]
        if base:
            filas.append((d, base[-1]["n"], lectura[d]))
    crecimiento = sum(b - a for _, a, b in filas)
    avisos = []
    semana = _semana(hoy)
    if filas and mem.get("semana") != semana:
        sube = sorted(((b - a, d) for d, a, b in filas if b > a), reverse=True)
        baja = sorted(((b - a, d) for d, a, b in filas if b < a))
        igual = sum(1 for _, a, b in filas if a == b)
        total_a, total_b = sum(a for _, a, _ in filas), sum(b for _, _, b in filas)
        txt = f"Resumen semanal de páginas en los sitemaps: {total_a} → {total_b} ({crecimiento:+d})."
        if sube:
            txt += " Crecen: " + ", ".join(f"{nombres.get(d, d)} +{n}" for n, d in sube[:5]) + "."
        if baja:
            txt += " Bajan: " + ", ".join(f"{nombres.get(d, d)} {n}" for n, d in baja[:5]) + "."
        if igual:
            txt += f" Sin cambios: {igual}."
        avisos.append(txt)
        mem["semana"] = semana
    mem["series"] = series
    util_negocio.guardar(NOMBRE, mem, ctx)
    return {"ok": True, "metrica": crecimiento,
            "detalle": f"{len(lectura)} sitemaps leídos; {crecimiento:+d} páginas en 7 días" if filas else f"{len(lectura)} sitemaps leídos; aún sin 7 días de historial",
            "avisos": avisos}
