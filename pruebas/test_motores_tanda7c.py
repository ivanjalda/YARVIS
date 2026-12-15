"""Pruebas de la tanda 7c de motores (10 motores de repositorios y automatizaciones) con red simulada.

Se ejecuta con: python3 pruebas/test_motores_tanda7c.py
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
from motores import comun, util_negocio, util_t7c  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 10, 12, 0, tzinfo=dt.timezone.utc)
API = "https://api.github.com"
RAWU = "https://raw.githubusercontent.com/ivanjalda/"
MB = 1024 * 1024
REAL = {"seco": False, "repo": "ivanjalda/alfa"}
SECO = {"seco": True, "repo": "ivanjalda/alfa"}
# claves de mentira armadas en pedazos para no dejar una clave entera escrita en este archivo
GHP = "ghp" + "_" + "aB3dE5gH7jK9mN1pQ3sT5vW7yZ9bC1eF3hJ5"
SK = "sk" + "_live_" + "AbCdEfGhIjKlMn1234"


def motor(nombre):
    ruta = os.path.join(CARPETA, "m_" + nombre + ".py")
    spec = importlib.util.spec_from_file_location("t7c_" + nombre, ruta)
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
        viejo = (comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_negocio.repos, os.environ.pop("GH_TOKEN", None))
        self.addCleanup(self._restaurar, viejo)
        comun.ESTADO, comun.RAIZ = self.tmp, self.raiz
        self.red = Red()
        comun.http_json = self.red.http_json
        comun.ahora = lambda: AHORA
        self.repos("alfa")

    @staticmethod
    def _restaurar(v):
        comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_negocio.repos = v[:5]
        if v[5] is not None:
            os.environ["GH_TOKEN"] = v[5]

    def repos(self, *nombres):
        util_negocio.repos = lambda: [{"nombre": n.capitalize(), "repo": "ivanjalda/" + n, "dominio": None} for n in nombres]
        for n in nombres:
            self.api(f"/repos/ivanjalda/{n}", {"default_branch": "main", "size": 100})

    def api(self, ruta, cuerpo, codigo=200):
        self.red.paginas[API + ruta] = (codigo, cuerpo)

    def wf(self, repo, archivos):
        ruta = f"/repos/ivanjalda/{repo}/contents/.github/workflows"
        if not archivos:
            self.api(ruta, {"message": "Not Found"}, 404)
            return
        self.api(ruta, [{"name": k, "type": "file"} for k in archivos])
        for k, v in archivos.items():
            self.api(f"{ruta}/{k}", {"content": b64(v)})

    def arbol(self, repo, archivos, truncado=False):
        """archivos: {ruta: tamaño}"""
        self.api(f"/repos/ivanjalda/{repo}/git/trees/main?recursive=1",
                 {"tree": [{"path": k, "type": "blob", "size": v} for k, v in archivos.items()] + [{"path": "d", "type": "tree"}],
                  "truncated": truncado})

    def fichero(self, repo, ruta, texto):
        self.red.paginas[f"{RAWU}{repo}/main/{ruta}"] = (200, texto)

    def memoria(self, nombre):
        ruta = os.path.join(self.tmp, nombre + "_datos.json")
        if not os.path.exists(ruta):
            return None
        with open(ruta, encoding="utf-8") as f:
            return f.read()

    def sin_red_no_rompe(self, m):
        antes = self.memoria(m.NOMBRE)
        self.red.caida = True
        r = m.run(REAL)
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

    def contrato(self, m, nombre):
        self.assertEqual(m.NOMBRE, nombre)
        self.assertTrue(m.FUNCION and m.METRICA and m.CADA_HORAS)
        self.assertTrue(os.path.exists(os.path.join(CARPETA, "m_" + nombre + ".py")))

    def ciclo(self, m, bueno, malo, texto_aviso, primera_vez=False):
        """bueno() y malo() preparan la red. Comprueba: sin aviso, aviso nuevo, sin repetir, arreglado."""
        bueno()
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []), r)
        malo()
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1, r)
        self.assertEqual(len(r["avisos"]), 1, r)
        self.assertIn(texto_aviso, r["avisos"][0])
        self.assertLessEqual(len(r["detalle"]), 400)
        self.assertEqual(m.run(REAL)["avisos"], [])
        bueno()
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]), r)


class SinPermisos(Base):
    def test_ciclo(self):
        m = motor("workflows_sin_permisos")
        self.contrato(m, "workflows_sin_permisos")
        self.ciclo(m, lambda: self.wf("alfa", {"d.yml": "on: push\npermissions:\n  contents: read\njobs:\n  a:\n    steps: []\n"}),
                   lambda: self.wf("alfa", {"d.yml": "on: push\njobs:\n  a:\n    steps: []\n"}), "d.yml")

    def test_permisos_en_job_comentario_y_sin_datos(self):
        m = motor("workflows_sin_permisos")
        self.wf("alfa", {"d.yml": "on: push\njobs:\n  a:\n    permissions:\n      contents: write\n    steps: []\n"})
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", {"d.yml": "on: push\n# permissions: x\njobs:\n  a:\n    steps: []\n"})
        self.assertEqual(m.run(REAL)["metrica"], 1)
        self.wf("alfa", None)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.wf("alfa", {"d.yml": "on: push\n"})
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class PullRequestTarget(Base):
    def test_ciclo_y_urgente_a_la_primera(self):
        m = motor("pull_request_target")
        self.contrato(m, "pull_request_target")
        self.ciclo(m, lambda: self.wf("alfa", {"d.yml": "on:\n  pull_request:\n    branches: [main]\njobs: {}\n"}),
                   lambda: self.wf("alfa", {"d.yml": "on:\n  pull_request_target:\n    types: [opened]\njobs: {}\n"}), "pull_request_target")

    def test_formas_y_falsos(self):
        m = motor("pull_request_target")
        for t in ("on: pull_request_target\n", "on: [push, pull_request_target]\n", "'on':\n  pull_request_target:\n"):
            self.assertIn("pull_request_target", m.evaluar("a.yml", t) or "", t)
        self.assertIsNone(m.evaluar("a.yml", "on: push\njobs:\n  a:\n    if: github.event_name == 'pull_request_target'\n"))
        self.assertIsNone(m.evaluar("a.yml", "on: push\n# pull_request_target\n"))
        self.wf("alfa", {"d.yml": "on: pull_request_target\n"})
        r = m.run(REAL)  # urgente: avisa ya la primera vez
        self.assertEqual(len(r["avisos"]), 1)
        self.wf("alfa", None)
        self.assertEqual(m.run(REAL)["ok"], True)
        self.wf("alfa", {"d.yml": "on: push\n"})
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class CronFrecuente(Base):
    def y(self, cron):
        return {"d.yml": f"on:\n  schedule:\n    - cron: '{cron}'\njobs: {{}}\n"}

    def test_ciclo(self):
        m = motor("cron_frecuente")
        self.contrato(m, "cron_frecuente")
        self.ciclo(m, lambda: self.wf("alfa", self.y("*/5 * * * *")), lambda: self.wf("alfa", self.y("*/2 * * * *")), "*/2")

    def test_reglas(self):
        m = motor("cron_frecuente")
        for c in ("*/1 * * * *", "*/4 * * * *", "* * * * *", "0-30 * * * *", "0,2,4,6,8,10,12,14,16,18,20,22,24 * * * *"):
            self.assertTrue(m.muy_frecuente(c), c)
        for c in ("*/5 * * * *", "*/10 * * * *", "0 * * * *", "0,30 * * * *", "0,2 5 * * *", "7 */3 * * *", "raro", "*/0 * * * *"):
            self.assertFalse(m.muy_frecuente(c), c)
        self.wf("alfa", {"d.yml": "on:\n  schedule:\n    # - cron: '*/1 * * * *'\n    - cron: '15 3 * * *'\n"})
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", None)
        self.assertTrue(m.run(REAL)["ok"])
        self.wf("alfa", self.y("*/1 * * * *"))
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class SinConcurrencia(Base):
    CON = "on:\n  schedule:\n    - cron: '0 * * * *'\nconcurrency:\n  group: x\njobs:\n  a:\n    steps:\n      - run: git push\n"
    SIN = "on:\n  schedule:\n    - cron: '0 * * * *'\njobs:\n  a:\n    steps:\n      - run: git push origin main\n"

    def test_ciclo(self):
        m = motor("sin_concurrencia")
        self.contrato(m, "sin_concurrencia")
        self.ciclo(m, lambda: self.wf("alfa", {"d.yml": self.CON}), lambda: self.wf("alfa", {"d.yml": self.SIN}), "d.yml")

    def test_no_marca_en_duda(self):
        m = motor("sin_concurrencia")
        self.wf("alfa", {"d.yml": self.CON})
        m.run(REAL)
        self.wf("alfa", {"d.yml": "on: push\njobs:\n  a:\n    steps:\n      - run: git push\n"})  # sin horario
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", {"d.yml": self.SIN.replace("git push origin main", "echo hola  # git push")})
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", {"d.yml": self.SIN.replace("run: git push", "run: echo # git push\n        # git push")})
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", None)
        self.assertTrue(m.run(REAL)["ok"])
        self.wf("alfa", {"d.yml": self.SIN})
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class TamanoData(Base):
    def test_ciclo(self):
        m = motor("tamano_data")
        self.contrato(m, "tamano_data")
        self.ciclo(m, lambda: self.arbol("alfa", {"data/a.json": 150 * MB, "otra/b.bin": 900 * MB}),
                   lambda: self.arbol("alfa", {"data/a.json": 150 * MB, "data/sub/b.json": 80 * MB}), "data/")

    def test_vacio_truncado_sin_red_y_seco(self):
        m = motor("tamano_data")
        self.arbol("alfa", {})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.arbol("alfa", {"data/x": 500 * MB}, truncado=True)  # a medias: no se opina
        self.assertFalse(m.run(REAL)["ok"])
        self.arbol("alfa", {"database/x": 500 * MB})  # otra carpeta
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class PythonCompila(Base):
    def test_ciclo(self):
        m = motor("python_compila")
        self.contrato(m, "python_compila")
        self.arbol("alfa", {"app.py": 10, "scripts/s.py": 10, "otra/z.py": 10, "README.md": 1})
        self.fichero("alfa", "scripts/s.py", "x = 1\n")
        self.fichero("alfa", "otra/z.py", "def (:\n")  # no se mira (carpeta no incluida)

        def bueno():
            self.fichero("alfa", "app.py", "def f():\n    return 1\n")

        def malo():
            self.fichero("alfa", "app.py", "def f(:\n    return 1\n")
        self.ciclo(m, bueno, malo, "app.py")

    def test_limite_prioridad_ilegible_sin_red_y_seco(self):
        m = motor("python_compila")
        arch = {f"m{i:02d}.py": 5 for i in range(15)}
        self.arbol("alfa", arch)
        for k in arch:
            self.fichero("alfa", k, "x = 1\n")
        self.fichero("alfa", "m14.py", "if x\n")  # fuera de los 12 primeros: no se mira
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.assertFalse([u for u in self.red.pedidas if u.endswith("m13.py") or u.endswith("m14.py")])
        self.fichero("alfa", "m00.py", "if x\n")
        self.assertEqual(m.run(REAL)["metrica"], 1)
        del self.red.paginas[RAWU + "alfa/main/m01.py"]  # no se puede leer: no se opina, se conserva lo anterior
        r = m.run(REAL)
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.fichero("alfa", "m01.py", "x = 1\n")
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)

    def test_nunca_ejecuta(self):
        m = motor("python_compila")
        self.arbol("alfa", {"x.py": 1})
        self.fichero("alfa", "x.py", "import os\nopen(os.path.join(%r, 'huella'), 'w').write('x')\n" % self.raiz)
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.assertFalse(os.path.exists(os.path.join(self.raiz, "huella")))


class AccionesSinFijar(Base):
    def test_ciclo(self):
        m = motor("acciones_sin_fijar")
        self.contrato(m, "acciones_sin_fijar")
        self.ciclo(m, lambda: self.wf("alfa", {"d.yml": "steps:\n  - uses: actions/checkout@main\n  - uses: github/codeql-action/init@main\n  - uses: x/y@v2\n  - uses: z/w@4f3a9c1\n"}),
                   lambda: self.wf("alfa", {"d.yml": "steps:\n  - uses: actions/checkout@v4\n  - uses: tercero/accion@master\n"}), "tercero/accion@master")

    def test_comentario_sin_datos_sin_red_y_seco(self):
        m = motor("acciones_sin_fijar")
        self.wf("alfa", {"d.yml": "steps:\n  # - uses: a/b@main\n  - run: x\n"})
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", None)
        self.assertEqual((m.run(REAL)["ok"], m.run(REAL)["metrica"]), (True, 0))
        self.wf("alfa", {"d.yml": "steps:\n  - uses: a/b@main\n"})
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class ClavesEnWorkflows(Base):
    def test_ciclo_urgente_sin_mostrar_valor(self):
        m = motor("claves_en_workflows")
        self.contrato(m, "claves_en_workflows")
        self.wf("alfa", {"d.yml": "env:\n  T: ${{ secrets.TOKEN }}\n  P: sk_live_xxxxxxxxxxxx\n  E: AKIAIOSFODNN7EXAMPLE\n"})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.wf("alfa", {"d.yml": "env:\n  T: " + GHP + "\n"})
        r = m.run(REAL)  # urgente desde la primera pasada
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("URGENTE", r["avisos"][0])
        self.assertIn("d.yml", r["avisos"][0])
        self.assertIn("Alfa", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.wf("alfa", {"d.yml": "env:\n  T: ${{ secrets.TOKEN }}\n"})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]), r)
        self.nunca_el_valor(r)

    def nunca_el_valor(self, r):
        for texto in (str(r), self.memoria("claves_en_workflows") or ""):
            self.assertNotIn(GHP[:12], texto)
            self.assertNotIn(SK[:12], texto)

    def test_patrones_y_sin_valores(self):
        m = motor("claves_en_workflows")
        for t in (GHP, "github_pat_" + "A1b2C3d4E5f6G7h8I9j0K1", SK, "rk" + "_live_" + "AbCdEfGhIj12", "xoxb" + "-1234567890-abcdefghij",
                  "AKIA" + "Q7W3E9R2T5Y8U1I4", "AIza" + "Sy" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6q7"):
            self.wf("alfa", {"d.yml": "x: " + t + "\n"})
            r = m.run(REAL)
            self.assertEqual(r["metrica"], 1, t[:6])
            self.nunca_el_valor(r)
            self.assertNotIn(t, str(r) + (self.memoria(m.NOMBRE) or ""))
            self.wf("alfa", None)
            m.run(REAL)
        self.wf("alfa", {"d.yml": "x: ghp_corta\n"})
        self.assertEqual(m.run(REAL)["metrica"], 0)

    def test_sin_red_y_seco(self):
        m = motor("claves_en_workflows")
        self.wf("alfa", {"d.yml": "x: 1\n"})
        self.assertTrue(m.run(REAL)["ok"])
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class ClavesEnCodigo(Base):
    def test_ciclo(self):
        m = motor("claves_en_codigo")
        self.contrato(m, "claves_en_codigo")
        self.arbol("alfa", {"app.py": 5, "tests/t.py": 5, "node_modules/x/a.js": 5, "web/app.min.js": 5, "datos/g.json": 400 * 1024, "README.md": 1})
        self.fichero("alfa", "tests/t.py", "k = '" + GHP + "'\n")  # carpeta de pruebas: no se mira

        def bueno():
            self.fichero("alfa", "app.py", "k = os.environ['K']\n")

        def malo():
            self.fichero("alfa", "app.py", "k = '" + SK + "'\n")
        self.ciclo(m, bueno, malo, "app.py")
        for t in (self.memoria(m.NOMBRE) or ""):
            pass
        self.assertNotIn(SK[:12], self.memoria(m.NOMBRE) or "")

    def test_urgente_a_la_primera_firebase_limite_y_ordenes(self):
        m = motor("claves_en_codigo")
        self.arbol("alfa", {"c.json": 5, "b.html": 5, "a.js": 5})
        self.fichero("alfa", "c.json", "{}")
        self.fichero("alfa", "a.js", "var firebaseConfig = {apiKey: '" + "AIza" + "Sy" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6q7" + "'};")
        self.fichero("alfa", "b.html", "<p>hola</p>")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))  # clave pública de Firebase: no se marca
        self.fichero("alfa", "b.html", "<script>var k='" + GHP + "'</script>")
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("b.html", r["avisos"][0])
        # zzz.py queda marcado; luego el repo crece a más de 30 archivos y sigue vigilado
        self.arbol("alfa", {"b.html": 5, "zzz.py": 5})
        self.fichero("alfa", "zzz.py", "k = '" + GHP + "'\n")
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        arch = {f"a{i:02d}.py": 5 for i in range(35)}
        arch.update({"b.html": 5, "zzz.py": 5})
        self.arbol("alfa", arch)
        for k in arch:
            if k != "zzz.py":
                self.fichero("alfa", k, "x = 1\n")
        self.fichero("alfa", "b.html", "<p>limpio</p>")
        antes = len(self.red.pedidas)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertFalse([a for a in r["avisos"] if "zzz" in a and "Arreglado" in a])
        self.assertEqual(len([u for u in self.red.pedidas[antes:] if u.startswith(RAWU)]), 30)

    def test_ilegible_sin_red_y_seco(self):
        m = motor("claves_en_codigo")
        self.arbol("alfa", {"a.py": 5})
        r = m.run(REAL)  # el archivo no se puede leer: no se opina
        self.assertFalse(r["ok"])
        self.fichero("alfa", "a.py", "x = 1\n")
        self.assertTrue(m.run(REAL)["ok"])
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class ArranquesFallidos(Base):
    def runs(self, lista):
        """lista: [(workflow_id, nombre, conclusion, dias_atras)] de más nueva a más vieja"""
        self.api("/repos/ivanjalda/alfa/actions/runs?per_page=100", {"workflow_runs": [
            {"workflow_id": w, "name": n, "path": f".github/workflows/{n}.yml", "conclusion": c,
             "created_at": (AHORA - dt.timedelta(days=d)).strftime("%Y-%m-%dT%H:%M:%SZ")} for w, n, c, d in lista]})

    def test_ciclo(self):
        m = motor("arranques_fallidos")
        self.contrato(m, "arranques_fallidos")
        self.ciclo(m, lambda: self.runs([(1, "diario", "success", 0.1), (2, "otro", "failure", 1)]),
                   lambda: self.runs([(1, "diario", "startup_failure", 0.1), (1, "diario", "success", 2), (2, "otro", "failure", 1)]), "diario.yml")

    def test_ventana_y_ultima_ejecucion(self):
        m = motor("arranques_fallidos")
        self.runs([(1, "viejo", "startup_failure", 9)])  # fuera de los 7 días
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.runs([(1, "ya", "success", 0.5), (1, "ya", "startup_failure", 3)])  # luego funcionó: no se marca
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.runs([])
        self.assertEqual((m.run(REAL)["ok"], m.run(REAL)["metrica"]), (True, 0))
        self.runs([(1, "x", "startup_failure", 1)])
        self.sin_red_no_rompe(m)
        self.seco_no_guarda(m)


class Generales(Base):
    def test_incluye_yarvis_y_contratos(self):
        m = motor("cron_frecuente")
        self.api("/repos/ivanjalda/YARVIS", {"default_branch": "main"})
        y = lambda c: {"d.yml": f"on:\n  schedule:\n    - cron: '{c}'\n"}  # noqa: E731
        self.wf("alfa", None)
        self.wf("YARVIS", y("*/10 * * * *"))
        ctx = {"seco": False, "repo": "ivanjalda/YARVIS"}
        m.run(ctx)
        self.wf("YARVIS", y("*/1 * * * *"))
        r = m.run(ctx)
        self.assertTrue(any("YARVIS" in a for a in r["avisos"]), r)

    def test_todos_cumplen_el_contrato(self):
        nombres = ("workflows_sin_permisos", "pull_request_target", "cron_frecuente", "sin_concurrencia", "tamano_data",
                   "python_compila", "acciones_sin_fijar", "claves_en_workflows", "claves_en_codigo", "arranques_fallidos")
        for n in nombres:
            m = motor(n)
            self.contrato(m, n)
            self.assertIn(m.CADA_HORAS, (6, 12, 24))
            self.assertTrue(m.FUNCION[0].isupper() or m.FUNCION[0].isalpha())

    def test_claves_helper(self):
        self.assertTrue(util_t7c.tiene_clave(GHP))
        self.assertFalse(util_t7c.tiene_clave("sk" + "_live_" + "xxxxxxxxxxxx"))
        self.assertFalse(util_t7c.tiene_clave("nada de nada"))


if __name__ == "__main__":
    unittest.main()
