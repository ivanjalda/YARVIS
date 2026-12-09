"""Ayudas de la segunda tanda de motores de calidad de webs (solo librería estándar).

No es un motor (no empieza por m_). Lo usan m_robots_txt, m_paginas_legales, m_idiomas, m_imagenes_rotas,
m_compartir, m_favicon_manifest, m_www_redireccion, m_http_a_https, m_analitica_estado y m_formularios.
Las peticiones normales pasan por comun.http_json (las pruebas las simulan). Las redirecciones se miran con
paso(), que no las sigue; las pruebas también lo sustituyen.
"""
import re
import urllib.error
import urllib.parse
import urllib.request

from motores import comun, webs

REDIRECCIONES = (301, 302, 303, 307, 308)
_ATTR = re.compile(r'([\w:.-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'>]+))')


def atributos(texto):
    """Atributos de una etiqueta (en minúsculas) como dict."""
    d = {}
    for m in _ATTR.finditer(texto or ""):
        d.setdefault(m.group(1).lower(), m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4)))
    return d


def quitar_etiquetas(html):
    t = re.sub(r"(?is)<(script|style|noscript|template)\b.*?</\1>", " ", html or "")
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return " ".join(t.split())


def enlaces(html):
    """[(href, texto, atributos)] de todos los <a href>."""
    sal = []
    for m in re.finditer(r"(?is)<a\b([^>]*)>(.*?)</a>", html or ""):
        a = atributos(m.group(1))
        if a.get("href"):
            sal.append((a["href"].strip(), quitar_etiquetas(m.group(2)), a))
    return sal


def etiquetas(html, tag):
    """Lista de dicts de atributos de cada <tag ...>."""
    return [atributos(m.group(1)) for m in re.finditer(r"(?is)<" + tag + r"\b([^>]*)>", html or "")]


def scripts(html):
    """([src de scripts], [texto de scripts en línea])."""
    src, linea = [], []
    for m in re.finditer(r"(?is)<script\b([^>]*)>(.*?)</script>", html or ""):
        a = atributos(m.group(1))
        if a.get("src"):
            src.append(a["src"].strip())
        elif m.group(2).strip():
            linea.append(m.group(2))
    return src, linea


PLANTILLA = re.compile(r"\$\{|\{\{|<%|['\"]\s*\+|\+\s*['\"]")


def absoluta(base, href):
    """URL completa http(s) sin fragmento, o None si no sirve (mailto, javascript, data, #...)."""
    h = (href or "").strip()
    if not h or h.startswith("#") or re.match(r"(?i)^(mailto|tel|javascript|data|sms|blob):", h):
        return None
    if PLANTILLA.search(h):  # trozo de código sin rellenar (${x}, {{x}}, ' + x + '): no es una dirección real
        return None
    try:
        u = urllib.parse.urljoin(base, h)
    except Exception:  # noqa: BLE001
        return None
    u, _ = urllib.parse.urldefrag(u)
    return u if u.lower().startswith(("http://", "https://")) else None


def host(url):
    return (urllib.parse.urlsplit(url).hostname or "").lower()


def del_sitio(url, dominio):
    return webs.mismo_sitio(host(url), dominio)


def codigo_de(url, metodo="HEAD", espera=15):
    """Código HTTP final de una dirección (0 = sin red). Si HEAD no vale, prueba con GET."""
    c, _ = comun.http_json(url, {"User-Agent": webs.UA}, metodo=metodo, espera=espera)
    if metodo == "HEAD" and c in (400, 403, 405, 501):
        c, _ = comun.http_json(url, {"User-Agent": webs.UA}, metodo="GET", espera=espera)
    return c


class _NoSeguir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def paso(url, espera=20):
    """Pide una dirección SIN seguir redirecciones. Devuelve (codigo, location, error)."""
    req = urllib.request.Request(url, headers={"User-Agent": webs.UA}, method="GET")
    try:
        with urllib.request.build_opener(_NoSeguir).open(req, timeout=espera) as r:
            return r.status, r.headers.get("Location", "") or "", ""
    except urllib.error.HTTPError as e:
        loc = e.headers.get("Location", "") if e.headers else ""
        e.close()
        return e.code, loc or "", ""
    except Exception as e:  # noqa: BLE001  certificado, DNS, tiempo…
        return 0, "", str(e)


