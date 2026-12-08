"""Ayudas comunes de los motores de calidad de webs (solo librería estándar).

No es un motor (no empieza por m_): lo usan m_enlaces_pago, m_seo_portada, m_enlaces_rotos,
m_velocidad, m_aislamiento_marcas y m_textos_internos_visibles.
Todas las peticiones pasan por comun.http_json (así las pruebas pueden simularlas).
"""
import json
import os
import re
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

from motores import comun

try:  # lista oficial de negocios (la crea otro ayudante)
    from motores.negocios import NEGOCIOS as _NEG
except Exception:  # noqa: BLE001
    _NEG = None

_MINIMA = [
    ("DAZMOND", "dazmond.com"), ("DAZ Premium Fit", "dazpremiumfit.com"),
    ("DAZ Performance", "dazperformance.com"), ("Valmont", "valmontco.com"),
    ("Nexus Terminal", "nexusterminalalerts.com"), ("Equity Intrinsic", "equityintrinsic.com"),
    ("RealTribu", "realtribu.com"), ("SportEVLab", "sportevlab.com"), ("SingVoz", "singvoz.com"),
    ("Study Analytic", "studyanalytic.com"), ("Promozia", "promozia.com"),
    ("NichoPro", "nichopro.com"), ("LinguaTurbo", "linguaturbo.com"),
    ("VisaGlobo", "visaglobo.com"), ("LotoPulse", "lotopulse.com"), ("Aurora Alma", "auroraalma.com"),
]
UA = "Mozilla/5.0 (compatible; yarvis-motores; calidad-web)"


def limpiar_dominio(d):
    d = (d or "").strip().lower()
    d = re.sub(r"^https?://", "", d)
    return d.split("/")[0]


def negocios():
    """Lista [{'nombre','repo','dominio'}] con dominio limpio; usa motores/negocios.py si existe."""
    lista = []
    for n in (_NEG if _NEG else []):
        dom = limpiar_dominio(n.get("dominio", ""))
        if dom:
            lista.append({"nombre": n.get("nombre") or dom, "repo": n.get("repo", ""), "dominio": dom})
    if not lista:
        lista = [{"nombre": a, "repo": "", "dominio": b} for a, b in _MINIMA]
    return lista


def portada(n):
    return "https://" + n["dominio"] + "/"


def fetch(url, espera=20):
    """GET sin pagar nada. Devuelve {'codigo','texto','seg','bytes'}; el código 0 es fallo de red."""
    t0 = time.perf_counter()
    try:
        c, d = comun.http_json(url, {"User-Agent": UA, "Accept": "text/html,application/xml;q=0.9,*/*;q=0.8"}, espera=espera)
    except Exception as e:  # noqa: BLE001
        c, d = 0, str(e)
    seg = time.perf_counter() - t0
    if not isinstance(d, str):
        try:
            d = json.dumps(d)
        except Exception:  # noqa: BLE001
            d = str(d)
    return {"codigo": c, "texto": d, "seg": seg, "bytes": len(d.encode("utf-8", "replace"))}


def cargada(r):
    return r["codigo"] == 200 and bool(r["texto"].strip())


def paralelo(fn, items, hilos=6):
    items = list(items)

    def seguro(x):
        try:
            return fn(x)
        except Exception as e:  # noqa: BLE001  un fallo suelto no rompe el motor
            return {"_error": str(e)}
    with ThreadPoolExecutor(max_workers=hilos) as ex:
        return list(ex.map(seguro, items))


class Pagina(HTMLParser):
    """Saca de un HTML lo que importa: title, metas, enlaces, datos estructurados, texto visible."""
    SALTAR = {"script", "style", "noscript", "template", "svg", "textarea", "code", "pre"}

    def __init__(self, html=""):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.metas = {}
        self.links = []          # dicts con los atributos de <link>
        self.anchors = []        # href de <a>
        self.ldjson = []         # textos de <script type="application/ld+json">
        self.texto = []          # texto visible fuera del pie de página
        self.texto_pie = []      # texto visible dentro de <footer>
        self._salto = 0
        self._pie = 0
        self._en_title = False
        self._ld = None
        try:
            self.feed(html or "")
            self.close()
        except Exception:  # noqa: BLE001  HTML roto: nos quedamos con lo leído
            pass

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "title":
            self._en_title = True
        elif tag == "meta":
            clave = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if clave:
                self.metas.setdefault(clave, a.get("content", ""))
        elif tag == "link":
            self.links.append({k.lower(): v for k, v in a.items()})
        elif tag == "a" and a.get("href"):
            self.anchors.append(a["href"])
        elif tag == "footer":
            self._pie += 1
        if tag == "script" and a.get("type", "").lower().strip() == "application/ld+json":
            self._ld = []
        if tag in self.SALTAR:
            self._salto += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._en_title = False
        elif tag == "footer" and self._pie:
            self._pie -= 1
        if tag == "script" and self._ld is not None:
            self.ldjson.append("".join(self._ld))
            self._ld = None
        if tag in self.SALTAR and self._salto:
            self._salto -= 1

    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
            return
        if self._en_title:
            self.title += data
            return
        if self._salto:
            return
        t = " ".join(data.split())
        if t:
            (self.texto_pie if self._pie else self.texto).append(t)

    def texto_visible(self, con_pie=False):
        partes = self.texto + (self.texto_pie if con_pie else [])
        return " ".join(partes)


# ---------- memoria propia para avisar solo de lo nuevo ----------
def _ruta(nombre):
    return os.path.join(comun.ESTADO, nombre + "_datos.json")


def memoria(nombre):
    return comun.leer_json(_ruta(nombre), {}) or {}


def guardar(nombre, datos, seco=False):
    if not seco:  # en modo seco no se apunta nada: así no se silencian avisos reales
        comun.guardar_json(_ruta(nombre), datos)


def nuevos(nombre, actuales, no_cargadas=(), seco=False):
    """actuales: dict clave->texto del problema. Las claves empiezan por 'dominio|'.
    Devuelve las claves que no estaban en la pasada anterior y apunta las activas.
    Si una web no cargó, sus problemas anteriores se conservan (no cuentan como arreglados)."""
    mem = memoria(nombre)
    previos = set(mem.get("activos", []))
    conservar = {k for k in previos if k.split("|")[0] in set(no_cargadas)}
    mem["activos"] = sorted(set(actuales) | conservar)
    guardar(nombre, mem, seco)
    return sorted(set(actuales) - previos)


def avisos_por_web(claves_nuevas, textos, nombres, maximo=8):
    """Un aviso por web con todo lo nuevo de esa web; si son muchas, un resumen final."""
    por_web = {}
    for k in claves_nuevas:
        por_web.setdefault(k.split("|")[0], []).append(textos[k])
    avisos = []
    for dom in sorted(por_web):
        avisos.append(f"{nombres.get(dom, dom)} ({dom}): " + " ".join(por_web[dom]))
    if len(avisos) > maximo:
        resto = len(avisos) - maximo
        avisos = avisos[:maximo] + [f"Y {resto} webs más con problemas nuevos; mira el resumen de YARVIS."]
    return avisos


def mismo_sitio(host, dominio):
    h = host.lower().split(":")[0]
    return h == dominio or h == "www." + dominio or ("www." + h) == dominio
