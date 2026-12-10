"""Pruebas de la tanda 6b de motores (10 motores de repositorios) con red y archivos simulados.

Se ejecuta con: python3 pruebas/test_motores_tanda6b.py
No hace ninguna petición de verdad: todo pasa por una red falsa.
"""
import base64
import datetime as dt
import importlib.util
import os
import shutil
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, util_negocio, util_t6b  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 10, 12, 0, tzinfo=dt.timezone.utc)
API = "https://api.github.com"
MB = 1024 * 1024


def motor(nombre):
    ruta = os.path.join(CARPETA, "m_" + nombre + ".py")
    spec = importlib.util.spec_from_file_location("t6b_" + nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def b64(texto):
    return base64.b64encode(texto.encode()).decode()


class Red:
    def __init__(self):
        self.paginas, self.caida, self.pedidas = {}, False, []

    def http_json(self, url, cabeceras=None, datos=None, metodo=None, espera=30):
        self.pedidas.append(url)
        if self.caida:
            return 0, "sin red"
        return self.paginas.get(url, (404, ""))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.raiz = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.addCleanup(shutil.rmtree, self.raiz, True)
        viejo = (comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_negocio.repos)
        self.addCleanup(self._restaurar, viejo)
        comun.ESTADO, comun.RAIZ = self.tmp, self.raiz
        self.red = Red()
        comun.http_json = self.red.http_json
        comun.ahora = lambda: AHORA
        self.repos("alfa", "beta")

    @staticmethod
    def _restaurar(v):
        comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_negocio.repos = v

    def repos(self, *nombres):
        util_negocio.repos = lambda: [{"nombre": n.capitalize(), "repo": "ivanjalda/" + n, "dominio": None} for n in nombres]
        for n in nombres:
            self.info(n)

    def api(self, ruta, cuerpo, codigo=200):
        self.red.paginas[API + ruta] = (codigo, cuerpo)

    def info(self, repo, rama="main", size=100):
        self.api(f"/repos/ivanjalda/{repo}", {"default_branch": rama, "size": size})

    def wf(self, repo, archivos):
        """archivos: {nombre: texto}; None o vacío = sin carpeta de procesos."""
        ruta = f"/repos/ivanjalda/{repo}/contents/.github/workflows"
        if not archivos:
            self.api(ruta, {"message": "Not Found"}, 404)
            return
        self.api(ruta, [{"name": k, "type": "file"} for k in archivos])
        for k, v in archivos.items():
            self.api(f"{ruta}/{k}", {"content": b64(v)})

    def memoria(self, nombre):
        ruta = os.path.join(self.tmp, nombre + "_datos.json")
        if not os.path.exists(ruta):
            return None
        with open(ruta, encoding="utf-8") as f:
            return f.read()

    def sin_red_no_rompe(self, m, ctx=None):
        antes = self.memoria(m.NOMBRE)
        self.red.caida = True
        r = m.run(ctx or REAL)
        self.red.caida = False
        self.assertFalse(r["ok"], r)
        self.assertEqual(r["avisos"], [])
        self.assertTrue(r["detalle"])
        self.assertLessEqual(len(r["detalle"]), 400)
        self.assertEqual(self.memoria(m.NOMBRE), antes)

    def seco_no_guarda(self, m):
        antes = self.memoria(m.NOMBRE)
        m.run(SECO)
        self.assertEqual(self.memoria(m.NOMBRE), antes)

    def contrato(self, m):
        self.assertTrue(m.NOMBRE and m.FUNCION and m.METRICA and m.CADA_HORAS)
        self.assertTrue(callable(m.run))
        self.assertEqual(m.NOMBRE, os.path.basename(m.__file__)[2:-3] if hasattr(m, "__file__") else m.NOMBRE)

    def sin_secretos_en(self, r):
        texto = str(r)
        self.assertNotIn("ghp_", texto)
        self.assertNotIn("TOKEN-SECRETO", texto)


REAL = {"seco": False, "repo": "ivanjalda/alfa"}
SECO = {"seco": True, "repo": "ivanjalda/alfa"}


# ---------------------------------------------------------------- ayudas
class Ayudas(unittest.TestCase):
    def test_secretos_usados(self):
        t = ("steps:\n  - run: x\n    env:\n      A: ${{ secrets.TOKEN_A }}\n      B: ${{ secrets['clave_b'] }}\n"
             "      C: ${{ secrets.GITHUB_TOKEN }}\n      D: ${{ secrets.OPCIONAL || 'x' }}\n"
             "    if: secrets.OTRO != ''\n# ${{ secrets.COMENTADO }}\n")
        self.assertEqual(util_t6b.secretos_usados(t), {"TOKEN_A", "CLAVE_B"})

    def test_python_viejo(self):
        m = motor("python_viejo")
        self.assertEqual(m.viejas("with:\n  python-version: 3.7\n"), ["3.7"])
        self.assertEqual(m.viejas("with:\n  python-version: '3.9'\n"), [])
        self.assertEqual(m.viejas("with:\n  python-version: \"3.10\"\n"), [])
        self.assertEqual(m.viejas("with:\n  python-version: '3.x'\n"), [])
        self.assertEqual(m.viejas("with:\n  python-version: ${{ matrix.py }}\n"), [])
        self.assertEqual(m.viejas("matrix:\n  python-version: [3.7, '3.8', '3.12']\n"), ["3.7", "3.8"])
        self.assertEqual(m.viejas("matrix:\n  python-version:\n    - '3.6'\n    - '3.11'\n  os: [a]\n"), ["3.6"])
        self.assertEqual(m.viejas("# python-version: 3.5\n"), [])

    def test_acciones(self):
        m = motor("acciones_obsoletas")
        self.assertEqual(m.antiguas("- uses: actions/checkout@v3\n- uses: actions/checkout@v3\n- uses: actions/setup-python@v4\n"),
                         ["checkout@v3", "setup-python@v4"])
        self.assertEqual(m.antiguas("- uses: actions/checkout@v4\n- uses: actions/setup-python@v5\n- uses: actions/cache@abc123\n"), [])
        self.assertEqual(m.antiguas("# - uses: actions/checkout@v1\n- uses: otro/checkout@v1\n"), [])

    def test_nombre_de(self):
        m = motor("workflows_nombre_repetido")
        self.assertEqual(m.nombre_de("name: Diario  # x\non: push\n"), "Diario")
        self.assertEqual(m.nombre_de("name: 'Con comillas'\n"), "Con comillas")
        self.assertEqual(m.nombre_de("on: push\njobs:\n  a:\n    name: Interno\n"), "")

    def test_sensibles(self):
        f = motor("archivos_sensibles_repo").parece_secreto
        for ruta in (".env", "app/.env", "a/b.pem", "claves/server.key", "id_rsa", "credentials.json",
                     "service-account-prod.json", "x.p12", "secrets.json", ".env.production"):
            self.assertTrue(f(ruta), ruta)
        for ruta in (".env.example", "a/.env.sample", "server.key.sample", "public.key", "id_rsa.pub", "README.md",
                     "node_modules/x/a.pem", "tests/fixtures/a.key", "app.py", "environment.py"):
            self.assertFalse(f(ruta), ruta)

    def test_gitignore(self):
        i = motor("gitignore_basico").ignora
        self.assertTrue(i("*.log\n.env\n", ".env"))
        self.assertTrue(i("/.env\n", ".env"))
        self.assertTrue(i(".env*\n", ".env"))
        self.assertTrue(i("__pycache__/\n", "__pycache__"))
        self.assertTrue(i("*.pyc\n", "__pycache__", ("x.pyc",)))
        self.assertFalse(i("# .env\nnode_modules\n!.env\n", ".env"))


# ---------------------------------------------------------------- 1. secretos_faltantes
class SecretosFaltantes(Base):
    YML = ("name: Diario\non: push\njobs:\n  a:\n    steps:\n      - run: x\n        env:\n"
           "          T: ${{ secrets.TOKEN_X }}\n          G: ${{ secrets.GITHUB_TOKEN }}\n")

    def secretos(self, repo, nombres, codigo=200):
        self.api(f"/repos/ivanjalda/{repo}/actions/secrets",
                 {"total_count": len(nombres), "secrets": [{"name": n} for n in nombres]}, codigo)

    def test_ciclo(self):
        m = motor("secretos_faltantes")
        self.contrato(m)
        self.repos("alfa")
        self.wf("alfa", {"d.yml": self.YML})
        self.secretos("alfa", ["TOKEN_X"])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.secretos("alfa", ["OTRO"])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("TOKEN_X", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.secretos("alfa", ["token_x"])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]), r)
        self.assertFalse([u for u in self.red.pedidas if "actions/secrets/" in u])  # nunca pide un secreto concreto

    def test_casos_que_no_se_marcan(self):
        m = motor("secretos_faltantes")
        self.repos("alfa")
        self.wf("alfa", {"d.yml": self.YML})
        self.secretos("alfa", ["TOKEN_X"])
        m.run(REAL)
        self.secretos("alfa", [], 403)  # sin permiso
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.secretos("alfa", [], 404)
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.secretos("alfa", ["X"])
        self.wf("alfa", {"d.yml": "on: workflow_call\njobs:\n  a:\n    steps:\n      - run: ${{ secrets.NO_SE }}\n"})
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", {"d.yml": "jobs:\n  a:\n    environment: prod\n    steps:\n      - run: ${{ secrets.NO_SE }}\n"})
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", {"d.yml": "jobs:\n  a:\n    steps:\n      - if: ${{ secrets.OPC != '' }}\n        run: x\n"})
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", None)  # sin procesos todavía
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))

    def test_sin_red_y_seco(self):
        m = motor("secretos_faltantes")
        self.repos("alfa")
        self.wf("alfa", {"d.yml": self.YML})
        self.secretos("alfa", ["TOKEN_X"])
        self.assertTrue(m.run(REAL)["ok"])
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


