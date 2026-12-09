"""Revisa que cada portada enlace el aviso legal y la privacidad."""
import re

from motores import webs, webs2

NOMBRE = "paginas_legales"
FUNCION = "Comprueba que la portada enlaza aviso legal y privacidad, que responden y que mencionan Community16 LLC"
METRICA = "webs con problemas en sus páginas legales"
CADA_HORAS = 24

FUERTE = re.compile(r"(?i)aviso[\s_-]*legal|legal[\s_-]*(notice|disclaimer)|\bterms\b|terminos|términos|condiciones")
CLAVES = {
    "legal": re.compile(r"(?i)aviso[\s_-]*legal|legal[\s_-]*(notice|disclaimer)|\bterms\b|terminos|términos|condiciones|\blegal\b"),
    "privacidad": re.compile(r"(?i)privacidad|privacy"),
}
EN_SCRIPT = re.compile(r"""["']([\w./-]*(?:aviso-legal|legal|privacidad|privacy|terms|terminos)[\w./-]*)["']""", re.I)
ETIQ = {"legal": "aviso legal", "privacidad": "privacidad"}
# Rutas habituales: muchas webs abren lo legal con un botón o con #, sin enlace normal en la portada.
RUTAS = {
    "legal": ("aviso-legal.html", "legal.html", "terminos.html", "terms.html", "en/legal.html", "en/terms.html"),
    "privacidad": ("privacidad.html", "privacy.html", "politica-privacidad.html", "en/privacy.html", "en/privacidad.html"),
}
EN_PORTADA = {
    "legal": re.compile(r"(?i)aviso[\s_-]*legal|legal[\s_-]*notice|t[eé]rminos|terms of (?:use|service)|condiciones de uso"),
    "privacidad": re.compile(r"(?i)pol[ií]tica de privacidad|privacy policy|privacidad"),
}


def abre_con_boton(html, tipo):
    """Enlace o botón con el nombre de la página legal que la abre con JavaScript (onclick), sin dirección propia."""
    for href, texto, attrs in webs2.enlaces(html):
        if EN_PORTADA[tipo].search(texto) and attrs.get("onclick") and (href.startswith("#") or href.lower().startswith("javascript")):
            return True
    for m in re.finditer(r"(?is)<button\b([^>]*)>(.*?)</button>", html or ""):
        if EN_PORTADA[tipo].search(webs2.quitar_etiquetas(m.group(2))) and "onclick" in m.group(1).lower():
            return True
    return False


def en_la_propia_portada(html, tipo):
    """Lo legal está dentro de la portada (ventana que abre un botón): el texto existe y nombra a Community16."""
    t = webs2.quitar_etiquetas(html)
    # El texto puede estar en el JavaScript que abre la ventana: basta con que la página lo traiga.
    return bool(EN_PORTADA[tipo].search(t)) and "community16" in (html or "").lower()


def candidatos(html, base, tipo):
    """Direcciones de la portada que parecen la página legal o de privacidad.
    Las rutas con # (webs de una sola página) se dan por buenas: devuelven la propia portada."""
    vistos, sal = set(), []
    for href, texto, _ in webs2.enlaces(html):
        junto = href + " " + texto
        if not CLAVES[tipo].search(junto):
            continue
        if tipo == "legal" and not FUERTE.search(junto) and CLAVES["privacidad"].search(junto):
            continue
        u = webs2.absoluta(base, href) or (base if href.startswith(("#/", "#!")) else None)
        if u and u.split("?")[0] not in vistos:
            vistos.add(u.split("?")[0])
            sal.append(u)
    return sal


def candidatos_de_scripts(html, base, dominio, tipo):
    """Webs que pintan el pie con JavaScript: busca las rutas en sus scripts propios."""
    src, linea = webs2.scripts(html)
    textos = list(linea)
    for s in src[:8]:
        u = webs2.absoluta(base, s)
        if u and webs2.del_sitio(u, dominio):
            t = webs.fetch(u)
            if webs.cargada(t):
                textos.append(t["texto"])
    vistos, sal = set(), []
    for t in textos:
        for m in EN_SCRIPT.finditer(t):
            ruta = m.group(1)
            if not ruta.endswith((".html", ".htm", "/")) or not CLAVES[tipo].search(ruta):
                continue
            if tipo == "legal" and not FUERTE.search(ruta) and CLAVES["privacidad"].search(ruta):
                continue
            u = webs2.absoluta(base, ruta)
            if u and u not in vistos and u != base:
                vistos.add(u)
                sal.append(u)
    return sal


def revisar(n):
    base = webs.portada(n)
    r = webs.fetch(base)
    if not webs.cargada(r):
        return {"cargo": False}
    p = {}
    for tipo in ("legal", "privacidad"):
        cand = candidatos(r["texto"], base, tipo) or candidatos_de_scripts(r["texto"], base, n["dominio"], tipo)
        if not cand and (en_la_propia_portada(r["texto"], tipo) or abre_con_boton(r["texto"], tipo)):
            continue
        if not cand:
            for ruta in RUTAS[tipo]:
                u = base.rstrip("/") + "/" + ruta
                if webs.cargada(webs.fetch(u)):
                    cand = [u]
                    break
        if not cand:
            p[tipo + "_enlace"] = f"La portada no enlaza la página de {ETIQ[tipo]}."
            continue
        responde, nombra, ultimo = False, False, 0
        for u in cand[:3]:
            pg = webs.fetch(u)
            ultimo = pg["codigo"]
            if webs.cargada(pg):
                responde = True
                # se mira la página entera: muchas webs pintan el texto legal con JavaScript
                if u.rstrip("/") == base.rstrip("/") or "community16" in (pg["texto"] or "").lower():
                    nombra = True
                    break
        if not responde:
            p[tipo + "_pagina"] = f"La página de {ETIQ[tipo]} no responde (error {ultimo})."
        elif not nombra:
            p[tipo + "_nombre"] = f"La página de {ETIQ[tipo]} no menciona a Community16 LLC."
    return {"cargo": True, "problemas": p}


def run(ctx):
    return webs2.correr(NOMBRE, revisar, ctx)