def seguir(url, maximo=5):
    """Sigue las redirecciones a mano. {'codigo','url','error','saltos'}; codigo 0 = fallo."""
    for i in range(maximo + 1):
        c, loc, err = paso(url)
        if c in REDIRECCIONES and loc:
            nueva = absoluta(url, loc)
            if not nueva:
                return {"codigo": c, "url": url, "error": "redirección rara", "saltos": i}
            url = nueva
            continue
        return {"codigo": c, "url": url, "error": err, "saltos": i}
    return {"codigo": 310, "url": url, "error": "demasiadas redirecciones", "saltos": maximo}


def explicar_error(err):
    e = (err or "").lower()
    if "certificate" in e or "ssl" in e or "tls" in e:
        return "error de certificado"
    if "name or service" in e or "getaddrinfo" in e or "nodename" in e or "no address" in e or "name resolution" in e:
        return "no existe (sin registro DNS)"
    if "timed out" in e or "timeout" in e:
        return "tarda demasiado en responder"
    return "no responde"


def correr(nombre, comprobar, ctx, contar=None, suma=False):
    """Pasada común: comprobar(negocio) -> {'cargo': bool, 'problemas': {codigo: texto}, 'cuenta': n opcional}.
    Avisa solo de lo nuevo y de lo arreglado; si ninguna web cargó, ok False sin tocar la memoria."""
    seco = ctx.get("seco", False)
    negocios = webs.negocios()
    nombres = {n["dominio"]: n["nombre"] for n in negocios}
    res = webs.paralelo(comprobar, negocios)
    no_cargadas, problemas, con, cuenta = [], {}, set(), 0
    for n, r in zip(negocios, res):
        if not r or "_error" in r or not r.get("cargo"):
            no_cargadas.append(n["dominio"])
            continue
        for cod, txt in (r.get("problemas") or {}).items():
            problemas[f"{n['dominio']}|{cod}"] = txt
            if contar is None or contar(cod):
                con.add(n["dominio"])
        cuenta += r.get("cuenta", 0)
    revisadas = len(negocios) - len(no_cargadas)
    metrica = cuenta if suma else len(con)
    if not negocios or revisadas == 0:
        return {"ok": False, "metrica": 0, "detalle": "No pude cargar ninguna web desde aquí (sin conexión); no cambio nada", "avisos": []}
    mem = webs.memoria(nombre)
    previos = set(mem.get("activos", []))
    textos_prev = mem.get("textos", {}) or {}
    ausentes = set(no_cargadas)
    conservar = {k for k in previos if k.split("|")[0] in ausentes}
    nuevas = sorted(set(problemas) - previos)
    arregladas = sorted(k for k in previos - set(problemas) - conservar if k.split("|")[0] in nombres)
    textos = {k: problemas[k] for k in problemas}
    textos.update({k: textos_prev.get(k, "") for k in conservar})
    mem["activos"] = sorted(set(problemas) | conservar)
    mem["textos"] = textos
    webs.guardar(nombre, mem, seco)
    avisos = webs.avisos_por_web(nuevas, problemas, nombres)
    por_web = {}
    for k in arregladas:
        por_web.setdefault(k.split("|")[0], []).append(textos_prev.get(k) or k.split("|", 1)[-1])
    lineas = [f"Arreglado en {nombres.get(d, d)} ({d}), antes: " + " ".join(t) for d, t in sorted(por_web.items())]
    if len(lineas) > 4:
        lineas = lineas[:4] + [f"Y {len(por_web) - 4} webs más arregladas."]
    avisos += lineas
    detalle = f"{revisadas} webs revisadas, {metrica} " + ("fallos" if suma else "con fallos")
    if no_cargadas:
        detalle += f"; sin cargar: {len(no_cargadas)}"
    detalle += resumen_problemas(problemas)
    return {"ok": True, "metrica": metrica, "detalle": detalle, "avisos": avisos}


def resumen_problemas(problemas, maximo=380):
    """' · dominio: codigo, codigo; dominio: codigo' para que el estado diga qué web falla y en qué."""
    if not problemas:
        return ""
    por = {}
    for k in sorted(problemas):
        d, cod = k.split("|", 1)
        por.setdefault(d, []).append(cod)
    txt = "; ".join(f"{d}: {', '.join(c)}" for d, c in por.items())
    if len(txt) > maximo:
        txt = txt[:maximo - 1] + "…"
    return " · " + txt