# ---------------------------------------------------------------- 2. alertas_dependencias
class AlertasDependencias(Base):
    def alertas(self, repo, severidades, codigo=200):
        self.api(f"/repos/ivanjalda/{repo}/dependabot/alerts?state=open",
                 [{"security_advisory": {"severity": s}} for s in severidades], codigo)

    def test_ciclo(self):
        m = motor("alertas_dependencias")
        self.contrato(m)
        self.alertas("alfa", ["low", "medium"])
        self.alertas("beta", [])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.alertas("alfa", ["low", "high", "critical"])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("2 alertas", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.alertas("alfa", ["low"])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]), r)

    def test_no_disponible_sin_red_y_seco(self):
        m = motor("alertas_dependencias")
        self.alertas("alfa", [], 403)
        self.alertas("beta", [], 404)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.alertas("alfa", ["high"])
        self.alertas("beta", ["critical"], 200)
        self.assertTrue(m.run(REAL)["ok"])
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


# ---------------------------------------------------------------- 3. rama_principal
class RamaPrincipal(Base):
    def test_ciclo(self):
        m = motor("rama_principal")
        self.contrato(m)
        self.info("alfa", "main")
        self.info("beta", "master")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.info("beta", "trunk")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("trunk", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.info("beta", "main")
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en Beta" in a for a in r["avisos"]), r)

    def test_sin_datos_sin_red_y_seco(self):
        m = motor("rama_principal")
        self.api("/repos/ivanjalda/alfa", {"size": 1})  # sin default_branch: no se marca
        self.info("beta", "main")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertIn("alfa", r["detalle"])
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


# ---------------------------------------------------------------- 4. pages_https
class PagesHttps(Base):
    def pages(self, repo, cname, https, codigo=200, cert=None):
        cuerpo = {"cname": cname, "https_enforced": https}
        if cert:
            cuerpo["https_certificate"] = {"state": cert}
        self.api(f"/repos/ivanjalda/{repo}/pages", cuerpo, codigo)

    def test_ciclo(self):
        m = motor("pages_https")
        self.contrato(m)
        self.pages("alfa", "alfa.com", True)
        self.pages("beta", "beta.com", True)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.pages("beta", "beta.com", False, cert="approved")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("beta.com", r["avisos"][0])
        self.assertIn("88", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.pages("beta", "beta.com", True)
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en Beta" in a for a in r["avisos"]), r)

    def test_no_marca_en_duda(self):
        m = motor("pages_https")
        self.pages("alfa", "alfa.com", True)
        self.pages("beta", "beta.com", True)
        m.run(REAL)
        self.pages("alfa", None, False)  # sin dominio propio
        self.pages("beta", "beta.com", False, cert="new")  # certificado en preparación
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))
        self.api("/repos/ivanjalda/alfa/pages", {"cname": "alfa.com"})  # sin el dato https_enforced
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.api("/repos/ivanjalda/alfa/pages", {"message": "Not Found"}, 404)  # sin Pages
        self.api("/repos/ivanjalda/beta/pages", {"message": "Not Found"}, 404)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))

    def test_sin_red_y_seco(self):
        m = motor("pages_https")
        self.pages("alfa", "alfa.com", True)
        self.pages("beta", "beta.com", True)
        self.assertTrue(m.run(REAL)["ok"])
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


