#!/usr/bin/env python3
"""Pruebas de los 10 motores de calidad de webs (segunda tanda), con red simulada (no sale a internet)."""
import importlib.util
import os
import shutil
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, webs, webs2  # noqa: E402


def cargar(nombre):
    ruta = os.path.join(RAIZ, "motores", nombre + ".py")
    spec = importlib.util.spec_from_file_location("t2_" + nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Red:
    def __init__(self, paginas):
        self.paginas = dict(paginas)
        self.llamadas = []
        self.defecto = (404, "no existe")

    def __call__(self, url, cabeceras=None, datos=None, metodo=None, espera=30):
        self.llamadas.append(url)
        v = self.paginas.get(url, self.defecto)
        if isinstance(v, Exception):
            raise v
        return v


class Entorno:
    def __init__(self, paginas, negocios, saltos=None):
        self.red = Red(paginas)
        self.negocios = negocios
        self.saltos = saltos if saltos is not None else {}  # url -> (codigo, location, error)

    def paso(self, url, espera=20):
        return self.saltos.get(url, (0, "", "Name or service not known"))

    def __enter__(self):
        self.tmp = tempfile.mkdtemp()
        self.ant = (comun.ESTADO, comun.http_json, webs._NEG, webs2.paso)
        comun.ESTADO = self.tmp
        comun.http_json = self.red
        webs._NEG = self.negocios
        webs2.paso = self.paso
        return self

    def __exit__(self, *a):
        comun.ESTADO, comun.http_json, webs._NEG, webs2.paso = self.ant
        shutil.rmtree(self.tmp)


NEG2 = [{"nombre": "DAZMOND", "repo": "", "dominio": "dazmond.com"},
        {"nombre": "DAZ Premium Fit", "repo": "", "dominio": "dazpremiumfit.com"}]
A, B = "https://dazmond.com/", "https://dazpremiumfit.com/"


def pagina(head="", cuerpo="Hola"):
    return f"<html lang=\"es\"><head><title>Web</title>{head}</head><body>{cuerpo}</body></html>"


def prueba_robots():
    m = cargar("m_robots_txt")
    bueno = "User-agent: *\nAllow: /\nSitemap: https://dazmond.com/sitemap.xml\n"
    malo = "User-agent: *\nDisallow: /\n"
    p = {A: (200, "x"), B: (200, "x"), A + "robots.txt": (200, bueno), A + "sitemap.xml": (200, "<urlset/>"),
         B + "robots.txt": (200, malo)}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["ok"] and r["metrica"] == 1, r
        assert len(r["avisos"]) == 1 and "bloquea toda la web" in r["avisos"][0] and "sitemap" in r["avisos"][0], r
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas[A + "sitemap.xml"] = (404, "x")
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 2 and len(r3["avisos"]) == 1 and "DAZMOND" in r3["avisos"][0] and "no responde" in r3["avisos"][0], r3
        e.red.paginas[B + "robots.txt"] = (200, bueno.replace("dazmond.com", "dazpremiumfit.com"))
        e.red.paginas[B + "sitemap.xml"] = (200, "<urlset/>")
        r4 = m.run({"seco": False})
        assert r4["metrica"] == 1 and any(a.startswith("Arreglado en DAZ Premium Fit") for a in r4["avisos"]), r4
        e.red.paginas[B + "robots.txt"] = (200, "<html><body>Página</body></html>")
        assert "devuelve una página" in m.run({"seco": False})["avisos"][0]
    assert m.analizar("User-agent: Googlebot\nDisallow: /\n\nUser-agent: *\nDisallow: /privado\n")[0] is False
    assert m.analizar("User-agent: *\nUser-agent: bing\nDisallow: /\n")[0] is True


def prueba_legales():
    m = cargar("m_paginas_legales")
    buena = pagina(cuerpo='<footer><a href="/aviso-legal.html">Aviso legal</a><a href="/privacidad.html">Privacidad</a></footer>')
    p = {A: (200, buena), A + "aviso-legal.html": (200, "<p>Aviso. Community16 LLC, Nuevo México.</p>"),
         A + "privacidad.html": (200, "<p>Privacidad de Community16 LLC</p>"),
         B: (200, pagina(cuerpo='<a href="/legal.html">Legal</a><a href="/privacy.html">Privacy</a>')),
         B + "legal.html": (200, "<p>Texto sin empresa</p>"), B + "privacy.html": (404, "x")}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["ok"] and r["metrica"] == 1 and len(r["avisos"]) == 1, r
        assert "no menciona a Community16 LLC" in r["avisos"][0] and "privacidad no responde" in r["avisos"][0], r
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas[A] = (200, pagina(cuerpo="Sin enlaces"))
        r_hab = m.run({"seco": False})  # sin enlace, pero las rutas habituales existen: no es fallo
        assert r_hab["metrica"] == 1 and "dazmond.com" not in r_hab["detalle"], r_hab
        e.red.paginas[A + "aviso-legal.html"] = (404, "x")
        e.red.paginas[A + "privacidad.html"] = (404, "x")
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 2 and "no enlaza la página de aviso legal" in r3["avisos"][0], r3
        assert "dazmond.com: legal_enlace" in r3["detalle"], r3
        e.red.paginas[B + "legal.html"] = (200, "Community16 LLC")
        assert any("Arreglado" in a for a in m.run({"seco": False})["avisos"])


def prueba_legales_en_portada():
    m = cargar("m_paginas_legales")
    modal = pagina(cuerpo='<button onclick="abrir()">Aviso legal</button><div hidden>Aviso legal y política de privacidad de Community16 LLC</div>')
    with Entorno({A: (200, modal), B: (200, modal)}, NEG2):
        r = m.run({"seco": False})
        assert r["ok"] and r["metrica"] == 0 and r["avisos"] == [], r

def prueba_legales_casos_reales():
    m = cargar("m_paginas_legales")
    # Valmont: un solo enlace sirve de aviso legal y privacidad
    html = '<a href="/legal/en/">Legal notice · Privacy · Terms</a>'
    assert m.candidatos(html, A, "legal") == [A + "legal/en/"] and m.candidatos(html, A, "privacidad") == [A + "legal/en/"]
    # DAZMOND: ruta con # (web de una sola página)
    assert m.candidatos('<a href="#/legal/aviso">Aviso legal</a>', A, "legal") == [A]
    # solo privacidad no cuenta como aviso legal
    assert m.candidatos('<a href="/privacidad.html">Política de privacidad</a>', A, "legal") == []
    # LinguaTurbo: el pie lo pinta un script
    b = pagina(cuerpo='<script src="/js/pie.js"></script>')
    p = {B: (200, b), B + "js/pie.js": (200, "pie.innerHTML = '<a href=\"privacidad.html\">Privacidad</a><a href=\"legal.html\">Legal</a>';"),
         B + "privacidad.html": (200, "Community16 LLC"), B + "legal.html": (200, "Community16 LLC")}
    with Entorno(p, NEG2[1:]) as e:
        r = m.run({"seco": False})
        assert r["metrica"] == 0 and r["avisos"] == [], r


def prueba_idiomas():
    m = cargar("m_idiomas")
    es = ("Este es el sitio de la tienda para que tu compres en la web con una oferta por el dia de los clientes y las ventas "
          "de todos los que quieren la ropa del mundo y que es para ti con el envio de las cosas y los pedidos en la casa")
    ok = ('<html lang="es"><head><title>x</title><link rel="alternate" hreflang="en" href="https://dazmond.com/en/">'
          f'</head><body><p>{es}</p></body></html>')
    # B: selector con direccion propia que no responde bien, y texto en ingles con lang es
    en = ("the shop for you and the best of our products with the offer on the web to the people in the world and your orders "
          "are on the way for the team and the clients with the best of it")
    mala = f'<html lang="es"><head><title>x</title></head><body><a href="#">EN</a><p>{en}</p></body></html>'
    p = {A: (200, ok), A + "en/": (200, "x"), B: (200, mala)}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["ok"] and r["metrica"] == 1, r  # metrica: webs sin las dos versiones
        assert len(r["avisos"]) == 1 and "versión en inglés" in r["avisos"][0] and "texto está en inglés" in r["avisos"][0], r
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas[B] = (200, mala.replace('<a href="#">EN</a>', '<a href="/en/">English</a>'))
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 1 and r3["avisos"] == [], r3  # sigue roto: no se repite aunque cambie el motivo
        assert "no responde (error 404)" in webs.memoria("idiomas")["textos"]["dazpremiumfit.com|version"]
        e.red.paginas[B + "en/"] = (200, "x")
        r4 = m.run({"seco": False})
        assert r4["metrica"] == 0 and any("Arreglado" in a for a in r4["avisos"]), r4
        e.red.paginas[A] = (200, ok.replace('lang="es"', ""))
        assert "Falta el idioma" in m.run({"seco": False})["avisos"][0]
    assert m.idioma_declarado('<html lang="EN-us">') == "en-us"


def prueba_imagenes():
    m = cargar("m_imagenes_rotas")
    a = pagina('<meta property="og:image" content="https://dazmond.com/og.png">',
               '<img src="/a.png"><img src="img/b.png"><img src="data:image/png;base64,AAA"><img src="https://cdn.otro.com/c.png">')
    p = {A: (200, a), A + "a.png": (200, "x"), A + "img/b.png": (404, "x"), A + "og.png": (500, "x"),
         "https://cdn.otro.com/c.png": (403, "x"), B: (200, pagina(cuerpo='<img src="/z.png">')), B + "z.png": (200, "x")}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["metrica"] == 2 and len(r["avisos"]) == 1 and "b.png" in r["avisos"][0] and "og.png" in r["avisos"][0], r
        assert "c.png" not in r["avisos"][0] and "AAA" not in " ".join(e.red.llamadas)
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas[A + "a.png"] = (404, "x")
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 3 and len(r3["avisos"]) == 1 and "a.png" in r3["avisos"][0] and "b.png" not in r3["avisos"][0], r3
        e.red.paginas[A + "img/b.png"] = (200, "x")
        assert any("Arreglado" in x and "b.png" in x for x in m.run({"seco": False})["avisos"])


def prueba_compartir():
    m = cargar("m_compartir")
    completa = ('<meta property="og:title" content="T"><meta property="og:description" content="D">'
                '<meta property="og:image" content="https://dazmond.com/i.png"><meta name="twitter:card" content="summary">')
    p = {A: (200, pagina(completa)), B: (200, pagina('<meta property="og:title" content="T"><meta property="og:image" content="/i.png">'))}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["metrica"] == 1 and len(r["avisos"]) == 1, r
        for t in ("og:description", "twitter:card", "dirección completa"):
            assert t in r["avisos"][0], (t, r)
        assert "og:title" not in r["avisos"][0]
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas[A] = (200, pagina(completa.replace("og:title", "og:x")))
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 2 and "og:title" in r3["avisos"][0], r3


def prueba_favicon():
    m = cargar("m_favicon_manifest")
    a = pagina('<link rel="icon" href="/f.png"><link rel="manifest" href="/m.json">')
    b = pagina('<script>navigator.serviceWorker.register("/sw.js")</script>')
    p = {A: (200, a), A + "f.png": (200, "x"), A + "m.json": (200, {"name": "DAZMOND"}), B: (200, b), B + "favicon.ico": (404, "x")}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["metrica"] == 1 and len(r["avisos"]) == 1 and "no tiene favicon" in r["avisos"][0] and "ningún manifest" in r["avisos"][0], r
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas[A + "m.json"] = (200, {"icons": []})
        r2 = m.run({"seco": False})
        assert r2["metrica"] == 2 and len(r2["avisos"]) == 1 and "no tiene nombre" in r2["avisos"][0], r2
        e.red.paginas[A + "m.json"] = (200, {"name": "DAZMOND"})
        e.red.paginas[B + "favicon.ico"] = (200, "x")
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 1 and sum("Arreglado" in x for x in r3["avisos"]) == 2, r3  # A (manifest) y B (favicon) arregladas; B sigue sin manifest
    # favicon en linea no necesita archivo
    with Entorno({A: (200, pagina('<link rel="icon" href="data:,">')), B: (200, pagina())}, NEG2) as e:
        r = m.run({"seco": True})
        assert r["metrica"] == 1, r  # solo B (sin favicon)


def prueba_www():
    m = cargar("m_www_redireccion")
    p = {A: (200, "x"), B: (200, "x")}
    saltos = {"https://www.dazmond.com/": (301, "https://dazmond.com/", ""), "https://dazmond.com/": (200, "", ""),
              "https://www.dazpremiumfit.com/": (0, "", "[SSL: CERTIFICATE_VERIFY_FAILED] hostname mismatch")}
    with Entorno(p, NEG2, saltos) as e:
        r = m.run({"seco": False})
        assert r["metrica"] == 1 and len(r["avisos"]) == 1 and "error de certificado" in r["avisos"][0], r
        assert m.run({"seco": False})["avisos"] == []
        e.saltos["https://www.dazpremiumfit.com/"] = (301, "https://otro.com/", "")
        e.saltos["https://otro.com/"] = (200, "", "")
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 1 and r3["avisos"] == [], r3  # sigue roto (otro motivo): sin repetir
        assert "redirige a otro sitio" in webs.memoria("www_redireccion")["textos"]["dazpremiumfit.com|www"]
        e.saltos["https://www.dazpremiumfit.com/"] = (200, "", "")
        assert any("Arreglado" in x for x in m.run({"seco": False})["avisos"])
        e.saltos["https://www.dazmond.com/"] = (0, "", "Name or service not known")
        assert "sin registro DNS" in m.run({"seco": False})["avisos"][0]


def prueba_http_https():
    m = cargar("m_http_a_https")
    p = {A: (200, "x"), B: (200, "x")}
    saltos = {"http://dazmond.com/": (301, "https://dazmond.com/", ""), "https://dazmond.com/": (200, "", ""),
              "http://dazpremiumfit.com/": (200, "", "")}
    with Entorno(p, NEG2, saltos) as e:
        r = m.run({"seco": False})
        assert r["metrica"] == 1 and len(r["avisos"]) == 1 and "se abre sin cifrar" in r["avisos"][0], r
        assert m.run({"seco": False})["avisos"] == []
        e.saltos["http://dazpremiumfit.com/"] = (301, "https://dazpremiumfit.com/", "")
        e.saltos["https://dazpremiumfit.com/"] = (200, "", "")
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 0 and any("Arreglado" in x for x in r3["avisos"]), r3
        e.saltos["http://dazmond.com/"] = (301, "http://dazmond.com/otra", "")
        e.saltos["http://dazmond.com/otra"] = (200, "", "")
        assert "sin cifrar" in m.run({"seco": False})["avisos"][0]


def prueba_analitica():
    m = cargar("m_analitica_estado")
    a = pagina(cuerpo='<script src="/js/c16-analitica.js"></script><script src="/js/consent.js"></script>')
    p = {A: (200, a), A + "js/c16-analitica.js": (200, "x"), A + "js/consent.js": (200, "x"), B: (200, pagina(cuerpo='<script src="/app.js"></script>'))}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["ok"] and r["metrica"] == 1 and r["avisos"] == [] and "dazpremiumfit.com" in r["detalle"], r  # primera vez: solo informa
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas[B] = (200, pagina(cuerpo='<script src="https://www.googletagmanager.com/gtag/js"></script>'))
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 2 and len(r3["avisos"]) == 1 and "Ya carga" in r3["avisos"][0], r3
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas[A + "js/c16-analitica.js"] = (404, "x")
        e.red.paginas[A + "js/consent.js"] = (404, "x")
        r5 = m.run({"seco": False})
        assert r5["metrica"] == 1 and "Dejó de cargar" in r5["avisos"][0] and "DAZMOND" in r5["avisos"][0], r5
        e.red.paginas[A] = (0, "red")
        r6 = m.run({"seco": False})
        assert r6["avisos"] == [] and r6["ok"], r6


def prueba_formularios():
    m = cargar("m_formularios")
    a = pagina(cuerpo='<form action="/api/registro" method="post"><input></form><form action="mailto:a@b.c"></form>')
    b = pagina(cuerpo='<form id="f"><input></form><script>fetch("/api/suscribir", {method: "POST", body: 1})</script>')
    p = {A: (200, a), A + "api/registro": (405, "x"), B: (200, b), B + "api/suscribir": (404, "x")}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["ok"] and r["metrica"] == 1 and len(r["avisos"]) == 1 and "api/suscribir" in r["avisos"][0], r
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas[A + "api/registro"] = (404, "x")
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 2 and len(r3["avisos"]) == 1 and "api/registro" in r3["avisos"][0] and "suscribir" not in r3["avisos"][0], r3
        e.red.paginas[B + "api/suscribir"] = (200, "ok")
        r4 = m.run({"seco": False})
        assert r4["metrica"] == 1 and any("Arreglado" in x for x in r4["avisos"]), r4


MOTORES = ["m_robots_txt", "m_paginas_legales", "m_idiomas", "m_imagenes_rotas", "m_compartir",
           "m_favicon_manifest", "m_www_redireccion", "m_http_a_https", "m_analitica_estado", "m_formularios"]


def prueba_red_caida_y_seco():
    from motores import ejecutar
    with Entorno({}, NEG2) as e:
        e.red.defecto = (0, "sin red")
        e.red.paginas[A] = TimeoutError("lento")
        for nombre in MOTORES:
            m = cargar(nombre)
            r = m.run({"seco": False})
            assert r["ok"] is False and r["avisos"] == [] and r["metrica"] == 0, (nombre, r)
            assert not os.path.exists(os.path.join(comun.ESTADO, m.NOMBRE + "_datos.json")), nombre
        assert ejecutar.main(["--seco", "--todos"]) == 0
    # modo seco: con problemas reales, no se apunta memoria
    with Entorno({A: (200, pagina()), B: (200, pagina())}, NEG2, {"https://www.dazmond.com/": (404, "", ""), "https://www.dazpremiumfit.com/": (404, "", "")}) as e:
        for nombre in MOTORES:
            m = cargar(nombre)
            m.run({"seco": True})
            assert not os.path.exists(os.path.join(comun.ESTADO, m.NOMBRE + "_datos.json")), nombre
        r = cargar("m_compartir").run({"seco": False})
        assert r["metrica"] == 2 and r["avisos"], r


def prueba_carga_conjunta():
    from motores import ejecutar
    motores, errores = ejecutar.cargar(os.path.join(RAIZ, "motores"))
    assert errores == [], errores
    nombres = [m.NOMBRE for m in motores]
    assert len(nombres) == len(set(nombres))
    for nombre in MOTORES:
        assert cargar(nombre).NOMBRE in nombres
    assert len(motores) >= 30, len(motores)


if __name__ == "__main__":
    for nombre, fn in list(globals().items()):
        if nombre.startswith("prueba_"):
            fn()
            print("OK", nombre)
    print("Todas las pruebas OK")
