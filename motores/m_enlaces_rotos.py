"""Busca enlaces internos rotos en la portada de cada web."""
import re
import urllib.parse

from motores import webs

NOMBRE = "enlaces_rotos"
FUNCION = "Revisa los enlaces internos de cada portada (máximo 60 por web) y detecta los que dan error 4xx/5xx"
METRICA = "enlaces internos rotos"
CADA_HORAS = 24
MAXIMO = 60
IGNORAR = {429}  # el servidor solo frena a robots; 401/403 sí cuentan como error si el cliente los ve


def internos(html, dominio, base):
    p = webs.Pagina(html)
    vistos, lista = set(), []
    for h in p.anchors:
        h = h.strip()
        if not h or re.match(r"(?i)^(mailto:|tel:|javascript:|sms:|data:|#)", h):
            continue
        u = urllib.parse.urljoin(base, h)
        s = urllib.parse.urlsplit(u)
        if s.scheme not in ("http", "https") or not webs.mismo_sitio(s.netloc, dominio):
            continue
        u = urllib.parse.urlunsplit((s.scheme, s.netloc, s.path or "/", s.query, ""))
        if u not in vistos:
            vistos.add(u)
            lista.append(u)
    return lista[:MAXIMO]


def run(ctx):
    negocios = webs.negocios()
    nombres = {n["dominio"]: n["nombre"] for n in negocios}
    pags = webs.paralelo(lambda n: webs.fetch(webs.portada(n)), negocios)
    no_cargadas, tareas = [], []
    for n, r in zip(negocios, pags):
        if "_error" in r or not webs.cargada(r):
            no_cargadas.append(n["dominio"])
            continue
        for u in internos(r["texto"], n["dominio"], webs.portada(n)):
            tareas.append((n["dominio"], u))
    res = webs.paralelo(lambda t: webs.fetch(t[1], espera=15)["codigo"], tareas, hilos=8)
    problemas = {}
    for (dom, u), c in zip(tareas, res):
        if isinstance(c, int) and 400 <= c < 600 and c not in IGNORAR:
            problemas[f"{dom}|{u}"] = f"El enlace {u} da error {c}."
    nuevas = webs.nuevos(NOMBRE, problemas, no_cargadas, ctx.get("seco", False))
    detalle = f"{len(tareas)} enlaces revisados, {len(problemas)} rotos"
    if no_cargadas:
        detalle += f"; portada sin cargar: {len(no_cargadas)}"
    return {"ok": len(no_cargadas) < len(negocios), "metrica": len(problemas), "detalle": detalle,
            "avisos": webs.avisos_por_web(nuevas, problemas, nombres)}
