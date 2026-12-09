"""Revisa el favicon y el manifest de cada web."""
import re

from motores import comun, webs, webs2

NOMBRE = "favicon_manifest"
FUNCION = "Comprueba que el favicon responde y que, si la web es instalable, su manifest responde y tiene nombre"
METRICA = "webs con fallos de favicon o manifest"
CADA_HORAS = 24


def revisar(n):
    base = webs.portada(n)
    r = webs.fetch(base)
    if not webs.cargada(r):
        return {"cargo": False}
    html = r["texto"]
    p = {}
    iconos, manifest = [], ""
    for l in webs2.etiquetas(html, "link"):
        rel = (l.get("rel") or "").lower()
        if "manifest" in rel:
            manifest = l.get("href", "")
        elif "icon" in rel and "mask-icon" not in rel:
            iconos.append(l.get("href", ""))
    if any(i.strip().lower().startswith("data:") for i in iconos):
        pass
    else:
        urls = [u for u in (webs2.absoluta(base, i) for i in iconos) if u][:4]
        declarado = bool(urls)
        if not urls:
            urls = [base + "favicon.ico"]
        if not any(webs2.codigo_de(u) == 200 for u in urls):
            p["favicon"] = ("El favicon declarado no responde." if declarado
                            else "La web no tiene favicon (ni etiqueta ni /favicon.ico).")
    if manifest:
        u = webs2.absoluta(base, manifest)
        c, d = comun.http_json(u, {"User-Agent": webs.UA}) if u else (404, "")
        if c != 200:
            p["manifest"] = f"El manifest ({u or manifest}) no responde (error {c})."
        elif not (isinstance(d, dict) and (d.get("name") or d.get("short_name"))):
            p["manifest"] = "El manifest no es válido o no tiene nombre."
    elif re.search(r"serviceWorker\s*\.\s*register", html):
        p["manifest"] = "La web se puede instalar (service worker) pero no enlaza ningún manifest."
    return {"cargo": True, "problemas": p}


def run(ctx):
    return webs2.correr(NOMBRE, revisar, ctx)
