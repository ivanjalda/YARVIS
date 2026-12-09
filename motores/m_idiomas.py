"""Revisa el idioma declarado y la versión en el otro idioma."""
import re

from motores import webs, webs2

NOMBRE = "idiomas"
FUNCION = "Comprueba <html lang>, que el texto coincide con el idioma declarado y que existe la versión en el otro idioma"
METRICA = "webs sin las dos versiones (inglés y español)"
CADA_HORAS = 24

ES = {"el", "la", "los", "las", "de", "que", "y", "en", "para", "con", "una", "por", "del", "tu", "es"}
EN = {"the", "and", "of", "to", "in", "for", "with", "is", "your", "you", "our", "are", "on"}
NOMBRES = {"en": {"en", "english", "inglés", "ingles"}, "es": {"es", "español", "espanol", "spanish", "castellano"}}
PALABRA = {"en": "inglés", "es": "español"}


def idioma_declarado(html):
    m = re.search(r"(?is)<html\b([^>]*)>", html or "")
    return (webs2.atributos(m.group(1)).get("lang", "").strip().lower() if m else "")


def cuenta_palabras(texto):
    pal = re.findall(r"[a-záéíóúñü]+", (texto or "").lower())
    return sum(1 for w in pal if w in ES), sum(1 for w in pal if w in EN)


def idioma_real(texto):
    es, en = cuenta_palabras(texto)
    if es >= 15 and es > 3 * en:
        return "es"
    if en >= 15 and en > 3 * es:
        return "en"
    return ""


def versiones_otro(html, base, otro):
    """Direcciones candidatas de la versión en el otro idioma (hreflang primero, luego selector)."""
    sal = []
    propia = base.rstrip("/")
    for l in webs2.etiquetas(html, "link"):
        if "alternate" in (l.get("rel") or "").lower() and (l.get("hreflang") or "").lower().startswith(otro):
            u = webs2.absoluta(base, l.get("href", ""))
            if u and u.rstrip("/") != propia:
                sal.append(u)
    patron = re.compile(r"(?i)(^|/)" + otro + r"(/|$|\.html|\?|-)|[?&]lang=" + otro)
    for href, texto, a in webs2.enlaces(html):
        u = webs2.absoluta(base, href)
        if not u or u.rstrip("/") == propia:
            continue
        if (a.get("hreflang") or "").lower().startswith(otro) or texto.strip().lower() in NOMBRES[otro] or patron.search(href):
            if u not in sal:
                sal.append(u)
    return sal


def revisar(n):
    base = webs.portada(n)
    r = webs.fetch(base)
    if not webs.cargada(r):
        return {"cargo": False}
    html = r["texto"]
    p = {}
    lang = idioma_declarado(html)[:2]
    pag = webs.Pagina(html)
    real = idioma_real(pag.texto_visible(True))
    if not lang:
        p["lang"] = "Falta el idioma en la etiqueta html (lang)."
    elif lang not in ("es", "en"):
        p["lang"] = f"El idioma declarado ({lang}) no es español ni inglés."
    elif real and real != lang:
        p["lang_texto"] = f"La web dice estar en {PALABRA[lang]} pero el texto está en {PALABRA[real]}."
    base_idioma = lang if lang in ("es", "en") else (real or "es")
    otro = "en" if base_idioma == "es" else "es"
    cand = versiones_otro(html, base, otro)
    cuenta = 0
    if not cand:
        p["version"] = f"No encuentro la versión en {PALABRA[otro]} (ni hreflang ni selector de idioma con dirección propia)."
        cuenta = 1
    else:
        ult = 0
        for u in cand[:3]:
            ult = webs2.codigo_de(u, "GET")
            if ult == 200:
                break
        if ult != 200 and ult != 0:
            p["version"] = f"La versión en {PALABRA[otro]} ({cand[0]}) no responde (error {ult})."
            cuenta = 1
    return {"cargo": True, "problemas": p, "cuenta": cuenta}


def run(ctx):
    return webs2.correr(NOMBRE, revisar, ctx, contar=lambda c: c == "version", suma=True)