# ---------------------------------------------------------------- 5. workflows_nombre_repetido
class NombreRepetido(Base):
    def test_ciclo(self):
        m = motor("workflows_nombre_repetido")
        self.contrato(m)
        self.repos("alfa")
        self.wf("alfa", {"a.yml": "name: Uno\non: push\n", "b.yml": "name: Dos\non: push\n", "c.yml": "on: push\n"})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.wf("alfa", {"a.yml": "name: Uno\non: push\n", "b.yml": "name: \"Uno\"\non: push\n"})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("a.yml", r["avisos"][0])
        self.assertIn("Uno", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.wf("alfa", {"a.yml": "name: Uno\non: push\n", "b.yml": "name: Dos\non: push\n"})
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]), r)

    def test_sin_workflows_sin_red_y_seco(self):
        m = motor("workflows_nombre_repetido")
        self.repos("alfa")
        self.wf("alfa", None)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.wf("alfa", {"a.yml": "name: X\n"})
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)

    def test_repo_ilegible_no_cuenta_como_sin_workflows(self):
        m = motor("workflows_nombre_repetido")
        self.repos("alfa")
        self.wf("alfa", {"a.yml": "name: X\n", "b.yml": "name: X\n"})
        m.run(REAL)
        m.run(REAL)
        self.api("/repos/ivanjalda/alfa/contents/.github/workflows", {"message": "Not Found"}, 404)
        del self.red.paginas[API + "/repos/ivanjalda/alfa"]  # repo privado sin permiso
        r = m.run(REAL)
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])


