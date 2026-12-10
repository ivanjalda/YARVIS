"""Pruebas de la tanda 6d de motores (10 motores de seguridad, portada y datos) con red simulada.

Se ejecuta con: python3 pruebas/test_motores_tanda6d.py
No hace ninguna petición de verdad: todo pasa por una red falsa.
"""
import datetime as dt
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, util_negocio, util_t3, webs  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 10, 12, 0, tzinfo=dt.timezone.utc)
DOM = "web.com"
API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com/ivanjalda/"
NEG = {"nombre": "Web", "repo": "", "dominio": DOM}


def motor(nombre):
    spec = importlib.util.spec_from_file_location("t6d_" + nombre, os.path.join(CARPETA, "m_" + nombre + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Red:
    def __init__(self):
        self.paginas, self.caida, self.pedidas = {}, False, []

    def http_json(self, url, cabeceras=None, datos=None, metodo=None, espera=30):
        self.pedidas.append(url)
        if self.caida:
            return 0, "sin red"
        return self.paginas.get(url, (404, ""))

    def cabs(self, url, metodo="HEAD", espera=15, leer=0):
        return (0 if self.caida else 404), {}, 0


def pag(cuerpo="", cabeza=""):
    return f'<html lang="es"><head><title>Portada de prueba larga</title>{cabeza}</head><body>{cuerpo}</body></html>'


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp, self.raiz = tempfile.mkdtemp(), tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.addCleanup(shutil.rmtree, self.raiz, True)
        viejo = (comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios, util_negocio.repos)
        self.addCleanup(self._restaurar, viejo)
        comun.ESTADO, comun.RAIZ = self.tmp, self.raiz
        self.red = Red()
        comun.http_json = self.red.http_json
        util_t3.cabs = self.red.cabs
        comun.ahora = lambda: AHORA
        webs.negocios = lambda: [dict(NEG)]
        self.repos("alfa", "beta", dominios={"alfa": "alfa.com", "beta": "beta.com"})

    @staticmethod
    def _restaurar(v):
        (comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_t3.cabs, webs.negocios, util_negocio.repos) = v

    def repos(self, *nombres, dominios=None, privados=()):
        dominios = dominios or {}
        util_negocio.repos = lambda: [{"nombre": n.capitalize(), "repo": "ivanjalda/" + n, "dominio": dominios.get(n),
                                       "privado": n in privados} for n in nombres]

    def memoria(self, nombre):
        ruta = os.path.join(self.tmp, nombre + "_datos.json")
        if not os.path.exists(ruta):
            return None
        with open(ruta, encoding="utf-8") as f:
            return f.read()

    def contrato(self, m):
        self.assertTrue(m.NOMBRE and m.FUNCION and m.METRICA)
        self.assertEqual(m.CADA_HORAS, 24)
        self.assertTrue(callable(m.run))


# ======================================================================= webs
def poner_web(red, caso):
    red.paginas = {}
    for k, v in caso.items():
        red.paginas[f"https://{DOM}/{k}"] = (200, v)


MUCHOS_BLANK = "".join(f'<a href="https://otra{i}.com/" target="_blank">x</a>' for i in range(4))
MUCHOS_BLANK_OK = "".join(f'<a href="https://otra{i}.com/" target="_blank" rel="noopener noreferrer">x</a>' for i in range(4))
MUCHOS_HTTP = "".join(f'<a href="http://otra{i}.com/">x</a>' for i in range(3))
MUCHOS_HTTPS = "".join(f'<a href="https://otra{i}.com/">x</a>' for i in range(3))

# nombre: (malo, bueno)
CASOS = {
    "git_expuesto": (
        {"": pag(), ".git/HEAD": "ref: refs/heads/main\n"},
        {"": pag()}),
    "archivos_sensibles_web": (
        {"": pag(), ".env": "STRIPE_KEY=sk_test_x\nDB=1\n"},
        {"": pag(), ".env": pag("No encontrado")}),
    "enlaces_noopener": (
        {"": pag(MUCHOS_BLANK)},
        {"": pag(MUCHOS_BLANK_OK)}),
    "librerias_viejas": (
        {"": pag("", '<script src="https://code.jquery.com/jquery-1.12.4.min.js"></script>')},
        {"": pag("", '<script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>')}),
    "formularios_privacidad": (
        {"": pag('<form action="/x"><input type="email" name="e"><button>Enviar</button></form>')},
        {"": pag('<form action="/x"><input type="email" name="e"><a href="/privacidad">Privacidad</a><button>Enviar</button></form>')}),
    "enlaces_http": (
        {"": pag(MUCHOS_HTTP)},
        {"": pag(MUCHOS_HTTPS)}),
    "iframes_inseguros": (
        {"": pag('<iframe src="http://mapa.com/embed"></iframe>')},
        {"": pag('<iframe src="https://mapa.com/embed"></iframe>')}),
}


class CicloWeb(Base):
    def test_web_buena_sin_aviso(self):
        for nombre, (_, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                poner_web(self.red, bueno)
                m = motor(nombre)
                self.contrato(m)
                r = m.run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertEqual(r["metrica"], 0, r)
                self.assertEqual(r["avisos"], [], r)

    def test_web_mala_avisa_una_vez_y_luego_arreglado(self):
        for nombre, (malo, bueno) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                m = motor(nombre)
                poner_web(self.red, malo)
                r = m.run({"seco": False})
                self.assertTrue(r["ok"], r)
                self.assertGreaterEqual(r["metrica"], 1, r)
                self.assertTrue(r["avisos"], "debe avisar de lo nuevo")
                self.assertIn(DOM, r["detalle"])
                self.assertLessEqual(len(r["detalle"]), 400)
                self.assertEqual(m.run({"seco": False})["avisos"], [], "no debe repetir")
                poner_web(self.red, bueno)
                r3 = m.run({"seco": False})
                self.assertEqual(r3["metrica"], 0)
                self.assertTrue(any("Arreglado" in a for a in r3["avisos"]), r3)
                self.assertEqual(m.run({"seco": False})["avisos"], [])

    def test_red_caida_no_toca_memoria(self):
        for nombre, (malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                m = motor(nombre)
                poner_web(self.red, malo)
                m.run({"seco": False})
                antes = self.memoria(nombre)
                self.red.caida = True
                r = m.run({"seco": False})
                self.assertFalse(r["ok"])
                self.assertEqual(r["avisos"], [])
                self.assertLessEqual(len(r["detalle"]), 400)
                self.assertEqual(self.memoria(nombre), antes)

    def test_modo_seco_no_guarda(self):
        for nombre, (malo, _) in CASOS.items():
            with self.subTest(motor=nombre):
                self.setUp()
                poner_web(self.red, malo)
                r = motor(nombre).run({"seco": True})
                self.assertTrue(r["avisos"])
                self.assertIsNone(self.memoria(nombre))

    def test_urgente_y_sin_claves_en_avisos(self):
        poner_web(self.red, {"": pag(), ".git/config": "[core]\n\trepositoryformatversion = 0\n"})
        r = motor("git_expuesto").run({"seco": True})
        self.assertIn("Urgente", " ".join(r["avisos"]))


class ReglasWeb(Base):
    def test_git_reglas(self):
        a = motor("git_expuesto").analizar
        poner_web(self.red, {"": pag(), ".git/HEAD": pag("404 ref: x")})  # 404 propia con 200
        self.assertEqual(a(NEG, pag()), {})
        poner_web(self.red, {"": pag(), ".git/HEAD": "hola mundo"})
        self.assertEqual(a(NEG, pag()), {})
        poner_web(self.red, {"": pag(), ".git/HEAD": "ref: refs/heads/main"})
        self.assertEqual(list(a(NEG, pag())), ["git_head"])
        poner_web(self.red, {"": pag(), ".git/HEAD": "a" * 40 + "\n", ".git/config": "[core]\n\tbare = false"})
        self.assertEqual(sorted(a(NEG, pag())), ["git_config", "git_head"])
        self.red.paginas[f"https://{DOM}/.git/HEAD"] = (403, "ref: refs/heads/main")
        self.assertEqual(list(a(NEG, pag())), ["git_config"])

    def test_sensibles_reglas(self):
        a = motor("archivos_sensibles_web").analizar
        poner_web(self.red, {"": pag(), ".env": "esto no tiene claves"})
        self.assertEqual(a(NEG, pag()), {})
        poner_web(self.red, {"": pag(), ".env": "API_KEY=abc"})
        self.assertEqual(list(a(NEG, pag())), ["env"])
        # los demás archivos: contenido que no es HTML
        poner_web(self.red, {"": pag(), "config.json": {"tema": "claro", "idioma": "es"}})  # público, sin secretos
        self.assertEqual(a(NEG, pag()), {})
        poner_web(self.red, {"": pag(), "config.json": {"password": ""}, "secrets.json": {"token": None}})
        self.assertEqual(a(NEG, pag()), {})
        poner_web(self.red, {"": pag(), "config.json": {"api_key": "abc123"}, "secrets.json": pag("no existe"),
                             "backup.zip": "PK\x03\x04datos", ".DS_Store": ""})
        self.assertEqual(sorted(a(NEG, pag())), ["backup_zip", "config_json"])
        poner_web(self.red, {"": pag(), "config.json": "{\"a\": 1}", "secrets.json": pag("no existe"),
                             "backup.zip": "PK\x03\x04datos", ".DS_Store": ""})
        self.assertEqual(sorted(a(NEG, pag())), ["backup_zip"])
        self.red.paginas[f"https://{DOM}/secrets.json"] = (200, {"client_secret": "valor"})  # el servidor lo devuelve ya leído
        self.assertIn("secrets_json", a(NEG, pag()))
        # una web que contesta 200 con el mismo texto a todo no cuenta
        poner_web(self.red, {"": pag(), "config.json": "Not found", "yarvis-control-no-existe-x9.txt": "Not found"})
        self.assertEqual(a(NEG, pag()), {})
        # con 404 o 403 no hay nada
        self.red.paginas = {f"https://{DOM}/.env": (403, "API_KEY=abc")}
        self.assertEqual(a(NEG, pag()), {})

    def test_noopener_reglas(self):
        a = motor("enlaces_noopener").analizar
        tres = "".join(f'<a href="https://o{i}.com/" target="_blank">x</a>' for i in range(3))
        self.assertEqual(a(NEG, pag(tres)), {})  # justo 3: vale
        self.assertTrue(a(NEG, pag(tres + '<a href="https://o9.com/" target="_BLANK">x</a>')))
        mezcla = tres + '<a href="https://web.com/x" target="_blank">i</a><a href="/y" target="_blank">i</a>'
        self.assertEqual(a(NEG, pag(mezcla + '<a href="https://o7.com/" target="_blank" rel="noreferrer">x</a>')), {})
        self.assertEqual(a(NEG, pag(MUCHOS_BLANK, "<!-- ")), a(NEG, pag(MUCHOS_BLANK)))
        self.assertEqual(a(NEG, pag("<!--" + MUCHOS_BLANK + "-->")), {})
        # un script que pone la protección: no se marca
        self.assertEqual(a(NEG, pag(MUCHOS_BLANK + "<script>document.querySelectorAll('a').forEach(a=>a.rel='noopener')</script>")), {})
        # script propio que no carga: ante la duda no se marca
        self.assertEqual(a(NEG, pag(MUCHOS_BLANK + '<script src="/roto.js"></script>')), {})

    def test_librerias_reglas(self):
        v = motor("librerias_viejas").versiones
        self.assertEqual(v(pag("", '<script src="/js/jquery-3.4.1.slim.min.js"></script>')), ({(3, 4)}, set()))
        self.assertEqual(v(pag("", '<script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/2.2.4/jquery.min.js"></script>'))[0], {(2, 2)})
        self.assertEqual(v(pag("", '<script src="https://cdn.jsdelivr.net/npm/jquery@3.6.0/dist/jquery.min.js"></script>'))[0], {(3, 6)})
        self.assertEqual(v(pag("", '<script src="/jquery.min.js?ver=1.2"></script>')), (set(), set()))  # sin versión clara
        self.assertEqual(v(pag("", '<script src="/js/jquery-ui-1.12.1.min.js"></script><script src="/js/jquery.validate.min.js"></script>')), (set(), set()))
        self.assertEqual(v(pag("", '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.5.0/font/bootstrap-icons.css">')), (set(), set()))
        self.assertEqual(v(pag("", "<!-- <script src='jquery-1.7.js'></script> -->")), (set(), set()))
        self.assertEqual(v(pag("<script>s.src='https://code.jquery.com/jquery-1.12.4.min.js'</script>"))[0], {(1, 12)})
        a = motor("librerias_viejas").analizar
        css = lambda ver: pag("", f'<link rel="stylesheet" href="https://stackpath.bootstrapcdn.com/bootstrap/{ver}/css/bootstrap.min.css">')  # noqa: E731
        self.assertEqual(list(a(NEG, css("4.5.2"))), ["bootstrap"])
        self.assertEqual(a(NEG, css("4.6.0")), {})
        self.assertEqual(a(NEG, css("5.3.0")), {})
        self.assertEqual(list(a(NEG, pag("", '<script src="/js/jquery-3.4.1.min.js"></script>'))), ["jquery"])
        self.assertEqual(a(NEG, pag("", '<script src="/jquery-3.5.0.min.js"></script>')), {})
        # dos versiones a la vez (noConflict): ante la duda no se marca
        self.assertEqual(a(NEG, pag("", '<script src="/jquery-1.12.4.min.js"></script><script src="/jquery-3.6.0.min.js"></script>')), {})
        self.assertEqual(list(a(NEG, pag("", '<script src="/bootstrap-3.3.7.min.js"></script>'))), ["bootstrap"])

    def test_formularios_reglas(self):
        a = motor("formularios_privacidad").analizar
        f = lambda dentro: pag(f"<form>{dentro}</form>")  # noqa: E731
        self.assertEqual(a(NEG, f('<input type="text" name="q">')), {})  # sin correo
        self.assertTrue(a(NEG, f('<input type="email">')))
        self.assertTrue(a(NEG, f('<input type="text" name="correo_electronico">')))
        self.assertTrue(a(NEG, f('<input type="text" placeholder="Tu e-mail">')))
        self.assertEqual(a(NEG, f('<input type="email"><input type="password">')), {})  # acceso, no suscripción
        self.assertEqual(a(NEG, f('<input type="hidden" name="email_oculto">')), {})
        self.assertEqual(a(NEG, f('<input type="email"><label>Acepto la política de privacidad</label>')), {})
        self.assertEqual(a(NEG, f('<input type="email"><a href="/privacy">Privacy</a>')), {})
        self.assertEqual(a(NEG, pag('<form><input type="email"></form><p>Lee la Política de privacidad</p>')), {})  # justo debajo
        self.assertEqual(a(NEG, pag('<form><input type="email"></form>' + "<p>x</p>" * 200 + '<footer><a href="/privacidad">P</a></footer>')) != {}, True)
        # formularios que solo existen dentro de un script no cuentan
        self.assertEqual(a(NEG, pag("<script>d.innerHTML='<form><input type=\"email\"></form>'</script>")), {})
        # un script que añade el texto de privacidad: no se marca
        self.assertEqual(a(NEG, pag('<form><input type="email"></form><script>f.innerHTML+="<a>Privacidad</a>"</script>')), {})
        self.assertEqual(a(NEG, pag('<form><input type="email"></form><script src="/roto.js"></script>')), {})
        self.assertEqual(a(NEG, pag("<!-- <form><input type='email'></form> -->")), {})

    def test_http_reglas(self):
        a = motor("enlaces_http").analizar
        dos = '<a href="http://a.com/">a</a><a href="http://b.com/">b</a>'
        self.assertEqual(a(NEG, pag(dos)), {})  # justo 2
        self.assertTrue(a(NEG, pag(dos + '<a href="HTTP://c.com/">c</a>')))
        self.assertEqual(a(NEG, pag(dos + '<a href="http://web.com/x">propio</a><a href="http://www.web.com/y">propio</a>')), {})
        self.assertEqual(a(NEG, pag(dos + '<a href="http://localhost:3000/">l</a><a href="/rel">r</a><a href="https://z.com">s</a>')), {})
        self.assertEqual(a(NEG, pag(dos + '<a href="http://a.com/">repetido</a>')), {})  # no cuenta repetidos
        self.assertEqual(a(NEG, pag(dos + "<!-- <a href='http://c.com/'>c</a> -->")), {})
        self.assertEqual(a(NEG, pag(dos, '<script>var x="<a href=\'http://c.com/\'>c</a>"</script>')), {})

    def test_iframes_reglas(self):
        a = motor("iframes_inseguros").analizar
        self.assertEqual(a(NEG, pag('<iframe src="https://a.com/x"></iframe><iframe src="//b.com/x"></iframe><iframe></iframe>')), {})
        self.assertEqual(a(NEG, pag("<iframe src='/local'></iframe>")), {})
        self.assertEqual(list(a(NEG, pag('<iframe src="HTTP://Mapa.com/e"></iframe>'))), ["iframe:mapa.com"])
        r = a(NEG, pag('<iframe src="http://a.com/1"></iframe><iframe src="http://a.com/2"></iframe><iframe src="http://b.com/"></iframe>'))
        self.assertEqual(sorted(r), ["iframe:a.com", "iframe:b.com"])
        self.assertEqual(a(NEG, pag("<!-- <iframe src='http://a.com/'></iframe> -->")), {})
        self.assertEqual(list(a(NEG, pag("<script>document.write('<iframe src=\"http://video.com/v\"></iframe>')</script>"))), ["iframe:video.com"])
        self.assertEqual(a(NEG, pag("<script>x='<iframe src=\"http://' + host + '\">'</script>")), {})


# ======================================================================= repos
def entradas(*nombres, tam=100):
    return [{"name": n, "type": "file", "size": tam, "path": "data/" + n} for n in nombres]


class Repos(Base):
    def data(self, repo, archivos, contenidos):
        """archivos: nombres en data/; contenidos: {nombre: cuerpo tal como lo daría http_json}."""
        self.red.paginas[f"{API}/repos/ivanjalda/{repo}/contents/data"] = (200, entradas(*archivos))
        for n, c in contenidos.items():
            self.red.paginas[f"{RAW}{repo}/main/data/{n}"] = (200, c)

    def sin_data(self, repo):
        self.red.paginas[f"{API}/repos/ivanjalda/{repo}/contents/data"] = (404, {"message": "Not Found"})

    def ciclo(self, nombre, bueno, malo, texto):
        m = motor(nombre)
        self.contrato(m)
        bueno()
        r = m.run({"seco": False})  # primera pasada: línea base
        self.assertTrue(r["ok"], r)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))
        malo()
        r = m.run({"seco": False})
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1, r)
        self.assertIn(texto, r["avisos"][0])
        self.assertIn(texto, r["detalle"])
        self.assertIn("alfa", r["detalle"])
        self.assertLessEqual(len(r["detalle"]), 400)
        self.assertEqual(m.run({"seco": False})["avisos"], [], "no debe repetir")
        bueno()
        r = m.run({"seco": False})
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a and "alfa" in a.lower() for a in r["avisos"]), r)
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        return m

    # ---- json_invalidos
    def test_json_invalidos_ciclo(self):
        self.sin_data("beta")
        ok = lambda: self.data("alfa", ["a.json", "b.json"], {"a.json": {"x": 1}, "b.json": []})  # noqa: E731
        mal = lambda: self.data("alfa", ["a.json", "b.json"], {"a.json": "{no es json,", "b.json": []})  # noqa: E731
        self.ciclo("json_invalidos", ok, mal, "data/a.json")

    def test_json_invalidos_reglas(self):
        c = motor("json_invalidos").comprobar_texto
        self.assertIsNone(c("data/a.json", '{"a": 1}'))
        self.assertIsNone(c("data/a.json", "[]"))
        self.assertIsNone(c("data/a.json", ""))  # vacío no es inválido (lo mira datos_vacios)
        self.assertIsNone(c("data/a.json", "﻿[1, 2]"))
        self.assertIsNone(c("data/a.json", "null"))
        self.assertTrue(c("data/a.json", "{'a': 1}"))
        self.assertTrue(c("data/a.json", '{"a": 1,}'))

    def test_json_invalidos_limite_y_no_json(self):
        self.repos("alfa")
        nombres = [f"f{i:02d}.json" for i in range(20)] + ["leeme.txt"]
        self.red.paginas[f"{API}/repos/ivanjalda/alfa/contents/data"] = (200, entradas(*nombres) + [{"name": "sub", "type": "dir"}])
        for n in nombres:
            self.red.paginas[f"{RAW}alfa/main/data/{n}"] = (200, {"ok": 1})
        motor("json_invalidos").run({"seco": True})
        leidos = [u for u in self.red.pedidas if u.startswith(RAW)]
        self.assertEqual(len(leidos), 15)
        self.assertFalse(any("leeme" in u or "sub" in u for u in leidos))

    def test_json_archivo_enorme_no_se_lee(self):
        self.repos("alfa")
        self.red.paginas[f"{API}/repos/ivanjalda/alfa/contents/data"] = (200, entradas("grande.json", tam=5000000))
        r = motor("json_invalidos").run({"seco": True})
        self.assertTrue(r["ok"])
        self.assertFalse([u for u in self.red.pedidas if u.startswith(RAW)])

    def test_json_sin_data_ok_cero(self):
        self.sin_data("alfa")
        self.sin_data("beta")
        for nombre in ("json_invalidos", "datos_vacios"):
            r = motor(nombre).run({"seco": False})
            self.assertTrue(r["ok"], r)
            self.assertEqual((r["metrica"], r["avisos"]), (0, []))

    def test_json_red_caida_no_toca_memoria(self):
        self.sin_data("alfa")
        self.sin_data("beta")
        for nombre in ("json_invalidos", "datos_vacios", "negocio_json_coherente"):
            with self.subTest(motor=nombre):
                m = motor(nombre)
                m.run({"seco": False})
                antes = self.memoria(nombre)
                self.red.caida = True
                r = m.run({"seco": False})
                self.red.caida = False
                self.assertFalse(r["ok"], r)
                self.assertEqual(r["avisos"], [])
                self.assertLessEqual(len(r["detalle"]), 400)
                self.assertEqual(self.memoria(nombre), antes)

    def test_json_archivos_sin_leer_no_cuentan(self):
        # el listado funciona pero ningún archivo se puede leer: no se cambia nada
        self.repos("alfa")
        self.red.paginas[f"{API}/repos/ivanjalda/alfa/contents/data"] = (200, entradas("a.json"))
        r = motor("json_invalidos").run({"seco": False, "repo": "ivanjalda/alfa"})
        self.assertFalse(r["ok"])
        self.assertIsNone(self.memoria("json_invalidos"))

    def test_json_privado_sin_permiso_no_cuenta(self):
        self.repos("alfa", privados=("alfa",))
        self.red.paginas[f"{API}/repos/ivanjalda/alfa/contents/data"] = (404, {})
        self.assertFalse(motor("json_invalidos").run({"seco": False, "repo": "ivanjalda/alfa"})["ok"])

    def test_json_modo_seco_no_guarda(self):
        self.sin_data("beta")
        self.data("alfa", ["a.json"], {"a.json": {"x": 1}})
        motor("json_invalidos").run({"seco": False})
        self.data("alfa", ["a.json"], {"a.json": "roto{"})
        antes = self.memoria("json_invalidos")
        r = motor("json_invalidos").run({"seco": True})
        self.assertEqual(len(r["avisos"]), 1)
        self.assertEqual(self.memoria("json_invalidos"), antes)

    # ---- datos_vacios
    def test_datos_vacios_ciclo(self):
        self.sin_data("beta")
        ok = lambda: self.data("alfa", ["a.json", "b.json"], {"a.json": {"x": 1}, "b.json": [1, 2]})  # noqa: E731
        mal = lambda: self.data("alfa", ["a.json", "b.json"], {"a.json": {"x": 1}, "b.json": []})  # noqa: E731
        self.ciclo("datos_vacios", ok, mal, "data/b.json")

    def test_datos_vacios_reglas(self):
        c = motor("datos_vacios").comprobar_texto
        for vacio in ("", "  \n", "[]", "{}", "[ ]", "{ }", "0", "[\n]"):
            self.assertTrue(c("data/a.json", vacio), repr(vacio))
        for lleno in ('{"a": 1}', "[1]", '{"items": []}', "null", '"abc"', "[0]"):
            self.assertIsNone(c("data/a.json", lleno), repr(lleno))

    def test_datos_vacios_solo_nuevos(self):
        self.sin_data("beta")
        m = motor("datos_vacios")
        self.data("alfa", ["a.json"], {"a.json": []})  # ya estaba vacío al empezar: línea base
        r = m.run({"seco": False})
        self.assertEqual((r["metrica"], r["avisos"]), (1, []))
        self.assertEqual(m.run({"seco": False})["avisos"], [])
        self.data("alfa", ["a.json", "nuevo.json"], {"a.json": [], "nuevo.json": {}})
        r = m.run({"seco": False})
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("data/nuevo.json", r["avisos"][0])
        self.assertNotIn("data/a.json", r["avisos"][0])

    def test_datos_vacios_no_incluye_yarvis_y_json_si(self):
        self.repos("alfa")
        self.sin_data("alfa")
        motor("datos_vacios").run({"seco": True})
        self.assertFalse([u for u in self.red.pedidas if "YARVIS" in u])
        motor("json_invalidos").run({"seco": True})
        self.assertTrue([u for u in self.red.pedidas if "YARVIS" in u])

    # ---- negocio_json_coherente
    def negocio(self, repo, datos, ruta="negocio.json"):
        self.red.paginas[f"{API}/repos/ivanjalda/{repo}"] = (200, {"name": repo})
        self.red.paginas[f"{RAW}{repo}/main/{ruta}"] = (200, datos)

    def test_negocio_json_ciclo(self):
        ok = lambda: self.negocio("alfa", {"dominio": "https://www.ALFA.com/", "nombre": "alfa"})  # noqa: E731
        mal = lambda: self.negocio("alfa", {"dominio": "otra.com", "nombre": "alfa"})  # noqa: E731
        self.negocio("beta", {"dominio": "beta.com", "nombre": "Beta"})
        self.ciclo("negocio_json_coherente", ok, mal, "otra.com")

    def test_negocio_json_nombre_distinto(self):
        self.negocio("beta", {"dominio": "beta.com", "nombre": "Beta"})
        self.negocio("alfa", {"dominio": "alfa.com", "nombre": "Alfa"})
        m = motor("negocio_json_coherente")
        m.run({"seco": False})
        self.negocio("alfa", {"dominio": "alfa.com", "nombre": "Zeta"})
        r = m.run({"seco": False})
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Zeta", r["avisos"][0])

    def test_negocio_json_reglas(self):
        d = motor("negocio_json_coherente").diferencias
        n = {"nombre": "DAZ Premium Fit", "repo": "ivanjalda/x", "dominio": "dazpremiumfit.com"}
        self.assertEqual(d(n, {"dominio": "dazpremiumfit.com", "nombre": "DAZ Premium Fit"}), {})
        self.assertEqual(d(n, {"domain": "http://WWW.dazpremiumfit.com/tienda", "name": "daz-premium-fit"}), {})
        self.assertEqual(d(n, {"negocio": {"dominio": "dazpremiumfit.com", "nombre": "Daz Premium Fit & Co"}}), {})  # contiene
        self.assertEqual(sorted(d(n, {"dominio": "otra.com", "nombre": "Otro"})), ["dominio", "nombre"])
        self.assertEqual(d(n, {"url": "https://otra.com", "descripcion": "x"}), {})  # sin claves claras: no se marca
        self.assertEqual(d(n, {"nombre": ""}), {})
        self.assertEqual(d(n, {"dominio": 5, "nombre": ["x"]}), {})
        self.assertEqual(d(n, ["no", "es", "dict"]), {})
        sin_web = {"nombre": "CEO", "repo": "ivanjalda/CEO-Community16", "dominio": None}
        self.assertEqual(d(sin_web, {"dominio": "loquesea.com", "nombre": "CEO"}), {})  # sin dominio oficial no se compara
        self.assertEqual(sorted(d(sin_web, {"nombre": "Otro"})), ["nombre"])
        self.assertEqual(d({"nombre": "Ya", "repo": "r", "dominio": "ya.com"}, {"nombre": "Yb"}).keys(), {"nombre"})  # cortos: exactos

    def test_negocio_json_ruta_yarvis_y_sin_archivo(self):
        self.repos("alfa", "beta", dominios={"alfa": "alfa.com"})
        self.negocio("alfa", {"dominio": "alfa.com", "nombre": "Alfa"}, ruta="yarvis/negocio.json")
        self.red.paginas[f"{API}/repos/ivanjalda/beta"] = (200, {"name": "beta"})  # sin negocio.json
        m = motor("negocio_json_coherente")
        r = m.run({"seco": False})
        self.assertTrue(r["ok"])
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))
        self.assertTrue([u for u in self.red.pedidas if u.endswith("yarvis/negocio.json")])

    def test_negocio_json_repo_sin_leer_no_cuenta(self):
        self.repos("alfa", "beta")
        self.negocio("alfa", {"nombre": "Alfa"})
        # beta no responde (ni archivo ni repo): no se marca nada y alfa sí se lee
        r = motor("negocio_json_coherente").run({"seco": True})
        self.assertTrue(r["ok"])
        self.assertIn("sin leer: beta", r["detalle"])

    def test_negocio_json_texto_no_json(self):
        self.repos("alfa")
        self.negocio("alfa", "esto no es json")
        r = motor("negocio_json_coherente").run({"seco": False})
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)


