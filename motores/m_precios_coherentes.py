"""Motor: compara el precio de plan/suscripción de la portada con el de su página de precios. Solo informa."""
import re

from motores import util_t3, webs, webs2

NOMBRE = "precios_coherentes"
FUNCION = "Compara los precios de plan o suscripción visibles en la portada con los de su página Premium/precios (solo informa)"
METRICA = "webs con precios distintos entre portada y página de precios"
CADA_HORAS = 24

NUM = r"\d{1,3}(?:[.,]\d{3})+(?:[.,]\d{1,2})?|\d{1,5}(?:[.,]\d{1,2})?"
PRECIO = re.compile(r"(?:(?:US\$|\$|USD|€|EUR)\s?(" + NUM + r")(?!\d))|(?:(?<![\d.,])(" + NUM + r")\s?(?:€|\$|USD\b|EUR\b|dólares|euros))", re.I)
PLAN = r"premium|\bpro\b|\bplan|suscrip|subscri|membres|membership"
UNIDAD = r"/\s?(?:mes|month|año|year)|al mes|per month|per year|monthly|mensual|anual|annual"
ANTES = re.compile("(?i)" + PLAN)
DESPUES = re.compile("(?i)" + PLAN + "|" + UNIDAD)
ENLACE = re.compile(r"(?i)premium|pricing|precios?\b|planes?\b|plans?\b|suscrip|subscri|membres")


def valor(s):
    s = s.strip()
    if "." in s and "," in s:
        dec = "." if s.rfind(".") > s.rfind(",") else ","
        mil = "," if dec == "." else "."
        s = s.replace(mil, "").replace(dec, ".")
    elif "," in s or "." in s:
        sep = "," if "," in s else "."
        partes = s.split(sep)
        s = "".join(partes) if (len(partes) > 2 or len(partes[-1]) == 3) else ".".join(partes)
    return round(float(s), 2)


def precios(texto, solo_con_clave=False):
    """{valor: texto del precio}."""
    sal = {}
    ms = list(PRECIO.finditer(texto))
    for i, m in enumerate(ms):
        v = valor(m.group(1) or m.group(2))
        if solo_con_clave:
            ini = max(ms[i - 1].end() if i else 0, m.start() - 30)
            fin = min(ms[i + 1].start() if i + 1 < len(ms) else len(texto), m.end() + 30)
            if not (ANTES.search(texto[ini:m.start()]) or DESPUES.search(texto[m.end():fin])):
                continue
        sal.setdefault(v, m.group(0).strip())
    return sal


def analizar(n, html):
    base = webs.portada(n)
    p = webs.Pagina(html)
    en_portada = precios(p.texto_visible(con_pie=True), solo_con_clave=True)
    if not en_portada:
        return {}
    destinos = []
    for href, txt, _ in webs2.enlaces(html):
        u = webs2.absoluta(base, href)
        if not u or not webs2.del_sitio(u, n["dominio"]) or u.rstrip("/") == base.rstrip("/"):
            continue
        ruta = u.split(n["dominio"], 1)[-1]
        if (ENLACE.search(ruta) or ENLACE.search(txt)) and u not in destinos:
            destinos.append(u)
    en_precios = {}
    for u in destinos[:2]:
        r = webs.fetch(u)
        if webs.cargada(r):
            en_precios.update(precios(webs.Pagina(r["texto"]).texto_visible(con_pie=True)))
    if not en_precios:
        return {}
    prob = {}
    for v, txt in sorted(en_portada.items()):
        if v == 0:  # «$0» / «0 €» es el plan gratis: no es un precio que comparar
            continue
        if v not in en_precios and len(prob) < 3:
            prob[f"precio_{int(round(v * 100))}"] = (f"La portada muestra {txt} junto a un plan o suscripción y esa cantidad "
                                                     f"no aparece en su página de precios ({destinos[0].split(n['dominio'], 1)[-1] or '/'}). Solo informo, no toco precios.")
    return prob


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
