"""Informa de qué webs cargan ya su analítica con consentimiento."""
import re

from motores import webs, webs2

NOMBRE = "analitica_estado"
FUNCION = "Informa de qué webs cargan su script de analítica con consentimiento y cuáles no (solo avisa de cambios)"
METRICA = "webs con analítica cargada"
CADA_HORAS = 24

PATRON = re.compile(r"(?i)analitica|analytics|consent|gtag|googletagmanager|plausible|umami|clarity|matomo|fbevents|cookie")
EN_LINEA = re.compile(r"gtag\s*\(|googletagmanager|dataLayer\s*=|plausible|clarity\(|_paq\.push")


def analitica_de(html, base, dominio):
    """Lista de scripts de analítica que se cargan (los de la propia web deben responder)."""
    src, linea = webs2.scripts(html)
    encontrados = []
    for s in src:
        u = webs2.absoluta(base, s)
        if not u or not PATRON.search(u.split("?")[0].rsplit("/", 1)[-1] + " " + webs2.host(u)):
            continue
        if webs2.del_sitio(u, dominio) and webs2.codigo_de(u) != 200:
            continue
        encontrados.append(u.split("?")[0].rsplit("/", 1)[-1] or u)
    if any(EN_LINEA.search(t) for t in linea):
        encontrados.append("script en la página")
    return sorted(set(encontrados))


def run(ctx):
    seco = ctx.get("seco", False)
    negocios = webs.negocios()
    nombres = {n["dominio"]: n["nombre"] for n in negocios}

    def uno(n):
        r = webs.fetch(webs.portada(n))
        if not webs.cargada(r):
            return {"cargo": False}
        return {"cargo": True, "scripts": analitica_de(r["texto"], webs.portada(n), n["dominio"])}

    res = webs.paralelo(uno, negocios)
    con, sin, ausentes = {}, [], []
    for n, r in zip(negocios, res):
        if not r or "_error" in r or not r.get("cargo"):
            ausentes.append(n["dominio"])
        elif r["scripts"]:
            con[n["dominio"]] = r["scripts"]
        else:
            sin.append(n["dominio"])
    if len(ausentes) == len(negocios):
        return {"ok": False, "metrica": 0, "detalle": "No pude cargar ninguna web desde aquí; no cambio nada", "avisos": []}
    mem = webs.memoria(NOMBRE)
    primera = "con" not in mem
    antes = set(mem.get("con", []))
    ahora = set(con) | (antes & set(ausentes))  # una web que no cargó conserva su estado anterior
    avisos = []
    if not primera:
        perdidas = sorted(d for d in antes - ahora if d in nombres)
        ganadas = sorted(d for d in ahora - antes)
        if perdidas:
            avisos.append("Dejó de cargar la analítica en: " + ", ".join(f"{nombres[d]} ({d})" for d in perdidas) + ".")
        if ganadas:
            avisos.append("Ya carga la analítica en: " + ", ".join(f"{nombres[d]} ({d})" for d in ganadas) + ".")
    webs.guardar(NOMBRE, {"con": sorted(ahora)}, seco)
    detalle = f"{len(con)} de {len(negocios) - len(ausentes)} webs cargan analítica"
    if sin:
        detalle += "; sin analítica: " + ", ".join(sorted(sin))
    if ausentes:
        detalle += f"; sin cargar: {len(ausentes)}"
    return {"ok": True, "metrica": len(con), "detalle": detalle, "avisos": avisos}
