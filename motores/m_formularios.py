"""Revisa a dónde envían los formularios de cada portada."""
import re

from motores import webs, webs2

NOMBRE = "formularios"
FUNCION = "Comprueba que el destino (action o endpoint) de los formularios de la portada existe"
METRICA = "formularios rotos"
CADA_HORAS = 24

ENDPOINTS = [
    re.compile(r"""(?is)fetch\(\s*["']([^"']+)["']\s*,\s*\{[^}]*method\s*:\s*["']POST"""),
    re.compile(r"""(?is)\.open\(\s*["']POST["']\s*,\s*["']([^"']+)["']"""),
    re.compile(r"""(?i)\b(?:endpoint|form_?url|api_?url|action_?url)\s*[:=]\s*["']([^"']+)["']"""),
]
ROTOS = (404, 410, 502, 503, 504)


def formularios(html):
    """Lista de dicts con 'action' (o '') de cada <form>."""
    sal = []
    for m in re.finditer(r"(?is)<form\b([^>]*)>", html or ""):
        a = webs2.atributos(m.group(1))
        sal.append({"action": (a.get("action") or a.get("data-action") or a.get("data-endpoint") or "").strip()})
    return sal


def endpoints_en(textos):
    sal = []
    for t in textos:
        for pat in ENDPOINTS:
            for m in pat.finditer(t):
                e = m.group(1).strip()
                if e and "${" not in e and "{" not in e and e not in sal:
                    sal.append(e)
    return sal


def estado(u, dominio):
    """True si el destino parece roto."""
    c = webs2.codigo_de(u, "GET")
    if c == 0:
        return None
    if webs2.del_sitio(u, dominio):
        return c in ROTOS
    return c in (404, 410)


def revisar(n):
    base = webs.portada(n)
    r = webs.fetch(base)
    if not webs.cargada(r):
        return {"cargo": False}
    forms = formularios(r["texto"])
    destinos, sin_accion = [], 0
    for f in forms:
        u = webs2.absoluta(base, f["action"]) if f["action"] and not f["action"].lower().startswith("mailto:") else None
        if u and u.split("?")[0].rstrip("/") != base.rstrip("/"):
            if u not in destinos:
                destinos.append(u)
        elif not f["action"] or f["action"].startswith("#") or (u and u.split("?")[0].rstrip("/") == base.rstrip("/")):
            sin_accion += 1
    if sin_accion:
        src, linea = webs2.scripts(r["texto"])
        textos = list(linea)
        for s in src[:6]:
            u = webs2.absoluta(base, s)
            if u and webs2.del_sitio(u, n["dominio"]):
                t = webs.fetch(u)
                if webs.cargada(t):
                    textos.append(t["texto"])
        for e in endpoints_en(textos)[:5]:
            u = webs2.absoluta(base, e)
            if u and u not in destinos:
                destinos.append(u)
    p, rotos = {}, 0
    for u in destinos[:8]:
        if estado(u, n["dominio"]):
            rotos += 1
            p["form:" + u.replace("|", "%7C")] = f"Un formulario envía a {u} y ese destino no existe."
    return {"cargo": True, "problemas": p, "cuenta": rotos}


def run(ctx):
    return webs2.correr(NOMBRE, revisar, ctx, suma=True)
