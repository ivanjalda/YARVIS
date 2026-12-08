"""Motor: comprueba que cada negocio tiene una línea reciente en el registro de la noche."""
import hashlib
import os
import re
import datetime as dt

from motores import comun

NOMBRE = "registro_al_dia"
FUNCION = "Mira el registro de la noche y avisa si algún negocio lleva más de 24 h sin línea"
METRICA = "negocios sin línea en las últimas 24 h"
CADA_HORAS = 6

try:
    from motores.negocios import NEGOCIOS
except Exception:
    NEGOCIOS = [{"nombre": n, "repo": "ivanjalda/" + r, "dominio": ""} for n, r in [
        ("DAZMOND", "dazmond-store"), ("DAZ Premium Fit", "dazpremiumfit-store"),
        ("DAZ Performance", "DAZ-Premium-Fit-Performance"), ("Valmont", "Vamont-Academy"),
        ("Nexus Terminal", "nexus-market-scanner"), ("SportEVLab", "sports-edge"),
        ("LinguaTurbo", "Aprende-Idiomas"), ("LotoPulse", "LotoLab"), ("Promozia", "Rastreador-de-Precios"),
        ("VisaGlobo", "Visados"), ("Study Analytic", "EXAM-ANALITICS"), ("SingVoz", "Talento-Vocal"),
        ("RealTribu", "quedarpara"), ("Agente-Tiendas", "agente-tiendas")]]

LINEA = re.compile(r"^\s*[-*]\s*(?P<cab>[^·]*?)\s·\s(?P<neg>[^·]*?)\s·")


def _norm(t):
    t = re.sub(r"\(.*?\)", " ", t or "")
    t = re.sub(r"\s[—–-]\s.*$", "", t)
    return re.sub(r"[^a-z0-9áéíóúñ]+", " ", t.lower()).strip()


def _zona():
    try:
        import zoneinfo
        return zoneinfo.ZoneInfo("Europe/Madrid")
    except Exception:
        return dt.timezone(dt.timedelta(hours=1))


def _leer(ruta_rel, ctx):
    try:
        with open(os.path.join(comun.RAIZ, ruta_rel), encoding="utf-8") as f:
            return f.read()
    except Exception:
        pass
    try:
        return comun.raw(ctx.get("repo", "ivanjalda/YARVIS"), ruta_rel)
    except Exception:
        return None


def _seccion(texto, titulo):
    out, dentro = [], False
    for l in texto.splitlines():
        if l.startswith("## "):
            if dentro:
                break
            dentro = l.startswith("## " + titulo)
            continue
        if dentro:
            out.append(l)
    return out


def _sin_formato(neg_norm):
    """Empareja el nombre de la línea con el nombre de un negocio conocido."""
    for n in NEGOCIOS:
        nn = _norm(n["nombre"])
        if nn and (nn == neg_norm or nn in neg_norm or (neg_norm and neg_norm in nn)):
            return nn
    return neg_norm


def run(ctx):
    texto = _leer("noche/plan.md", ctx)
    if not texto:
        return {"ok": False, "metrica": None, "detalle": "no pude leer noche/plan.md", "avisos": []}
    lineas = _seccion(texto, "Registro de la noche")
    ruta = os.path.join(comun.ESTADO, NOMBRE + "_datos.json")
    mem = comun.leer_json(ruta, {}) or {}
    vistas = mem.get("vistas", {})
    ahora = comun.ahora()
    zona = _zona()
    ultima = {}
    for l in lineas:
        m = LINEA.match(l)
        if not m:
            continue
        cab = m.group("cab")
        h = re.search(r"(\d{1,2}):(\d{2})", cab)
        d = re.search(r"(\d{1,2})/(\d{1,2})", cab)
        clave = hashlib.sha1(l.strip().encode("utf-8")).hexdigest()[:16]
        ts = None
        if h and d:
            try:
                local = dt.datetime(ahora.year, int(d.group(2)), int(d.group(1)), int(h.group(1)), int(h.group(2)), tzinfo=zona)
                ts = local.astimezone(dt.timezone.utc)
                if ts - ahora > dt.timedelta(days=2):
                    ts = ts.replace(year=ts.year - 1)
            except Exception:
                ts = None
        if ts is None:
            if clave not in vistas:
                vistas[clave] = comun.iso(ahora)
            ts = comun.desde_iso(vistas[clave]) or ahora
        neg = _sin_formato(_norm(m.group("neg")))
        if neg and (neg not in ultima or ts > ultima[neg]):
            ultima[neg] = ts
    nombres = [(n["nombre"], _norm(n["nombre"])) for n in NEGOCIOS]
    sin = sorted(n for n, nn in nombres if not (nn in ultima and ahora - ultima[nn] <= dt.timedelta(hours=24)))
    previos = set(mem.get("sin_linea", []))
    nuevos = [n for n in sin if n not in previos]
    avisos = []
    if nuevos:
        avisos.append("Estos negocios llevan más de 24 horas sin apuntar nada en el registro de la noche: "
                      + ", ".join(nuevos[:8]) + ("…" if len(nuevos) > 8 else "") + ".")
    # guardar memoria (solo las líneas actuales para que no crezca sin fin)
    actuales = {hashlib.sha1(l.strip().encode("utf-8")).hexdigest()[:16] for l in lineas}
    mem["vistas"] = {k: v for k, v in vistas.items() if k in actuales}
    mem["sin_linea"] = sin
    comun.guardar_json(ruta, mem)
    return {"ok": True, "metrica": len(sin),
            "detalle": f"{len(sin)} de {len(nombres)} negocios sin línea en 24 h", "avisos": avisos}
