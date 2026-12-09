"""Pruebas de la tanda 5a de motores (10 motores de control) con red y archivos simulados.

Se ejecuta con: python3 pruebas/test_motores_tanda5a.py
No hace ninguna petición de verdad: todo pasa por una red falsa.
"""
import base64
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
from motores import comun, util_negocio, util_t5a  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 9, 12, 0, tzinfo=dt.timezone.utc)
API = "https://api.github.com"
CEO = "ivanjalda/CEO-Community16"
TOKEN = "123456:SECRETO-NUNCA-VISIBLE"


def iso(horas_atras):
    return (AHORA - dt.timedelta(hours=horas_atras)).strftime("%Y-%m-%dT%H:%M:%SZ")


def motor(nombre):
    ruta = os.path.join(CARPETA, "m_" + nombre + ".py")
    spec = importlib.util.spec_from_file_location("t5a_" + nombre, ruta)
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

    def repos(self, *nombres, dominios=None):
        dominios = dominios or {}
        util_negocio.repos = lambda: [{"nombre": n.capitalize(), "repo": "ivanjalda/" + n, "dominio": dominios.get(n)} for n in nombres]

    def api(self, ruta, cuerpo, codigo=200):
        self.red.paginas[API + ruta] = (codigo, cuerpo)

    def memoria(self, nombre):
        ruta = os.path.join(self.tmp, nombre + "_datos.json")
        if not os.path.exists(ruta):
            return None
        with open(ruta, encoding="utf-8") as f:
            return f.read()

    def sin_red_no_rompe(self, m, ctx=None):
        antes = self.memoria(m.NOMBRE)
        self.red.caida = True
        r = m.run(ctx or {"seco": False})
        self.red.caida = False
        self.assertFalse(r["ok"], r)
        self.assertEqual(r["avisos"], [])
        self.assertTrue(r["detalle"])
        self.assertLessEqual(len(r["detalle"]), 400)
        self.assertEqual(self.memoria(m.NOMBRE), antes)

    def contrato(self, m):
        self.assertTrue(m.NOMBRE and m.FUNCION and m.METRICA and m.CADA_HORAS)
        self.assertTrue(callable(m.run))


SECO = {"seco": True}
REAL = {"seco": False}


# ---------------------------------------------------------------- ayudas
class Ayudas(unittest.TestCase):
    def test_intervalos(self):
        f = util_t5a.intervalo_cron
        self.assertEqual(f("0 * * * *"), 1)
        self.assertEqual(f("*/15 * * * *"), 1)
        self.assertEqual(f("0 */6 * * *"), 6)
        self.assertEqual(f("0 6 * * *"), 24)
        self.assertEqual(f("0 6,18 * * *"), 12)
        self.assertEqual(f("0 6 * * 1"), 168)
        self.assertIsNone(f("raro"))

    def test_sin_timeout(self):
        y = ("name: x\non:\n  push:\njobs:\n  uno:\n    runs-on: ubuntu-latest\n    timeout-minutes: 10\n    steps:\n      - run: a\n"
             "  dos:\n    runs-on: ubuntu-latest\n    steps:\n      - run: b\n        timeout-minutes: 5\n"
             "  tres:\n    uses: o/r/.github/workflows/x.yml@main\n")
        self.assertEqual(util_t5a.sin_timeout(y), ["dos"])