class Carga(unittest.TestCase):
    def test_ejecutar_carga_todos(self):
        from motores import ejecutar
        mods, errores = ejecutar.cargar(CARPETA)
        self.assertEqual(errores, [])
        nombres = {m.NOMBRE for m in mods}
        nuevos = set(CASOS) | {"json_invalidos", "datos_vacios", "negocio_json_coherente"}
        self.assertEqual(len(nuevos), 10)
        self.assertTrue(nuevos <= nombres)
        self.assertEqual(len(mods), len(nombres))
        for m in mods:
            if m.NOMBRE in nuevos:
                self.assertTrue(os.path.exists(os.path.join(CARPETA, "m_" + m.NOMBRE + ".py")))

    def test_ningun_archivo_toca_red_directa(self):
        for n in os.listdir(CARPETA):
            if n.startswith("m_") or n == "util_t6d.py":
                with open(os.path.join(CARPETA, n), encoding="utf-8") as f:
                    t = f.read()
                if n[2:-3] in ("git_expuesto", "archivos_sensibles_web", "enlaces_noopener", "librerias_viejas",
                               "formularios_privacidad", "enlaces_http", "iframes_inseguros", "json_invalidos",
                               "datos_vacios", "negocio_json_coherente") or n == "util_t6d.py":
                    self.assertNotIn("urllib", t, n)
                    self.assertNotIn("getUpdates", t, n)


if __name__ == "__main__":
    unittest.main(verbosity=1)