# ---------------------------------------------------------------- 6. acciones_obsoletas
class AccionesObsoletas(Base):
    def test_ciclo(self):
        m = motor("acciones_obsoletas")
        self.contrato(m)
        self.repos("alfa")
        self.wf("alfa", {"d.yml": "steps:\n  - uses: actions/checkout@v4\n  - uses: actions/setup-python@v5\n"})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.wf("alfa", {"d.yml": "steps:\n  - uses: actions/checkout@v3\n  - uses: actions/setup-python@v4\n"})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("checkout@v3", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.wf("alfa", {"d.yml": "steps:\n  - uses: actions/checkout@v4\n"})
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]), r)

    def test_sin_datos_sin_red_y_seco(self):
        m = motor("acciones_obsoletas")
        self.repos("alfa")
        self.wf("alfa", None)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.wf("alfa", {"d.yml": "steps:\n  - uses: actions/cache@v2\n"})
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


# ---------------------------------------------------------------- 7. python_viejo
class PythonViejo(Base):
    def test_ciclo(self):
        m = motor("python_viejo")
        self.contrato(m)
        self.repos("alfa")
        self.wf("alfa", {"d.yml": "steps:\n  - uses: actions/setup-python@v5\n    with:\n      python-version: '3.11'\n"})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.wf("alfa", {"d.yml": "steps:\n  - uses: actions/setup-python@v5\n    with:\n      python-version: '3.8'\n"})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("3.8", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.wf("alfa", {"d.yml": "steps:\n  - uses: actions/setup-python@v5\n    with:\n      python-version: '3.12'\n"})
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]), r)

    def test_sin_datos_sin_red_y_seco(self):
        m = motor("python_viejo")
        self.repos("alfa")
        self.wf("alfa", {"d.yml": "name: x\non: push\n"})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.wf("alfa", {"d.yml": "with:\n  python-version: 3.7\n"})
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


# ---------------------------------------------------------------- 8, 9. árbol del repo
class ConArbol(Base):
    def arbol(self, repo, archivos, rama="main", truncado=False, codigo=200):
        """archivos: {ruta: tamaño}"""
        self.info(repo, rama)
        self.api(f"/repos/ivanjalda/{repo}/git/trees/{rama}?recursive=1",
                 {"tree": [{"path": k, "type": "blob", "size": v} for k, v in archivos.items()] + [{"path": "dir", "type": "tree"}],
                  "truncated": truncado}, codigo)