# ---------------------------------------------------------------- 1. cron_atrasados
class CronAtrasados(Base):
    def wf(self, repo, horas_ultima, cron="0 */6 * * *", estado="active"):
        self.api(f"/repos/ivanjalda/{repo}/actions/workflows?per_page=100", {"workflows": [
            {"id": 7, "name": "Diario", "path": ".github/workflows/d.yml", "state": estado}]})
        self.api(f"/repos/ivanjalda/{repo}/contents/.github/workflows/d.yml",
                 {"content": b64(f"on:\n  schedule:\n    - cron: '{cron}'\n")})
        runs = {"workflow_runs": [{"created_at": iso(horas_ultima)}]} if horas_ultima is not None else {"workflow_runs": []}
        self.api(f"/repos/ivanjalda/{repo}/actions/workflows/7/runs?event=schedule&per_page=1", runs)

    def test_ciclo(self):
        m = motor("cron_atrasados")
        self.contrato(m)
        self.repos("alfa")
        self.wf("alfa", 30)  # atrasado desde el principio: línea base
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertEqual(r["metrica"], 1)
        self.wf("alfa", 2)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]), r)
        self.wf("alfa", 40)
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Diario", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])

    def test_no_marca_en_duda_y_sin_red(self):
        m = motor("cron_atrasados")
        self.repos("alfa")
        self.wf("alfa", 10)  # 10 h < 18 h
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", None)  # sin ejecuciones aún
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.wf("alfa", 500, estado="disabled_inactivity")
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.sin_red_no_rompe(m)


# ---------------------------------------------------------------- 2. pages_builds
class PagesBuilds(Base):
    def build(self, repo, estado, codigo=200):
        self.api(f"/repos/ivanjalda/{repo}/pages/builds/latest", {"status": estado}, codigo)

    def test_ciclo(self):
        m = motor("pages_builds")
        self.build("alfa", "built")
        self.build("beta", "errored")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1, []))
        self.assertIn("beta", r["detalle"])
        self.build("alfa", "errored")
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Alfa", r["avisos"][0])
        self.build("beta", "built")
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en Beta" in a for a in r["avisos"]))

    def test_404_sin_pages_y_sin_red(self):
        m = motor("pages_builds")
        self.build("alfa", "x", 404)
        self.build("beta", "x", 404)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.sin_red_no_rompe(m)


# ---------------------------------------------------------------- 3. dominio_cname
class DominioCname(Base):
    def pages(self, repo, cname, codigo=200):
        self.api(f"/repos/ivanjalda/{repo}/pages", {"cname": cname}, codigo)

    def test_ciclo(self):
        m = motor("dominio_cname")
        self.repos("alfa", "beta", dominios={"alfa": "alfa.com", "beta": "beta.com"})
        self.pages("alfa", "www.Alfa.com")
        self.pages("beta", "otro.com")
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (1, []))
        self.pages("alfa", "mal.com")
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("mal.com", r["avisos"][0])
        self.pages("beta", "beta.com")
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en Beta" in a for a in r["avisos"]))

    def test_sin_cname_sin_dominio_sin_red(self):
        m = motor("dominio_cname")
        self.repos("alfa", "beta", dominios={"alfa": "alfa.com", "beta": "beta.com"})
        self.pages("alfa", None)
        self.pages("beta", "", 200)
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.sin_red_no_rompe(m)
        self.repos("alfa")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))


# ---------------------------------------------------------------- 4. minutos_actions
class MinutosActions(Base):
    def runs(self, repo, minutos):
        desde = iso(24)
        lista = [{"run_started_at": iso(5), "updated_at": (AHORA - dt.timedelta(hours=5) + dt.timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ")}
                 for m in minutos]
        self.api(f"/repos/ivanjalda/{repo}/actions/runs?per_page=100&created=>{desde}", {"workflow_runs": lista})

    def test_ciclo(self):
        m = motor("minutos_actions")
        self.repos("alfa")
        self.runs("alfa", [100, 100])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.runs("alfa", [200, 150])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("350", r["avisos"][0])
        self.runs("alfa", [10])
        r = m.run(REAL)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]))

    def test_sin_red_y_seco(self):
        m = motor("minutos_actions")
        self.repos("alfa")
        self.runs("alfa", [5])
        self.sin_red_no_rompe(m)
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 5. issues_motores_viejas
class IssuesViejas(Base):
    def issues(self, repo, lista):
        self.api(f"/repos/ivanjalda/{repo}/issues?state=open&per_page=100", [
            {"number": n, "title": "Fallo " + str(n), "created_at": iso(h), "user": {"login": u, "type": t}, **({"pull_request": {"url": "x"}} if pr else {})}
            for n, h, u, t, pr in lista])

    def test_ciclo(self):
        m = motor("issues_motores_viejas")
        self.repos("alfa")
        self.issues("alfa", [(1, 24 * 10, "github-actions[bot]", "Bot", False), (2, 24 * 20, "ivan", "User", False),
                             (3, 24 * 2, "x[bot]", "Bot", False), (4, 24 * 30, "y[bot]", "Bot", True)])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1, []))
        self.issues("alfa", [(1, 24 * 10, "github-actions[bot]", "Bot", False), (5, 24 * 9, "z[bot]", "Bot", False)])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("#5", r["avisos"][0])
        self.issues("alfa", [])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]))

    def test_sin_red(self):
        m = motor("issues_motores_viejas")
        self.repos("alfa")
        self.issues("alfa", [])
        self.sin_red_no_rompe(m)
        self.assertTrue(m.run(REAL)["ok"])


