"""Vigila la regla del dueño: cada negocio vive aislado; sus páginas no nombran a otros negocios.

Qué se mira: texto visible fuera del pie de página, título y descripción de la portada y de las
primeras 30 páginas del sitemap de cada web.

Excepciones (para no dar falsos avisos):
  1. «Community16» / «Community16 LLC» es la marca común y está permitida en todas las webs.
  2. El pie de página (<footer>) se ignora: ahí va el aviso legal de la empresa.
  3. Nombres de la misma web no cuentan (p. ej. «DAZ Premium Fit» dentro de dazpremiumfit.com).
  4. PARES_PERMITIDOS: pares de webs a las que el dueño permita nombrarse (vacío por defecto).
  5. Frases de titularidad: «X, Y y Z pertenecen a Community16 LLC» (o «owned/operated by Community16»)
     son un aviso legal, no una mezcla; se quitan antes de buscar.
  6. Las direcciones (enlaces) no se miran, solo el texto que lee el cliente.
"""
import html
import re

from motores import webs

NOMBRE = "aislamiento_marcas"
FUNCION = "Detecta nombres de otros negocios en las páginas de cada web (regla de no mezclar marcas)"
METRICA = "páginas con mezcla de marcas"
CADA_HORAS = 24
MAX_URLS = 30

# dominio de la web -> dominios cuyos nombres sí puede mencionar (decisión expresa del dueño)
PARES_PERMITIDOS = {}
# Texto que nunca cuenta como otro negocio
MARCA_COMUN = re.compile(r"community\s*16(?:\s+llc)?", re.I)
TITULARIDAD = re.compile(
    r".{0,160}?\b(?:pertenec\w*(?:\s+a)?|es propiedad de|son propiedad de|operad[ao]s? por|belongs? to|"
    r"(?:is|are) (?:owned|operated|run) by)\s+community\s*16(?:\s+llc)?[^.!?]*[.!?]?", re.I)

ALIAS = {
    "dazmond.com": [r"dazmond"],
    "dazpremiumfit.com": [r"daz\s+premium\s+fit", r"dazpremiumfit"],
    "dazperformance.com": [r"daz\s+performance", r"dazperformance"],
    "valmontco.com": [r"valmont"],
    "nexusterminalalerts.com": [r"nexus\s+terminal", r"nexusterminal"],
    "equityintrinsic.com": [r"equity\s+intrinsic", r"equityintrinsic"],
    "realtribu.com": [r"real\s?tribu"],
    "sportevlab.com": [r"sport\s?ev\s?lab"],
    "singvoz.com": [r"sing\s?voz"],
    "studyanalytic.com": [r"study\s+analytic"],
    "promozia.com": [r"promozia"],
    "nichopro.com": [r"nicho\s?pro"],
    "linguaturbo.com": [r"lingua\s?turbo"],
    "visaglobo.com": [r"visa\s?globo"],
    "lotopulse.com": [r"loto\s?pulse"],
    "auroraalma.com": [r"aurora\s+alma"],
}


def patrones(negocios):
    """dominio -> regex compilada con todos los nombres de ese negocio."""
    res = {}
    for n in negocios:
        dom = n["dominio"]
        pats = list(ALIAS.get(dom, []))
        if not pats:
            pats = [re.escape(n["nombre"].lower()).replace(r"\ ", r"\s+")]
            pats.append(re.escape(dom.split(".")[0]))
        res[dom] = re.compile(r"(?<![a-z0-9])(?:" + "|".join(pats) + r")(?![a-z0-9])", re.I)
    return res


def marcas_ajenas(html_texto, dominio, pats, nombres):
    """Nombres de OTROS negocios que aparecen en el texto que ve el cliente."""
    p = webs.Pagina(html_texto)
    texto = " ".join([p.title, p.metas.get("description", ""), p.texto_visible(con_pie=False)])
    texto = MARCA_COMUN.sub(" ", TITULARIDAD.sub(" ", html.unescape(texto)))
    permitidos = set(PARES_PERMITIDOS.get(dominio, ()))
    return sorted(nombres[d] for d, rx in pats.items()
                  if d != dominio and d not in permitidos and rx.search(texto))


def urls_sitemap(dominio):
    base = f"https://{dominio}"
    r = webs.fetch(base + "/sitemap.xml")
    if not webs.cargada(r):
        return []
    xml = r["texto"]
    if "<sitemapindex" in xml:  # índice: nos quedamos con el primer sitemap hijo
        hijos = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml)
        if not hijos:
            return []
        r = webs.fetch(html.unescape(hijos[0]))
        if not webs.cargada(r):
            return []
        xml = r["texto"]
    urls = []
    for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml):
        u = html.unescape(u)
        host = re.sub(r"^https?://", "", u).split("/")[0]
        if webs.mismo_sitio(host, dominio) and u not in urls:
            urls.append(u)
    return urls[:MAX_URLS]


def _web(n_y_pats):
    n, pats, nombres = n_y_pats
    dom = n["dominio"]
    inicio = webs.portada(n)
    r = webs.fetch(inicio)
    if not webs.cargada(r):
        return {"dom": dom, "cargada": False, "paginas": 0, "mezclas": {}}
    mezclas = {}
    m = marcas_ajenas(r["texto"], dom, pats, nombres)
    if m:
        mezclas[inicio] = m
    urls = [u for u in urls_sitemap(dom) if u.rstrip("/") != inicio.rstrip("/")]
    for u in urls[:MAX_URLS]:
        rr = webs.fetch(u)
        if not webs.cargada(rr):
            continue
        m = marcas_ajenas(rr["texto"], dom, pats, nombres)
        if m:
            mezclas[u] = m
    return {"dom": dom, "cargada": True, "paginas": 1 + len(urls[:MAX_URLS]), "mezclas": mezclas}


def run(ctx):
    negocios = webs.negocios()
    nombres = {n["dominio"]: n["nombre"] for n in negocios}
    pats = patrones(negocios)
    res = webs.paralelo(_web, [(n, pats, nombres) for n in negocios], hilos=4)
    no_cargadas, problemas, paginas = [], {}, 0
    for n, r in zip(negocios, res):
        if "_error" in r or not r.get("cargada"):
            no_cargadas.append(n["dominio"])
            continue
        paginas += r["paginas"]
        for url, marcas in r["mezclas"].items():
            clave = f"{n['dominio']}|{url}|{','.join(marcas)}"
            problemas[clave] = f"En {url} aparece el nombre de otro negocio: {', '.join(marcas)}."
    nuevas = webs.nuevos(NOMBRE, problemas, no_cargadas, ctx.get("seco", False))
    detalle = f"{paginas} páginas revisadas, {len(problemas)} con mezcla de marcas"
    if no_cargadas:
        detalle += f"; portada sin cargar: {len(no_cargadas)}"
    if problemas:
        lista = []
        for k in sorted(problemas):
            dom, url, marcas = k.split("|", 2)
            ruta = url.split(dom, 1)[-1] or "/"
            lista.append(f"{dom}{ruta} ({marcas})")
        txt = "; ".join(lista)
        detalle += " · " + (txt if len(txt) <= 380 else txt[:379] + "…")
    return {"ok": len(no_cargadas) < len(negocios), "metrica": len(problemas), "detalle": detalle,
            "avisos": webs.avisos_por_web(nuevas, problemas, nombres)}
