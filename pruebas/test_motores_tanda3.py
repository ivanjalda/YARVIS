"""Pruebas de la tercera tanda de motores (20 motores) con red y archivos simulados.

Se ejecuta con: python3 -m unittest discover -s pruebas -p "test_motores_*.py"
No hace ninguna petición de verdad: todo pasa por una red falsa.
"""
import datetime as dt
import importlib.util
import json
import os
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, ejecutar, util_negocio, util_t3, webs  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 9, 12, 0, tzinfo=dt.timezone.utc)


def leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return f.read()


def motor(nombre):
    ruta = os.path.join(CARPETA, "m_" + nombre + ".py")
    spec = importlib.util.spec_from_file_location("t3_" + nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Red:
    """Red falsa: url -> (codigo, cuerpo). caida=True hace fallar todo (código 0)."""

    def __init__(self):
        self.paginas, self.cabeceras, self.caida = {}, {}, False

    def http_json(self, url, cabeceras=None, datos=None, metodo=None, espera=30):
        if self.caida:
            return 0, "sin red"
        c, cuerpo = self.paginas.get(url, (404, ""))
        if isinstance(cuerpo, (dict, list)):
            return c, cuerpo
        try:
            return c, json.loads(cuerpo) if url.startswith("https://api.github.com") else cuerpo
        except Exception:
            return c, cuerpo

    def cabs(self, url, metodo="HEAD", espera=15, leer=0):
        if self.caida:
            return 0, {}, 0
        c, cab = self.cabeceras.get(url, (404, {}))
        return c, cab, 0


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.viejo = (comun.ESTADO, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios, util_negocio.repos)
        comun.ESTADO = self.tmp
        self.red = Red()
        comun.http_json = self.red.http_json
        util_t3.cabs = self.red.cabs
        comun.ahora = lambda: AHORA
        self.web("web.com")

    def tearDown(self):
        (comun.ESTADO, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios, util_negocio.repos) = self.viejo

    def web(self, dominio):
        webs.negocios = lambda: [{"nombre": "Web", "repo": "", "dominio": dominio}]
        self.dom = dominio

    def repos(self, *nombres):
        util_negocio.repos = lambda: [{"nombre": n.capitalize(), "repo": "ivanjalda/" + n, "dominio": None} for n in nombres]

    def memoria_existe(self, nombre):
        return os.path.exists(os.path.join(self.tmp, nombre + "_datos.json"))

    def pagina(self, html, ruta=""):
        self.red.paginas[f"https://{self.dom}/{ruta}"] = (200, html)


def pag(cuerpo, cabeza=""):
    return f'<html lang="es"><head><title>Portada de prueba larga</title>{cabeza}</head><body>{cuerpo}</body></html>'


ANO = AHORA.year


# ---------------------------------------------------------------- ciclo común de los motores de portada
CASOS = {
    # nombre: (dominio, html_malo, html_bueno)
    "fechas_caducadas": ("web.com", pag(f"<p>Hola</p><footer>© {ANO - 2} Web</footer>"), pag(f"<footer>© {ANO} Web</footer>")),
    "promesas_prohibidas": ("sportevlab.com", pag("<p>Ganancias seguras y pronóstico garantizado</p>"), pag("<p>Nada está garantizado.</p>")),
    "avisos_obligatorios": ("sportevlab.com", pag("<p>Pronósticos</p>"), pag("<footer>+18 · Juego responsable</footer>")),
    "contacto_visible": ("web.com", pag("<p>Hola</p>"), pag('<a href="mailto:hola@web.com">Escríbenos</a>')),
    "canonical_coherente": ("web.com", pag("", '<link rel="canonical" href="https://ivanjalda.github.io/web/">'),
                            pag("", '<link rel="canonical" href="https://web.com/">')),
    "mixed_content": ("web.com", pag('<img src="http://web.com/a.png">'), pag('<img src="https://web.com/a.png">')),
}


class CicloPortada(Base):
    def test_ciclo_completo(self):
        for nombre, (dom, malo, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                self.tmp2 = tempfile.mkdtemp()
                comun.ESTADO = self.tmp2
                self.web(dom)
                m = motor(nombre)
                self.pagina(malo)
                r = m.run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertGreaterEqual(r["metrica"], 1, r)
                self.assertTrue(r["avisos"], "debe avisar de lo nuevo")
                r2 = m.run({"seco": False})
                self.assertEqual(r2["avisos"], [], "no debe repetir el aviso")
                self.pagina(bueno)
                r3 = m.run({"seco": False})
                self.assertEqual(r3["metrica"], 0)
                self.assertTrue(any("Arreglado" in a for a in r3["avisos"]), r3)
                r4 = m.run({"seco": False})
                self.assertEqual(r4["avisos"], [])

    def test_sin_red_no_rompe_ni_toca_memoria(self):
        for nombre, (dom, malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                comun.ESTADO = tempfile.mkdtemp()
                self.web(dom)
                m = motor(nombre)
                self.pagina(malo)
                m.run({"seco": False})
                ruta = os.path.join(comun.ESTADO, nombre + "_datos.json")
                antes = leer(ruta)
                self.red.caida = True
                r = m.run({"seco": False})
                self.red.caida = False
                self.assertFalse(r["ok"])
                self.assertEqual(r["avisos"], [])
                self.assertEqual(leer(ruta), antes)

    def test_modo_seco_no_guarda_memoria(self):
        for nombre, (dom, malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                comun.ESTADO = tempfile.mkdtemp()
                self.web(dom)
                self.pagina(malo)
                r = motor(nombre).run({"seco": True})
                self.assertTrue(r["avisos"])
                self.assertFalse(os.path.exists(os.path.join(comun.ESTADO, nombre + "_datos.json")))


# ---------------------------------------------------------------- reglas de contenido (falsos positivos)
class ReglasContenido(Base):
    def n(self, dom="web.com"):
        return {"nombre": "Web", "repo": "", "dominio": dom}

    def test_fechas(self):
        m = motor("fechas_caducadas")
        f = lambda t: m.analizar(self.n(), pag(t))  # noqa: E731
        self.assertIn("copyright", f(f"<footer>© 2024 Web</footer>"))
        self.assertIn("copyright", f(f"<footer>Copyright 2023-{ANO - 1} Web</footer>"))
        self.assertEqual(f(f"<footer>© 2019-{ANO} Web</footer>"), {})
        self.assertEqual(f("<p>Updated daily. Founded 2019 in Madrid.</p>"), {})
        self.assertEqual(f(f"<p>Temporada {ANO - 1}-{str(ANO)[2:]}</p>"), {})
        self.assertIn("anio", f(f"<p>Temporada {ANO - 2}</p>"))
        self.assertIn("anio", f(f"<p>Actualizado en marzo de {ANO - 1}</p>"))
        self.assertTrue(any(k.startswith("fecha_") for k in f("<p>Oferta hasta el 31/12/2025</p>")))
        self.assertTrue(any(k.startswith("fecha_") for k in f("<p>Offer valid until December 31, 2025</p>")))
        self.assertEqual(f("<p>Oferta hasta el 31/12/2030</p>"), {})
        self.assertEqual(f("<p>Founded in 2015, desde el 12/03/2020 con vosotros</p>"), {})
        self.assertIn("titulo", m.analizar(self.n(), pag("", "").replace("Portada de prueba larga", f"Mejores apps de {ANO - 1}")))

    def test_promesas(self):
        m = motor("promesas_prohibidas")
        f = lambda dom, t: m.analizar(self.n(dom), pag(t))  # noqa: E731
        self.assertTrue(f("valmontco.com", "<p>Retorno garantizado del 10%</p>"))
        self.assertTrue(f("valmontco.com", "<p>Inversión sin riesgo</p>"))
        self.assertEqual(f("valmontco.com", "<p>No prometemos nada: ningún resultado está garantizado.</p>"), {})
        self.assertEqual(f("valmontco.com", "<p>Satisfacción garantizada con devolución en 30 días</p>"), {})
        self.assertTrue(f("auroraalma.com", "<p>Esto te cura la ansiedad</p>"))
        self.assertEqual(f("auroraalma.com", "<p>Contenido curated y secure</p>"), {})
        self.assertEqual(f("auroraalma.com", "<p>No sustituye a un médico ni cura nada.</p>"), {})
        self.assertTrue(f("sportevlab.com", "<p>Apuestas seguras cada día</p>"))
        self.assertEqual(f("dazmond.com", "<p>Garantizado</p>"), {}, "fuera de los grupos no se mira")

    def test_avisos(self):
        m = motor("avisos_obligatorios")
        n = lambda d: self.n(d)  # noqa: E731
        self.assertEqual(set(m.analizar(n("sportevlab.com"), pag("<p>hola</p>"))), {"mas18", "juego"})
        self.assertEqual(m.analizar(n("sportevlab.com"), pag("<footer>18+ Jugar con responsabilidad</footer>")), {})
        self.assertEqual(m.analizar(n("auroraalma.com"), pag('<a href="tel:988">Llamar al 988</a>')), {})
        self.assertIn("crisis", m.analizar(n("auroraalma.com"), pag("<p>Bienvenido</p>")))
        self.dom = "valmontco.com"
        self.assertEqual(m.analizar(n("valmontco.com"), pag("<p>Contenido solo educativo; no es asesoramiento financiero.</p>")), {})
        # el aviso puede estar en la página legal
        self.red.paginas["https://valmontco.com/aviso-legal.html"] = (200, pag("<p>Esto no constituye asesoramiento financiero</p>"))
        self.assertEqual(m.analizar(n("valmontco.com"), pag('<a href="/aviso-legal.html">Aviso legal</a>')), {})
        self.assertIn("no_asesoramiento", m.analizar(n("valmontco.com"), pag("<p>Hola</p>")))
        self.assertIn("no_legal", m.analizar(n("visaglobo.com"), pag("<p>Visados</p>")))
        self.assertEqual(m.analizar(n("visaglobo.com"), pag("<p>Esto no es asesoría legal.</p>")), {})

    def test_contacto(self):
        m = motor("contacto_visible")
        self.assertEqual(m.analizar(self.n(), pag("<footer>Escríbenos a ayuda@web.com</footer>")), {})
        self.assertEqual(m.analizar(self.n(), pag('<a href="/contacto.html">Contacto</a>')), {})
        self.assertEqual(m.analizar(self.n(), pag("<form><input type=email><button>Enviar</button></form>")), {})
        self.assertIn("sin_contacto", m.analizar(self.n(), pag('<img src="logo@2x.png"><p>Hola</p>')))

    def test_precios(self):
        m = motor("precios_coherentes")
        portada = pag('<p>Premium $9.99/month</p><a href="/premium.html">Precios</a><p>Libro $5</p>')
        self.red.paginas["https://web.com/premium.html"] = (200, pag("<h1>Premium</h1><p>$14.99 per month</p>"))
        r = m.analizar(self.n(), portada)
        self.assertEqual(list(r), ["precio_999"])
        self.red.paginas["https://web.com/premium.html"] = (200, pag("<p>Premium 9,99 $ al mes</p>"))
        self.assertEqual(m.analizar(self.n(), portada), {})
        self.red.paginas["https://web.com/premium.html"] = (404, "")
        self.assertEqual(m.analizar(self.n(), portada), {}, "si la página de precios no carga, no se afirma nada")
        self.assertEqual(m.analizar(self.n(), pag("<p>Libro $5</p>")), {}, "precio suelto sin plan no cuenta")
        self.assertEqual(m.valor("1.299,50"), 1299.5)
        self.assertEqual(m.valor("1,299"), 1299.0)
        self.assertEqual(m.valor("9,99"), 9.99)

    def test_moneda(self):
        m = motor("moneda_mercado")
        self.assertIn("euros", m.analizar(self.n(), '<html lang="en"><body>Premium €9 / month</body></html>'))
        self.assertEqual(m.analizar(self.n(), '<html lang="en"><body>Premium $9 / month and €8</body></html>'), {})
        self.assertEqual(m.analizar(self.n(), pag("<p>Premium 9 €</p>")), {}, "sin versión en inglés no se juzga")
        self.red.paginas["https://web.com/en/"] = (200, "<html lang='en'><body>Plans 9 EUR</body></html>")
        self.assertIn("euros", m.analizar(self.n(), pag("<p>Hola</p>")))

    def test_canonical(self):
        m = motor("canonical_coherente")
        self.assertEqual(m.analizar(self.n(), pag("", '<link rel="canonical" href="/">')), {})
        self.assertEqual(m.analizar(self.n(), pag("", '<link rel="canonical" href="https://www.web.com/x">')), {})
        self.assertIn("canonical", m.analizar(self.n(), pag("", '<link rel="canonical" href="https://otra.com/">')))
        self.assertIn("hreflang", m.analizar(self.n(), pag("", '<link rel="alternate" hreflang="en" href="https://x.github.io/en/">')))
        self.assertEqual(m.analizar(self.n(), pag("<p>sin canonical</p>")), {})

    def test_mixed_content(self):
        m = motor("mixed_content")
        r, cuenta = m.analizar(self.n(), pag('<a href="http://otra.com">enlace</a><link rel="stylesheet" href="http://web.com/a.css">'
                                            '<img srcset="http://web.com/b.png 2x"><div style="background:url(http://x.com/y.jpg)"></div>'))
        self.assertEqual(cuenta, 3)
        r, cuenta = m.analizar(self.n(), pag('<a href="http://otra.com">enlace</a><svg xmlns="http://www.w3.org/2000/svg"></svg>'))
        self.assertEqual(cuenta, 0)


# ---------------------------------------------------------------- motores técnicos
class Tecnicos(Base):
    def test_peso_imagenes(self):
        m = motor("peso_imagenes")
        self.pagina(pag('<img src="/grande.png"><img src="/chica.png"><img src="data:image/png;base64,AAA">', '<meta property="og:image" content="https://web.com/og.jpg">'))
        self.red.cabeceras["https://web.com/grande.png"] = (200, {"content-length": str(900 * 1024)})
        self.red.cabeceras["https://web.com/chica.png"] = (200, {"content-length": "20000"})
        self.red.cabeceras["https://web.com/og.jpg"] = (200, {"content-length": str(600 * 1024)})
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 2, r)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        self.red.cabeceras["https://web.com/grande.png"] = (200, {"content-length": "1000"})
        r3 = m.run({"seco": False})
        self.assertEqual(r3["metrica"], 1)
        self.assertTrue(any("Arreglado" in a for a in r3["avisos"]))
        comun.ESTADO = tempfile.mkdtemp()
        self.assertFalse(m.run({"seco": True}) is None)
        self.assertFalse(os.path.exists(os.path.join(comun.ESTADO, "peso_imagenes_datos.json")))
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_scripts_rotos(self):
        m = motor("scripts_rotos")
        self.pagina(pag('<script src="/app.js"></script><script src="https://cdn.otra.com/x.js"></script>'
                        '<link rel="stylesheet" href="estilo.css"><script>var a=1</script>'))
        self.red.paginas["https://web.com/app.js"] = (404, "")
        self.red.paginas["https://web.com/estilo.css"] = (200, "a{}")
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 1, r)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        self.red.paginas["https://web.com/app.js"] = (200, "x")
        r3 = m.run({"seco": False})
        self.assertEqual(r3["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r3["avisos"]))
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_cabeceras(self):
        m = motor("cabeceras_seguridad")
        self.red.cabeceras["https://web.com/"] = (200, {"strict-transport-security": "max-age=1"})
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 1)
        self.assertIn("solo informo", r["avisos"][0])
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        self.red.cabeceras["https://web.com/"] = (200, {"strict-transport-security": "x", "x-content-type-options": "nosniff",
                                                         "referrer-policy": "no-referrer", "x-frame-options": "DENY"})
        r3 = m.run({"seco": False})
        self.assertEqual(r3["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r3["avisos"]))
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_cabeceras_github_pages_un_solo_aviso(self):
        m = motor("cabeceras_seguridad")
        self.red.cabeceras["https://web.com/"] = (200, {"server": "GitHub.com"})
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Cloudflare", r["avisos"][0])

    def test_404(self):
        m = motor("404_personalizada")
        url = f"https://web.com/{m.RUTA}"
        self.red.paginas[url] = (404, "<html><body><h1>404</h1>The site configured at this address does not contain the requested file.</body></html>")
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        propia = "<html><head><title>No encontrada</title></head><body><h1>Esta página no existe</h1><p>" + "texto " * 60 + '</p><a href="/">Volver al inicio</a></body></html>'
        self.red.paginas[url] = (404, propia)
        r3 = m.run({"seco": False})
        self.assertEqual(r3["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r3["avisos"]))
        self.red.paginas[url] = (200, propia)
        self.assertEqual(m.run({"seco": False})["metrica"], 1, "200 en página inexistente = soft 404")
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])


# ---------------------------------------------------------------- motores de repos y coordinación
def commit(fecha):
    return (200, [{"commit": {"committer": {"date": fecha.strftime("%Y-%m-%dT%H:%M:%SZ")}}}])


API = "https://api.github.com/repos/ivanjalda/"
RAW = "https://raw.githubusercontent.com/"


class Repos(Base):
    def test_conversaciones_activas(self):
        m = motor("conversaciones_activas")
        self.repos("uno", "dos", "tres")
        self.red.paginas[API + "uno/commits?per_page=1"] = commit(AHORA - dt.timedelta(hours=2))
        self.red.paginas[API + "dos/commits?per_page=1"] = commit(AHORA - dt.timedelta(hours=30))
        self.red.paginas[API + "tres/commits?per_page=1"] = commit(AHORA - dt.timedelta(hours=100))
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 2, r)
        self.assertEqual(len(r["avisos"]), 2)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        self.red.paginas[API + "dos/commits?per_page=1"] = commit(AHORA - dt.timedelta(hours=60))
        r3 = m.run({"seco": False})
        self.assertEqual(len(r3["avisos"]), 1, r3)  # solo lo nuevo: «dos» pasa de 24 h a 48 h
        self.red.paginas[API + "dos/commits?per_page=1"] = commit(AHORA - dt.timedelta(hours=1))
        r4 = m.run({"seco": False})
        self.assertTrue(any("Arreglado" in a for a in r4["avisos"]))
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_conversaciones_repo_privado_no_leido_se_conserva(self):
        m = motor("conversaciones_activas")
        self.repos("uno", "priv")
        self.red.paginas[API + "uno/commits?per_page=1"] = commit(AHORA - dt.timedelta(hours=30))
        self.red.paginas[API + "priv/commits?per_page=1"] = commit(AHORA - dt.timedelta(hours=30))
        m.run({"seco": False})
        del self.red.paginas[API + "priv/commits?per_page=1"]
        r = m.run({"seco": False})
        self.assertTrue(r["ok"])
        self.assertEqual(r["avisos"], [], "un repo que no se pudo leer no cuenta como arreglado")

    def test_ceo_motores(self):
        m = motor("ceo_motores")
        arbol = {"tree": [{"type": "blob", "path": p} for p in
                          ["ceo/motores/a.py", "ceo/motores/b.py", "ceo/motores/comun.py", "estado/a.json", "estado/c.json", "README.md"]]}
        self.red.paginas[API + "CEO-Community16/git/trees/HEAD?recursive=1"] = (200, arbol)
        viejo = (AHORA - dt.timedelta(hours=80)).isoformat()
        self.red.paginas[RAW + "ivanjalda/CEO-Community16/main/estado/a.json"] = (200, json.dumps({"revisado": viejo}))
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 2, r)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        self.red.paginas[RAW + "ivanjalda/CEO-Community16/main/estado/a.json"] = (200, json.dumps({"revisado": AHORA.isoformat()}))
        r3 = m.run({"seco": False})
        self.assertEqual(r3["metrica"], 1)
        self.assertTrue(r3["avisos"])
        del self.red.paginas[API + "CEO-Community16/git/trees/HEAD?recursive=1"]
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_agente_tiendas(self):
        m = motor("agente_tiendas")
        est = {"actualizado": (AHORA - dt.timedelta(hours=1)).isoformat(),
               "ejecuciones": {"ganadores.yml": {"resultado": "failure", "fallos_recientes": 4}, "otro.yml": {"resultado": "success", "fallos_recientes": 0}}}
        url = RAW + "ivanjalda/agente-tiendas/main/yarvis/estado.json"
        self.red.paginas[url] = (200, json.dumps(est))
        self.red.paginas[RAW + "ivanjalda/agente-tiendas/main/yarvis/extra_problemas.json"] = (200, json.dumps({"problemas": []}))
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        est["ejecuciones"]["ganadores.yml"] = {"resultado": "success", "fallos_recientes": 0}
        self.red.paginas[url] = (200, json.dumps(est))
        r3 = m.run({"seco": False})
        self.assertEqual(r3["metrica"], 0)
        self.assertTrue(any("arreglado" in a.lower() for a in r3["avisos"]))
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_respaldo_ias(self):
        m = motor("respaldo_ias")
        repo = "ivanjalda/YARVIS"
        runs = {"workflow_runs": [{"status": "completed", "conclusion": "success", "updated_at": (AHORA - dt.timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M:%SZ")}]}
        self.red.paginas[API + "YARVIS/actions/workflows/respaldo.yml/runs?per_page=5"] = (200, runs)
        self.red.paginas[API + "YARVIS/contents/noche/propuestas"] = (200, [{"name": "2026-12-08", "type": "dir"}, {"name": "2026-12-09", "type": "dir"}])
        self.red.paginas[API + "YARVIS/contents/noche/propuestas/2026-12-09"] = (200, [{"name": "0306-x-revision.md"}])
        raw = RAW + repo + "/main/noche/propuestas/2026-12-09/0306-x-revision.md"
        self.red.paginas[raw] = (200, "- Hecha por: IA de respaldo **Cloudflare Workers AI/@cf/meta/llama** (no es Claude) · 09/12/2026")
        r = m.run({"seco": False, "repo": repo})
        self.assertEqual(r["metrica"], 1, r)
        self.assertIn("Gemini", r["avisos"][0])
        self.assertEqual(m.run({"seco": False, "repo": repo})["avisos"], [])
        self.red.paginas[raw] = (200, "- Hecha por: IA de respaldo **Gemini/gemini-2.0** (no es Claude)")
        r3 = m.run({"seco": False, "repo": repo})
        self.assertEqual(r3["metrica"], 0)
        self.assertTrue(any("arreglado" in a.lower() for a in r3["avisos"]))
        runs["workflow_runs"][0]["conclusion"] = "failure"
        self.red.paginas[API + "YARVIS/actions/workflows/respaldo.yml/runs?per_page=5"] = (200, runs)
        self.assertTrue(m.run({"seco": False, "repo": repo})["avisos"])
        self.red.caida = True
        self.assertFalse(m.run({"seco": False, "repo": repo})["ok"])

    def test_respaldo_ias_con_motivos(self):
        m = motor("respaldo_ias")
        repo = "ivanjalda/YARVIS"
        runs = {"workflow_runs": [{"status": "completed", "conclusion": "success", "updated_at": (AHORA - dt.timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M:%SZ")}]}
        self.red.paginas[API + "YARVIS/actions/workflows/respaldo.yml/runs?per_page=5"] = (200, runs)
        self.red.paginas[API + "YARVIS/contents/noche/propuestas"] = (200, [{"name": "2026-12-09", "type": "dir"}])
        self.red.paginas[API + "YARVIS/contents/noche/propuestas/2026-12-09"] = (200, [{"name": "0306-x-revision.md"}])
        raw = RAW + repo + "/main/noche/propuestas/2026-12-09/0306-x-revision.md"
        self.red.paginas[raw] = (200, "- Hecha por: IA de respaldo **Cloudflare Workers AI/@cf/meta/llama** (no es Claude)\n"
                                      "- Antes no respondieron: OpenRouter/deepseek:free: 429; Gemini/gemini-flash-latest: 401\n")
        r = m.run({"seco": False, "repo": repo})
        self.assertEqual(r["metrica"], 2, r)
        self.assertIn("Gemini (llave no válida)", r["detalle"])
        self.assertIn("OpenRouter (cupo gratis agotado)", r["detalle"])
        self.red.paginas[raw] = (200, "- Hecha por: IA de respaldo **Cloudflare Workers AI/@cf/x** (no es Claude)\n- Antes no respondieron: ninguna\n")
        r2 = m.run({"seco": False, "repo": repo})
        self.assertEqual(r2["metrica"], 0, r2)
        self.assertTrue(any("arreglado" in a.lower() for a in r2["avisos"]))
        self.red.paginas[raw] = (200, "- Hecha por: IA de respaldo **Groq/openai/gpt-oss-120b** (no es Claude)\n"
                                      "- Antes no respondieron: Groq/llama-3.3-70b-versatile: 404; Groq: modelos de hoy openai/gpt-oss-120b\n")
        self.assertEqual(m.run({"seco": False, "repo": repo})["metrica"], 0)

    def test_autorizaciones_antiguas(self):
        m = motor("autorizaciones_antiguas")
        _raiz = comun.RAIZ
        comun.RAIZ = tempfile.mkdtemp()  # sin noche/autorizaciones.md en disco: se lee la copia simulada
        self.addCleanup(setattr, comun, "RAIZ", _raiz)
        url = RAW + "ivanjalda/YARVIS/main/noche/autorizaciones.md"
        self.red.paginas[url] = (200, "# Autorizaciones\n\n1. **Abrir cuenta X** · negocio A\n2. **Revisar Y** (2026-11-01)\n\n## Hecho\n- 3. Algo\n")
        comun.ahora = lambda: dt.datetime(2026, 11, 5, 12, 0, tzinfo=dt.timezone.utc)
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 1, r)  # el 2 trae fecha antigua; el 1 es nuevo para el motor
        self.assertEqual(len(r["avisos"]), 1)
        self.assertEqual(m.run({"seco": False})["avisos"], [], "resumen solo si cambia")
        comun.ahora = lambda: dt.datetime(2026, 11, 10, 12, 0, tzinfo=dt.timezone.utc)
        r3 = m.run({"seco": False})
        self.assertEqual(r3["metrica"], 2)
        self.assertEqual(len(r3["avisos"]), 1)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        self.red.paginas[url] = (200, "# Autorizaciones\n\n## Hecho\n- 1. Todo\n")
        r5 = m.run({"seco": False})
        self.assertEqual(r5["metrica"], 0)
        self.assertIn("Ya no queda", r5["avisos"][0])
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_autorizaciones_antiguas_seco(self):
        m = motor("autorizaciones_antiguas")
        _raiz = comun.RAIZ
        comun.RAIZ = tempfile.mkdtemp()  # sin noche/autorizaciones.md en disco: se lee la copia simulada
        self.addCleanup(setattr, comun, "RAIZ", _raiz)
        self.red.paginas[RAW + "ivanjalda/YARVIS/main/noche/autorizaciones.md"] = (200, "1. **Algo** (2026-11-01)\n")
        comun.ahora = lambda: dt.datetime(2026, 11, 10, 12, 0, tzinfo=dt.timezone.utc)
        r = m.run({"seco": True})
        self.assertTrue(r["avisos"])
        self.assertFalse(self.memoria_existe("autorizaciones_antiguas"))

    def test_readmes_repos(self):
        m = motor("readmes_repos")
        self.repos("uno", "dos", "tres")
        self.red.paginas[API + "uno/readme"] = (200, {"size": 2000})
        self.red.paginas[API + "dos/readme"] = (404, "")
        self.red.paginas[API + "tres/readme"] = (200, {"size": 40})
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 2, r)
        self.assertEqual(len(r["avisos"]), 2)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        self.red.paginas[API + "dos/readme"] = (200, {"size": 900})
        self.assertTrue(any("Arreglado" in a for a in m.run({"seco": False})["avisos"]))
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_datos_frescos(self):
        m = motor("datos_frescos")
        self.repos("uno", "dos")
        for r in ("uno", "dos"):
            arbol = {"tree": [{"type": "blob", "path": p} for p in ["data/precios.json", "data/config.json", "index.html"]]}
            self.red.paginas[API + r + "/git/trees/HEAD?recursive=1"] = (200, arbol)
        self.red.paginas[API + "uno/commits?per_page=1&path=data/precios.json"] = commit(AHORA - dt.timedelta(hours=5))
        self.red.paginas[API + "dos/commits?per_page=1&path=data/precios.json"] = commit(AHORA - dt.timedelta(days=5))
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 1, r)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        self.red.paginas[API + "dos/commits?per_page=1&path=data/precios.json"] = commit(AHORA - dt.timedelta(hours=1))
        r3 = m.run({"seco": False})
        self.assertEqual(r3["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r3["avisos"]))
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_crecimiento_paginas(self):
        m = motor("crecimiento_paginas")

        def sitemap(n):
            return pag_sitemap(n)

        def pag_sitemap(n):
            return "<urlset>" + "".join(f"<url><loc>https://web.com/p{i}</loc></url>" for i in range(n)) + "</urlset>"
        self.red.paginas["https://web.com/sitemap.xml"] = (200, sitemap(10))
        r = m.run({"seco": False})
        self.assertEqual(r["avisos"], [], "sin 7 días de historial no hay resumen")
        comun.ahora = lambda: AHORA + dt.timedelta(days=8)
        self.red.paginas["https://web.com/sitemap.xml"] = (200, sitemap(25))
        r2 = m.run({"seco": False})
        self.assertEqual(r2["metrica"], 15)
        self.assertEqual(len(r2["avisos"]), 1)
        self.assertIn("+15", r2["avisos"][0])
        self.assertEqual(m.run({"seco": False})["avisos"], [], "una vez por semana")
        comun.ahora = lambda: AHORA + dt.timedelta(days=16)
        self.assertEqual(len(m.run({"seco": False})["avisos"]), 1, "la semana siguiente vuelve el resumen")
        self.red.caida = True
        self.assertFalse(m.run({"seco": False})["ok"])

    def test_crecimiento_seco(self):
        m = motor("crecimiento_paginas")
        self.red.paginas["https://web.com/sitemap.xml"] = (200, "<urlset><url><loc>https://web.com/a</loc></url></urlset>")
        m.run({"seco": True})
        self.assertFalse(self.memoria_existe("crecimiento_paginas"))


# ---------------------------------------------------------------- los 60 motores juntos
class TodosJuntos(unittest.TestCase):
    def test_sesenta_motores_sin_errores_ni_nombres_repetidos(self):
        motores, errores = ejecutar.cargar(CARPETA)
        self.assertEqual(errores, [])
        nombres = [mod.NOMBRE for mod in motores]
        self.assertEqual(len(nombres), len(set(nombres)))
        nuevos = {"conversaciones_activas", "ceo_motores", "agente_tiendas", "respaldo_ias", "autorizaciones_antiguas", "readmes_repos",
                  "fechas_caducadas", "precios_coherentes", "promesas_prohibidas", "avisos_obligatorios", "contacto_visible", "moneda_mercado",
                  "peso_imagenes", "scripts_rotos", "cabeceras_seguridad", "mixed_content", "404_personalizada", "canonical_coherente",
                  "datos_frescos", "crecimiento_paginas"}
        self.assertTrue(nuevos <= set(nombres))
        for mod in motores:
            if mod.NOMBRE in nuevos:
                self.assertTrue(mod.FUNCION and mod.METRICA and mod.CADA_HORAS > 0, mod.NOMBRE)


if __name__ == "__main__":
    unittest.main()