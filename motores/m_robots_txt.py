"""Revisa el robots.txt de cada web."""
from motores import webs, webs2

NOMBRE = "robots_txt"
FUNCION = "Comprueba que cada web tiene robots.txt, que no bloquea todo a los buscadores y que enlaza un sitemap que responde"
METRICA = "webs con problemas en robots.txt"
CADA_HORAS = 24


def analizar(texto):
    """(bloquea_todo, [sitemaps]) de un robots.txt."""
    agentes, en_reglas, bloquea, mapas = [], False, False, []
    for linea in (texto or "").splitlines():
        l = linea.split("#")[0].strip()
        if ":" not in l:
            continue
        k, v = l.split(":", 1)
        k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            if en_reglas:
                agentes, en_reglas = [], False
            agentes.append(v.lower())
        elif k in ("disallow", "allow"):
            en_reglas = True
            if k == "disallow" and v in ("/", "/*") and "*" in agentes:
                bloquea = True
        elif k == "sitemap" and v:
            mapas.append(v)
    return bloquea, mapas


def revisar(n):
    base = webs.portada(n)
    r = webs.fetch(base + "robots.txt")
    if r["codigo"] == 0:
        return {"cargo": False}
    p = {}
    cuerpo = r["texto"] or ""
    if r["codigo"] != 200:
        p["falta"] = f"No responde el robots.txt (error {r['codigo']})."
    elif "user-agent" not in cuerpo.lower() and "<html" in cuerpo.lower():
        p["falta"] = "El robots.txt no existe: devuelve una página web en su lugar."
    else:
        bloquea, mapas = analizar(cuerpo)
        if bloquea:
            p["bloquea"] = "El robots.txt bloquea toda la web a los buscadores (Disallow: /)."
        if not mapas:
            p["sitemap"] = "El robots.txt no enlaza ningún sitemap."
        else:
            for m in mapas[:3]:
                u = webs2.absoluta(base, m)
                c = webs2.codigo_de(u) if u else 404
                if c >= 400:
                    p["sitemap_roto"] = f"El sitemap del robots.txt ({u or m}) no responde (error {c})."
                    break
    return {"cargo": True, "problemas": p}


def run(ctx):
    return webs2.correr(NOMBRE, revisar, ctx)