# ---------------------------------------------------------------- 6. commits_pesados
class CommitsPesados(Base):
    def commit(self, repo, sha, files):
        self.api(f"/repos/ivanjalda/{repo}/commits/{sha}", {"files": files})

    def lista(self, repo, shas):
        self.api(f"/repos/ivanjalda/{repo}/commits?since={iso(24)}&per_page=30", [{"sha": s} for s in shas])

    def test_ciclo(self):
        m = motor("commits_pesados")
        self.repos("alfa")
        self.lista("alfa", ["aaaaaaa1"])
        self.commit("alfa", "aaaaaaa1", [{"filename": "a.txt", "status": "added", "patch": "x", "changes": 3}])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.lista("alfa", ["bbbbbbb2", "aaaaaaa1"])
        self.commit("alfa", "bbbbbbb2", [
            {"filename": "video.mp4", "status": "added", "changes": 0},
            {"filename": "pequeno.png", "status": "added", "changes": 0},
            {"filename": "viejo.bin", "status": "modified", "changes": 0}])
        self.api("/repos/ivanjalda/alfa/contents/video.mp4?ref=bbbbbbb2", {"size": 30 * 1024 * 1024})
        self.api("/repos/ivanjalda/alfa/contents/pequeno.png?ref=bbbbbbb2", {"size": 2000})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("video.mp4", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])

    def test_size_directo_duda_y_sin_red(self):
        m = motor("commits_pesados")
        self.repos("alfa")
        self.lista("alfa", ["ccccccc3"])
        self.commit("alfa", "ccccccc3", [{"filename": "g.zip", "status": "added", "size": 5000}])
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.commit("alfa", "ccccccc3", [{"filename": "g.zip", "status": "added", "changes": 0}])  # sin tamaño: no se marca
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.sin_red_no_rompe(m)


# ---------------------------------------------------------------- 7. workflows_sin_timeout
class SinTimeout(Base):
    BIEN = "jobs:\n  a:\n    runs-on: x\n    timeout-minutes: 10\n    steps:\n      - run: y\n"
    MAL = "jobs:\n  a:\n    runs-on: x\n    steps:\n      - run: y\n"

    def wf(self, repo, archivos):
        self.api(f"/repos/ivanjalda/{repo}/contents/.github/workflows", [{"name": n} for n in archivos])
        for n, t in archivos.items():
            self.api(f"/repos/ivanjalda/{repo}/contents/.github/workflows/{n}", {"content": b64(t)})

    def test_ciclo(self):
        m = motor("workflows_sin_timeout")
        self.repos("alfa")
        self.wf("alfa", {"uno.yml": self.MAL, "dos.yml": self.BIEN})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1, []))
        self.assertIn("alfa", r["detalle"])
        self.wf("alfa", {"uno.yml": self.MAL, "dos.yml": self.MAL})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("dos.yml", r["avisos"][0])
        self.wf("alfa", {"uno.yml": self.BIEN, "dos.yml": self.BIEN})
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))  # solo informa de lo nuevo

    def test_sin_carpeta_y_sin_red(self):
        m = motor("workflows_sin_timeout")
        self.repos("alfa")
        self.api("/repos/ivanjalda/alfa/contents/.github/workflows", {}, 404)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.sin_red_no_rompe(m)


