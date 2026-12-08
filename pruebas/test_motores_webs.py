#!/usr/bin/env python3
"""Pruebas en seco de los 6 motores de calidad de webs, con red simulada (no sale a internet)."""
import importlib.util
import os
import shutil
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, webs  # noqa: E402


def cargar(nombre):
    ruta = os.path.join(RAIZ, "motores", nombre + ".py")
    spec = importlib.util.spec_from_file_location("t_" + nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


BUENA = """<html><head><title>DAZMOND tienda oficial de moda</title>
<meta name="description" content="Descripción larga de la tienda para que Google la entienda bien y la muestre completa.">
<link rel="canonical" href="https://dazmond.com/">
<link rel="alternate" hreflang="en" href="https://dazmond.com/en/"><link rel="alternate" hreflang="es" href="https://dazmond.com/">
<script type="application/ld+json">{"@type":"Organization","name":"DAZMOND"}</script></head>
<body><h1>Bienvenido</h1><a href="/ok.html">ok</a><a href="/roto.html">roto</a><a href="https://otra.com/x">fuera</a>
<a href="mailto:a@b.c">m</a><a href="#top">t</a>
<a href="https://buy.stripe.com/abc123">Comprar</a><a href="https://buy.stripe.com/muerto?x=1">Otro</a>
<script>var x = undefined; // TODO: nada</script>
<footer>Community16 LLC · DAZ Performance · Valmont</footer></body></html>"""

MALA = "<html><head><title>Hi</title></head><body><p>Revisión automática de la web: hay avisos. Total NaN € lorem ipsum [object Object] PENDIENTE_ID TODO: arreglar. TODO EN UNO es normal.</p></body></html>"


class Red:
    """Red falsa: dict url -> (codigo, texto). Lo que no está da 404."""
    def __init__(self, paginas):
        self.paginas = dict(paginas)
        self.llamadas = []

    def __call__(self, url, cabeceras=None, datos=None, metodo=None, espera=30):
        self.llamadas.append(url)
        v = self.paginas.get(url, (404, "no existe"))
        if isinstance(v, Exception):
            raise v
        return v


class Entorno:
    def __init__(self, paginas, negocios):
        self.red = Red(paginas)
        self.negocios = negocios

    def __enter__(self):
        self.tmp = tempfile.mkdtemp()
        self.ant = (comun.ESTADO, comun.http_json, webs._NEG)
        comun.ESTADO = self.tmp
        comun.http_json = self.red
        webs._NEG = self.negocios
        return self

    def __exit__(self, *a):
        comun.ESTADO, comun.http_json, webs._NEG = self.ant
        shutil.rmtree(self.tmp)


NEG2 = [{"nombre": "DAZMOND", "repo": "", "dominio": "dazmond.com"},
        {"nombre": "DAZ Premium Fit", "repo": "", "dominio": "dazpremiumfit.com"}]
SEGUNDA = "<html><head><title>DAZ Premium Fit</title></head><body>Hola</body></html>"


def prueba_enlaces_pago():
    m = cargar("m_enlaces_pago")
    p = {"https://dazmond.com/": (200, BUENA), "https://dazpremiumfit.com/": (200, SEGUNDA),
         "https://buy.stripe.com/abc123": (200, "<html><body>Pagar</body><script>var s='inactive'</script></html>"),
         "https://buy.stripe.com/muerto?x=1": (404, "x")}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["ok"] and r["metrica"] == 1, r
        assert len(r["avisos"]) == 1 and "buy.stripe.com/muerto" in r["avisos"][0] and "x=1" not in r["avisos"][0], r
        r2 = m.run({"seco": False})
        assert r2["metrica"] == 1 and r2["avisos"] == [], r2  # sin repetir
        # se arregla y se vuelve a romper: vuelve a avisar
        e.red.paginas["https://buy.stripe.com/muerto?x=1"] = (200, "ok")
        assert m.run({"seco": False})["metrica"] == 0
        e.red.paginas["https://buy.stripe.com/muerto?x=1"] = (200, "<html><body><p>This link is no longer active</p></body></html>")
        r4 = m.run({"seco": False})
        assert r4["metrica"] == 1 and len(r4["avisos"]) == 1, r4
        # solo lectura: nunca se usa POST ni datos
        assert all(u.startswith("https://") for u in e.red.llamadas)


def prueba_enlaces_pago_red_caida():
    m = cargar("m_enlaces_pago")
    with Entorno({"https://dazmond.com/": (0, "sin red"), "https://dazpremiumfit.com/": ConnectionError("x")}, NEG2):
        r = m.run({"seco": False})
        assert r["ok"] is False and r["metrica"] == 0 and r["avisos"] == [], r


def prueba_seo():
    m = cargar("m_seo_portada")
    p = {"https://dazmond.com/": (200, BUENA), "https://dazpremiumfit.com/": (200, SEGUNDA)}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["ok"] and r["metrica"] == 1, r
        assert len(r["avisos"]) == 1 and "DAZ Premium Fit" in r["avisos"][0], r
        for t in ("descripción", "hreflang", "canonical", "estructurados"):
            assert t in r["avisos"][0], (t, r["avisos"][0])
        r2 = m.run({"seco": False})
        assert r2["avisos"] == [] and r2["metrica"] == 1
        # fallo nuevo en la buena -> aviso solo de eso
        e.red.paginas["https://dazmond.com/"] = (200, BUENA.replace('<link rel="canonical" href="https://dazmond.com/">', ""))
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 2 and len(r3["avisos"]) == 1 and "canónica" in r3["avisos"][0], r3
        # portada que no carga: no cuenta como arreglada ni da aviso
        e.red.paginas["https://dazpremiumfit.com/"] = (0, "red")
        r4 = m.run({"seco": False})
        assert r4["avisos"] == [] and r4["ok"], r4
        e.red.paginas["https://dazpremiumfit.com/"] = (200, SEGUNDA)
        assert m.run({"seco": False})["avisos"] == []  # sigue igual, no hay novedad


def prueba_enlaces_rotos():
    m = cargar("m_enlaces_rotos")
    p = {"https://dazmond.com/": (200, BUENA), "https://dazpremiumfit.com/": (200, SEGUNDA),
         "https://dazmond.com/ok.html": (200, "x"), "https://dazmond.com/roto.html": (404, "x")}
    with Entorno(p, NEG2) as e:
        r = m.run({"seco": False})
        assert r["metrica"] == 1 and len(r["avisos"]) == 1 and "roto.html" in r["avisos"][0], r
        assert not any("otra.com" in u or "mailto" in u for u in e.red.llamadas), e.red.llamadas
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas["https://dazmond.com/ok.html"] = (500, "x")
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 2 and len(r3["avisos"]) == 1 and "ok.html" in r3["avisos"][0] and "roto.html" not in r3["avisos"][0]
        # límite de 60
        muchos = "".join(f'<a href="/p{i}">x</a>' for i in range(100))
        assert len(m.internos(muchos, "dazmond.com", "https://dazmond.com/")) == 60


def prueba_velocidad():
    m = cargar("m_velocidad")
    with Entorno({"https://dazmond.com/": (200, BUENA), "https://dazpremiumfit.com/": (200, SEGUNDA)}, NEG2) as e:
        orig = webs.fetch
        pasos = {"seg": 0.2}

        def falso(url, espera=20):
            r = orig(url, espera)
            r["seg"] = pasos["seg"]
            return r
        webs.fetch = falso
        try:
            for _ in range(5):
                r = m.run({"seco": False})
                assert r["metrica"] == 0 and r["avisos"] == [], r
            pasos["seg"] = 5.0
            r = m.run({"seco": False})
            assert r["metrica"] == 2 and len(r["avisos"]) == 2, r
            assert all("más del doble" in a for a in r["avisos"])
            r = m.run({"seco": False})
            assert r["metrica"] == 2 and r["avisos"] == [], r  # sin repetir
        finally:
            webs.fetch = orig
        mem = webs.memoria("velocidad")
        assert len(mem["serie"]["dazmond.com"]) == 7 and "kb" in mem["serie"]["dazmond.com"][0]
        # modo seco: no apunta nada
        antes = open(os.path.join(comun.ESTADO, "velocidad_datos.json")).read()
        m.run({"seco": True})
        assert open(os.path.join(comun.ESTADO, "velocidad_datos.json")).read() == antes


def prueba_aislamiento():
    m = cargar("m_aislamiento_marcas")
    negs = [{"nombre": "DAZ Premium Fit", "repo": "", "dominio": "dazpremiumfit.com"},
            {"nombre": "DAZ Performance", "repo": "", "dominio": "dazperformance.com"},
            {"nombre": "Valmont", "repo": "", "dominio": "valmontco.com"}]
    portada = ("<html><head><title>DAZ Premium Fit</title></head><body><p>Community16 LLC · Suplementos</p>"
               "<footer>© Community16 LLC · DAZ Performance · Valmont &amp; Co</footer></body></html>")
    mezcla = "<html><head><title>Pack</title></head><body><p>Mira también Valmont Academy y DAZ Performance.</p></body></html>"
    limpia = "<html><head><title>Otra</title></head><body><p>Nada raro. Community16 LLC.</p></body></html>"
    sitemap = ('<urlset><url><loc>https://dazpremiumfit.com/</loc></url><url><loc>https://dazpremiumfit.com/pack.html</loc></url>'
               '<url><loc>https://dazpremiumfit.com/otra.html</loc></url><url><loc>https://ajeno.com/x</loc></url></urlset>')
    p = {"https://dazpremiumfit.com/": (200, portada), "https://dazpremiumfit.com/sitemap.xml": (200, sitemap),
         "https://dazpremiumfit.com/pack.html": (200, mezcla), "https://dazpremiumfit.com/otra.html": (200, limpia),
         "https://dazperformance.com/": (200, "<html><head><title>x</title></head><body>DAZ Performance hub</body></html>"),
         "https://valmontco.com/": (200, "<html><head><title>V</title></head><body>Valmont</body></html>")}
    with Entorno(p, negs) as e:
        r = m.run({"seco": False})
        assert r["metrica"] == 1, r  # portada limpia (pie y Community16 permitidos), pack.html mezcla
        assert len(r["avisos"]) == 1 and "pack.html" in r["avisos"][0], r
        assert "Valmont" in r["avisos"][0] and "DAZ Performance" in r["avisos"][0]
        assert not any("ajeno.com" in u for u in e.red.llamadas)
        assert m.run({"seco": False})["avisos"] == []
        # el pie solo no salta; ahora en el cuerpo de la portada sí
        e.red.paginas["https://dazpremiumfit.com/"] = (200, portada.replace("Suplementos", "Suplementos de DAZMOND"))
        negs.append({"nombre": "DAZMOND", "repo": "", "dominio": "dazmond.com"})
        e.red.paginas["https://dazmond.com/"] = (200, "<html><head><title>x</title></head><body>hola</body></html>")
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 2 and len(r3["avisos"]) == 1 and "DAZMOND" in r3["avisos"][0], r3
        # excepción por par permitido
        m.PARES_PERMITIDOS["dazpremiumfit.com"] = {"dazmond.com", "valmontco.com", "dazperformance.com"}
        assert m.run({"seco": False})["metrica"] == 0
        m.PARES_PERMITIDOS.clear()
    # reglas finas
    pats = m.patrones([{"nombre": n, "dominio": d} for n, d in [("DAZ Premium Fit", "dazpremiumfit.com"), ("DAZ Performance", "dazperformance.com"), ("DAZMOND", "dazmond.com")]])
    nombres = {"dazpremiumfit.com": "DAZ Premium Fit", "dazperformance.com": "DAZ Performance", "dazmond.com": "DAZMOND"}
    ok = "<body><p>Compra ya.</p><p>Nexus, DAZMOND y DAZ Performance pertenecen a Community16 LLC. Contenido informativo.</p></body>"
    assert m.marcas_ajenas(ok, "dazpremiumfit.com", pats, nombres) == []
    ad = "<body><p>Publicidad: DAZMOND &amp; Co. Mira.</p><p>Hecho por Community16 LLC.</p></body>"
    assert m.marcas_ajenas(ad, "dazpremiumfit.com", pats, nombres) == ["DAZMOND"]
    assert m.marcas_ajenas("<body>DAZ Premium Fit</body>", "dazpremiumfit.com", pats, nombres) == []
    assert m.marcas_ajenas("<body>Daz Premium Fit y dazmondial</body>", "dazperformance.com", pats, nombres) == ["DAZ Premium Fit"]


def prueba_textos_internos():
    m = cargar("m_textos_internos_visibles")
    with Entorno({"https://dazmond.com/": (200, BUENA), "https://dazpremiumfit.com/": (200, MALA)}, NEG2) as e:
        r = m.run({"seco": False})
        assert r["metrica"] == 1, r  # BUENA solo tiene undefined/TODO dentro de <script>
        assert len(r["avisos"]) == 1 and r["avisos"][0].count("Texto interno visible") == 6, r
        assert "TODO:" in r["avisos"][0]
        assert m.run({"seco": False})["avisos"] == []
        e.red.paginas["https://dazmond.com/"] = (200, BUENA.replace("<h1>Bienvenido</h1>", "<h1>Precio: NaN</h1>"))
        r3 = m.run({"seco": False})
        assert r3["metrica"] == 2 and len(r3["avisos"]) == 1 and "NaN" in r3["avisos"][0], r3
        # «TODO EN UNO» en mayúsculas del español no es un texto interno
        assert "todo" not in m.hallazgos("<body>TODO EN UNO para ti</body>")


def prueba_fallo_de_red_no_rompe_y_con_ejecutor():
    from motores import ejecutar
    with Entorno({}, NEG2) as e:
        e.red.paginas["https://dazmond.com/"] = TimeoutError("lento")
        for nombre in ("m_enlaces_pago", "m_seo_portada", "m_enlaces_rotos", "m_velocidad",
                       "m_aislamiento_marcas", "m_textos_internos_visibles"):
            r = cargar(nombre).run({"seco": True})
            assert r["ok"] is False and r["avisos"] == [], (nombre, r)
        assert ejecutar.main(["--seco", "--todos"]) == 0


if __name__ == "__main__":
    for nombre, fn in list(globals().items()):
        if nombre.startswith("prueba_"):
            fn()
            print("OK", nombre)
    print("Todas las pruebas OK")
