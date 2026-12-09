"""Motor: busca en las portadas años o fechas que ya pasaron y se muestran como si fueran de hoy."""
import datetime as _dt
import re

from motores import comun, util_t3, webs

NOMBRE = "fechas_caducadas"
FUNCION = "Busca en cada portada años o fechas pasadas (© 2025, «hasta el 31/12/2025», «temporada 2025») y avisa"
METRICA = "webs con fechas o años caducados en la portada"
CADA_HORAS = 24

MESES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
         "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
         "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7, "august": 8,
         "september": 9, "october": 10, "november": 11, "december": 12,
         "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "sept": 9,
         "oct": 10, "nov": 11, "dec": 12}
RELLENO = {"de", "del", "el", "la", "las", "of", "the", "en", "in", "on", "a", "to", "al", "hasta", "until", "y"}
ANIO = r"((?:19|20)\d{2})"
COPY = re.compile(r"(?i)(?:©|\(c\)|copyright)\s*" + ANIO + r"(?:\s*[-–]\s*" + ANIO + r")?")
CLAVE_ANIO = re.compile(r"(?i)\b(?:este año|this year|año actual|current year|temporada|season|edición|edition|actualizad[oa]|updated|última actualización|last updated)\b")
CLAVE_FIN = re.compile(r"(?i)\b(?:hasta el|hasta|until|through|v[áa]lid[oa] hasta|valid until|expires?|expira|vence|termina(?: el)?|ends?(?: on)?|antes del|before)\b")
TITULO = re.compile(r"(?i)\b(?:of|de|in|en|para|for|season|temporada|edition|edición)\s+" + ANIO + r"\b")
MES = "|".join(sorted(MESES, key=len, reverse=True))
FECHA_NUM = re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-]((?:19|20)\d{2})\b")
FECHA_ISO = re.compile(r"\b((?:19|20)\d{2})-(\d{2})-(\d{2})\b")
FECHA_DMA = re.compile(r"(?i)\b(\d{1,2})(?:st|nd|rd|th)?\s*(?:de\s+)?(" + MES + r")\.?\s*(?:de\s+|,\s*)?((?:19|20)\d{2})\b")
FECHA_MDA = re.compile(r"(?i)\b(" + MES + r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s*((?:19|20)\d{2})\b")


def _solo_relleno(prefijo):
    """True si lo que hay entre la palabra clave y la fecha es solo meses, números y palabras de relleno."""
    for t in re.findall(r"[A-Za-záéíóúñÁÉÍÓÚÑ]+", prefijo):
        if t.lower() not in MESES and t.lower() not in RELLENO:
            return False
    return True


def _fecha(d, m, a):
    try:
        return _dt.date(int(a), int(m), int(d))
    except ValueError:
        return None


def fecha_en(ventana):
    """Primera fecha completa de la ventana (la más tardía si es ambigua) y el texto, o (None, '')."""
    for rx, orden in ((FECHA_ISO, "ymd"), (FECHA_DMA, "dma"), (FECHA_MDA, "mda"), (FECHA_NUM, "num")):
        m = rx.search(ventana)
        if not m or not _solo_relleno(ventana[:m.start()]):
            continue
        g = m.groups()
        if orden == "ymd":
            f = _fecha(g[2], g[1], g[0])
        elif orden == "dma":
            f = _fecha(g[0], MESES[g[1].lower()], g[2])
        elif orden == "mda":
            f = _fecha(g[1], MESES[g[0].lower()], g[2])
        else:
            cand = [x for x in (_fecha(g[0], g[1], g[2]), _fecha(g[1], g[0], g[2])) if x]
            f = max(cand) if cand else None
        if f:
            return f, m.group(0)
    return None, ""


def anio_fin(ventana):
    """Año (o año final de 2025-26) que sigue a una palabra clave, o None."""
    m = re.search(ANIO + r"(?:\s*[-–/]\s*((?:19|20)?\d{2,4}))?", ventana)
    if not m or not _solo_relleno(ventana[:m.start()]):
        return None, ""
    y = int(m.group(1))
    if m.group(2):
        e = int(m.group(2))
        e = e if e > 99 else (y // 100) * 100 + e
        if e >= y:
            y = e
    return y, m.group(0)


def analizar(n, html):
    p = webs.Pagina(html)
    texto = p.texto_visible(con_pie=True)
    hoy = comun.ahora().date()
    ano = hoy.year
    prob = {}
    for m in COPY.finditer(texto):
        y = int(m.group(2) or m.group(1))
        if y < ano:
            prob["copyright"] = f"El pie de página dice «© {y}» y ya estamos en {ano}."
            break
    for m in CLAVE_ANIO.finditer(texto):
        y, frag = anio_fin(texto[m.end():m.end() + 30])
        if y is not None and y < ano:
            prob["anio"] = f"La portada dice «{m.group(0)} {frag}» y ya estamos en {ano}."
            break
    for m in CLAVE_FIN.finditer(texto):
        f, frag = fecha_en(texto[m.end():m.end() + 40])
        if f and f < hoy:
            prob["fecha_" + f.isoformat()] = f"Aparece «{m.group(0)} {frag}» y esa fecha ya pasó."
            if len(prob) >= 4:
                break
    mt = TITULO.search(" ".join(p.title.split()))
    if mt and ano - 3 <= int(mt.group(1)) < ano:
        prob["titulo"] = f"El título de la portada habla de {mt.group(1)} y ya estamos en {ano}."
    return prob


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