# ---------------------------------------------------------------- 8. telegram_bot_vivo
class TelegramVivo(Base):
    URL = f"https://api.telegram.org/bot{TOKEN}/getMe"

    def setUp(self):
        super().setUp()
        viejo = os.environ.get("TELEGRAM_BOT_TOKEN")
        self.addCleanup(lambda: os.environ.__setitem__("TELEGRAM_BOT_TOKEN", viejo) if viejo is not None else os.environ.pop("TELEGRAM_BOT_TOKEN", None))
        os.environ["TELEGRAM_BOT_TOKEN"] = TOKEN

    def test_sin_clave(self):
        os.environ.pop("TELEGRAM_BOT_TOKEN")
        r = motor("telegram_bot_vivo").run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["detalle"], r["avisos"]), (True, None, "sin clave aquí", []))
        self.assertEqual(self.red.pedidas, [])

    def test_ciclo_y_token_oculto(self):
        m = motor("telegram_bot_vivo")
        self.red.paginas[self.URL] = (200, {"ok": True})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1, []))
        self.red.paginas[self.URL] = (401, {"ok": False})
        r2 = m.run(REAL)
        self.assertEqual(r2["metrica"], 0)
        self.assertEqual(r2["avisos"], ["la clave del bot de YARVIS ha caducado"])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.red.paginas[self.URL] = (200, {"ok": True})
        r3 = m.run(REAL)
        self.assertEqual(len(r3["avisos"]), 1)
        for r in (r, r2, r3):
            self.assertNotIn(TOKEN, json.dumps(r, ensure_ascii=False))
            self.assertNotIn("SECRETO", json.dumps(r, ensure_ascii=False))
        self.red.caida = True
        rc = m.run(REAL)
        self.assertNotIn("SECRETO", json.dumps(rc, ensure_ascii=False))

    def test_sin_red(self):
        m = motor("telegram_bot_vivo")
        self.red.paginas[self.URL] = (200, {"ok": True})
        m.run(REAL)
        self.sin_red_no_rompe(m)

    def test_seco_no_guarda(self):
        m = motor("telegram_bot_vivo")
        self.red.paginas[self.URL] = (401, {})
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 9. vigilante_ceo
class VigilanteCeo(Base):
    def vig(self, horas, conclusion="success", nombre="Vigilante del CEO"):
        self.api(f"/repos/{CEO}/actions/workflows?per_page=100", {"workflows": [
            {"id": 9, "name": nombre, "path": ".github/workflows/vigilante.yml"}]})
        self.api(f"/repos/{CEO}/actions/workflows/9/runs?per_page=10", {"workflow_runs": [
            {"status": "completed", "conclusion": conclusion, "updated_at": iso(horas), "created_at": iso(horas)}]})

    def test_ciclo(self):
        m = motor("vigilante_ceo")
        self.vig(1)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.vig(8)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.vig(1, "failure")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertTrue(any("falló" in a for a in r["avisos"]))
        self.vig(1, "cancelled")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]))

    def test_sin_datos_y_sin_red(self):
        m = motor("vigilante_ceo")
        self.api(f"/repos/{CEO}/actions/workflows?per_page=100", {"workflows": [{"id": 1, "name": "otro", "path": "a.yml"}]})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.vig(1)
        self.sin_red_no_rompe(m)


# ---------------------------------------------------------------- 10. repos_archivados_o_vacios
class ArchivadosVacios(Base):
    def info(self, repo, archived=False, size=100):
        self.api(f"/repos/ivanjalda/{repo}", {"archived": archived, "size": size})

    def test_ciclo(self):
        m = motor("repos_archivados_o_vacios")
        self.info("alfa")
        self.info("beta", archived=True)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1, []))
        self.info("alfa", size=0)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("vacío", r["avisos"][0])
        self.info("beta")
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en Beta" in a for a in r["avisos"]))

    def test_sin_red_y_seco(self):
        m = motor("repos_archivados_o_vacios")
        self.info("alfa")
        self.info("beta")
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.sin_red_no_rompe(m)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


if __name__ == "__main__":
    unittest.main()