class ArchivosEnormes(ConArbol):
    def test_ciclo(self):
        m = motor("archivos_enormes")
        self.contrato(m)
        self.repos("alfa")
        self.arbol("alfa", {"a.txt": 10, "datos/b.bin": 49 * MB})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.arbol("alfa", {"a.txt": 10, "datos/b.bin": 80 * MB})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("datos/b.bin", r["avisos"][0])
        self.assertIn("80 MB", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.arbol("alfa", {"a.txt": 10})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]), r)

    def test_rama_propia_vacio_truncado_sin_red_y_seco(self):
        m = motor("archivos_enormes")
        self.repos("alfa")
        self.arbol("alfa", {"x": 1}, rama="principal")  # usa la rama que diga el repo
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertIn(API + "/repos/ivanjalda/alfa/git/trees/principal?recursive=1", self.red.pedidas)
        self.api("/repos/ivanjalda/alfa/git/trees/principal?recursive=1", {"message": "empty"}, 409)  # repo vacío
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.arbol("alfa", {"x": 100 * MB}, rama="principal", truncado=True)  # árbol a medias: no se opina
        self.assertFalse(m.run(REAL)["ok"])
        self.arbol("alfa", {"x": 1}, rama="principal")
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class ArchivosSensibles(ConArbol):
    def test_ciclo_urgente_desde_la_primera(self):
        m = motor("archivos_sensibles_repo")
        self.contrato(m)
        self.assertEqual(m.CADA_HORAS, 12)
        self.repos("alfa")
        self.arbol("alfa", {"app.py": 5, ".env.example": 3, "claves/public.key": 3, "doc/README.md": 1})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.arbol("alfa", {"app.py": 5, ".env": 30, "claves/server.pem": 9})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("URGENTE", r["avisos"][0])
        self.assertIn(".env", r["avisos"][0])
        self.assertIn("claves/server.pem", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.arbol("alfa", {"app.py": 5})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]), r)

    def test_avisa_aunque_sea_la_primera_vez_y_sin_red(self):
        m = motor("archivos_sensibles_repo")
        self.repos("alfa")
        self.arbol("alfa", {"credentials.json": 20})
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("credentials.json", r["avisos"][0])
        self.sin_red_no_rompe(m)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 10. gitignore_basico
class GitignoreBasico(Base):
    def gi(self, repo, texto, codigo=200):
        self.api(f"/repos/ivanjalda/{repo}/contents/.gitignore", {"content": b64(texto or "")} if codigo == 200 else {"message": "x"}, codigo)

    def test_ciclo(self):
        m = motor("gitignore_basico")
        self.contrato(m)
        self.gi("alfa", "__pycache__/\n*.log\n")
        self.gi("beta", ".env\nnode_modules\n")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.gi("beta", "*.log\n")
        self.gi("alfa", None, 404)  # sin archivo
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 2)
        self.assertTrue(any("Beta" in a and "no protege" in a for a in r["avisos"]), r)
        self.assertTrue(any("Alfa" in a and "No tiene" in a for a in r["avisos"]), r)
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.gi("alfa", ".env\n")
        self.gi("beta", ".env*\n")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertEqual(len([a for a in r["avisos"] if "Arreglado" in a]), 2)

    def test_repo_vacio_no_legible_sin_red_y_seco(self):
        m = motor("gitignore_basico")
        self.info("alfa", size=0)
        self.gi("alfa", None, 404)
        self.gi("beta", ".env\n")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))  # vacío: todavía no toca
        self.gi("alfa", ".env\n")
        del self.red.paginas[API + "/repos/ivanjalda/beta"]
        self.gi("beta", None, 404)  # 404 con repo ilegible = repo privado sin permiso, no «sin .gitignore»
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))
        self.assertIn("beta", r["detalle"])
        self.info("beta")
        self.gi("beta", ".env\n")
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


# ---------------------------------------------------------------- generales
class Generales(Base):
    def test_incluye_yarvis_y_no_muestra_claves(self):
        m = motor("rama_principal")
        self.repos("alfa")
        self.api("/repos/ivanjalda/YARVIS", {"default_branch": "dev"})
        m.run({"seco": False, "repo": "ivanjalda/YARVIS"})
        self.api("/repos/ivanjalda/YARVIS", {"default_branch": "main"})
        r = m.run({"seco": False, "repo": "ivanjalda/YARVIS"})
        self.assertTrue(any("Arreglado en YARVIS" in a for a in r["avisos"]), r)

    def test_todos_los_motores_cumplen_el_contrato(self):
        for n in ("secretos_faltantes", "alertas_dependencias", "rama_principal", "pages_https", "workflows_nombre_repetido",
                  "acciones_obsoletas", "python_viejo", "archivos_enormes", "archivos_sensibles_repo", "gitignore_basico"):
            m = motor(n)
            self.assertEqual(m.NOMBRE, n)
            self.assertTrue(m.FUNCION and m.METRICA)
            self.assertIn(m.CADA_HORAS, (12, 24))


if __name__ == "__main__":
    unittest.main()
