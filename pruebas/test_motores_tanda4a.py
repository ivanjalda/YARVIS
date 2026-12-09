"""Pruebas de la tanda 4a de motores (10 motores de coordinación y control) con red y archivos simulados.

Se ejecuta con: python3 pruebas/test_motores_tanda4a.py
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
from motores import comun, ejecutar, util_negocio  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 9, 12, 0, tzinfo=dt.timezone.utc)
API = "https://api.github.com"
CEO = "ivanjalda/CEO-Community16"


def iso(horas_atras):
    return (AHORA - dt.timedelta(hours=horas_atras)).strftime("%Y-%m-%dT%H:%M:%SZ")


def motor(nombre):
    ruta = os.path.join(CARPETA, "m_" + nombre + ".py")
    spec = importlib.util.spec_from_file_location("t4a_" + nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Red:
    """Red falsa: url -> (codigo, cuerpo). caida=True hace fallar todo (código 0)."""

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

    def api(self, ruta, cuerpo, codigo=200):
        self.red.paginas[API + ruta] = (codigo, cuerpo)

    def memoria(self, nombre):
        ruta = os.path.join(self.tmp, nombre + "_datos.json")
        if not os.path.exists(ruta):
            return None
        with open(ruta, encoding="utf-8") as f:
            return f.read()

    def sin_red_no_rompe(self, m, ctx=None):
        """Red caída: ok False, sin avisos, detalle claro y la memoria queda igual."""
        antes = self.memoria(m.NOMBRE)
        self.red.caida = True
        r = m.run(ctx or {"seco": False})
        self.red.caida = False
        self.assertFalse(r["ok"], r)
        self.assertEqual(r["avisos"], [])
        self.assertTrue(r["detalle"])
        self.assertLessEqual(len(r["detalle"]), 400)
        self.assertEqual(self.memoria(m.NOMBRE), antes)
        return r


SECO = {"seco": True}
REAL = {"seco": False}


# ---------------------------------------------------------------- 1. commits_recientes
class CommitsRecientes(Base):
    def commit(self, repo, horas):
        self.api(f"/repos/ivanjalda/{repo}/commits?per_page=1", [{"commit": {"committer": {"date": iso(horas)}}}])

    def test_ciclo(self):
        m = motor("commits_recientes")
        self.commit("alfa", 60)  # parado desde el principio: solo línea base
        self.commit("beta", 1)
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertEqual(r["metrica"], 1)
        self.assertIn("alfa", r["detalle"])
        self.commit("beta", 50)
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Beta", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.commit("beta", 2)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertTrue(any("Arreglado en Beta" in a for a in r["avisos"]), r)

    def test_sin_red_y_seco(self):
        m = motor("commits_recientes")
        self.commit("alfa", 1)
        self.commit("beta", 1)
        m.run(REAL)
        self.sin_red_no_rompe(m)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))

    def test_un_repo_sin_leer_se_nombra(self):
        m = motor("commits_recientes")
        self.commit("alfa", 1)
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertIn("beta", r["detalle"])


# ---------------------------------------------------------------- 2. fallos_seguidos
class FallosSeguidos(Base):
    def runs(self, repo, lista):
        self.api(f"/repos/ivanjalda/{repo}/actions/runs?per_page=30", {"workflow_runs": [
            {"name": n, "status": s, "conclusion": c, "created_at": iso(h)} for n, s, c, h in lista]})

    def test_ciclo(self):
        m = motor("fallos_seguidos")
        self.repos("alfa")
        self.runs("alfa", [("CI", "completed", "success", 1)])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.runs("alfa", [("CI", "completed", "failure", 1), ("CI", "completed", "failure", 2),
                           ("CI", "completed", "failure", 3), ("CI", "completed", "success", 4)])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("CI", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.runs("alfa", [("CI", "completed", "success", 1), ("CI", "completed", "failure", 2)])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]))

    def test_casos_que_no_cuentan(self):
        m = motor("fallos_seguidos")
        self.repos("alfa")
        self.runs("alfa", [("CI", "completed", "success", 1)])
        m.run(REAL)
        # 2 fallos, una cancelada (se ignora) y una en curso: no son 3 seguidos
        self.runs("alfa", [("CI", "completed", "failure", 1), ("CI", "in_progress", None, 1),
                           ("CI", "completed", "cancelled", 2), ("CI", "completed", "failure", 3),
                           ("CI", "completed", "success", 4)])
        self.assertEqual(m.run(REAL)["metrica"], 0)
        # cada flujo se cuenta por separado
        self.runs("alfa", [("A", "completed", "failure", 1), ("B", "completed", "failure", 2), ("A", "completed", "failure", 3),
                           ("B", "completed", "success", 4), ("A", "completed", "failure", 5)])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertIn("«A»", r["avisos"][0])

    def test_sin_red(self):
        m = motor("fallos_seguidos")
        self.runs("alfa", [("CI", "completed", "success", 1)])
        self.runs("beta", [("CI", "completed", "success", 1)])
        m.run(REAL)
        self.sin_red_no_rompe(m)
        r = m.run(REAL)  # ahora la API da 404 en los demás repos pero lee alfa y beta
        self.assertTrue(r["ok"])


# ---------------------------------------------------------------- 3. pr_respaldo_sin_revisar
class PrRespaldo(Base):
    def prs(self, repo, lista):
        self.api(f"/repos/ivanjalda/{repo}/pulls?state=open&per_page=50", [
            {"number": n, "title": t, "head": {"ref": r}, "created_at": iso(h)} for n, t, r, h in lista])

    def todo_vacio(self):
        for r in ("YARVIS", "alfa", "beta"):
            self.prs(r, [])

    def test_ciclo_incluye_yarvis(self):
        m = motor("pr_respaldo_sin_revisar")
        self.todo_vacio()
        r = m.run({"seco": False, "repo": "ivanjalda/YARVIS"})
        self.assertTrue(r["ok"])
        self.assertIn("3 repos", r["detalle"])
        self.assertEqual(r["avisos"], [])
        self.prs("YARVIS", [(5, "Cambios de la noche", "gemini-respaldo-5", 30),   # vieja y de respaldo
                            (6, "Otra", "gemini-6", 2),                          # reciente: no cuenta
                            (7, "Normal", "feature/algo", 100),                  # vieja pero no es de respaldo
                            (8, "Arreglo", "media-fix", 100)])                   # «media-» no es «ia-»
        self.prs("alfa", [(9, "Trabajo de Cloudflare", "x", 48)])
        r = m.run({"seco": False, "repo": "ivanjalda/YARVIS"})
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 2)
        self.assertTrue(any("#5" in a for a in r["avisos"]))
        self.assertTrue(any("#9" in a for a in r["avisos"]))
        self.assertEqual(m.run({"seco": False, "repo": "ivanjalda/YARVIS"})["avisos"], [])
        self.todo_vacio()
        r = m.run({"seco": False, "repo": "ivanjalda/YARVIS"})
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]))

    def test_ia_guion_en_rama(self):
        m = motor("pr_respaldo_sin_revisar")
        self.todo_vacio()
        m.run(REAL)
        self.prs("beta", [(1, "Contenido", "ia-contenido", 25)])
        self.assertEqual(m.run(REAL)["metrica"], 1)

    def test_sin_red(self):
        m = motor("pr_respaldo_sin_revisar")
        self.todo_vacio()
        m.run(REAL)
        self.sin_red_no_rompe(m)


# ---------------------------------------------------------------- 4. ramas_sin_pr
class RamasSinPr(Base):
    def rama(self, repo, rama, ahead, prs):
        self.api(f"/repos/ivanjalda/{repo}/compare/main...{rama}", {"ahead_by": ahead})
        self.api(f"/repos/ivanjalda/{repo}/pulls?head=ivanjalda:{rama}&state=open", prs)

    def ramas(self, repo, nombres):
        self.api(f"/repos/ivanjalda/{repo}/branches?per_page=100", [{"name": n} for n in ["main"] + nombres])

    def test_ciclo(self):
        m = motor("ramas_sin_pr")
        self.repos("alfa")
        self.ramas("alfa", [])
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.ramas("alfa", ["nueva", "al-dia", "con-pr"])
        self.rama("alfa", "nueva", 2, [])
        self.rama("alfa", "al-dia", 0, [])
        self.rama("alfa", "con-pr", 3, [{"number": 1}])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("nueva", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.rama("alfa", "nueva", 2, [{"number": 7}])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]))

    def test_rotacion_de_8_repos(self):
        m = motor("ramas_sin_pr")
        nombres = [f"r{i:02d}" for i in range(11)]
        self.repos(*nombres)
        for n in nombres + ["YARVIS"]:
            self.ramas(n, [])
        total = sorted(nombres + ["YARVIS"])  # 12 repos con YARVIS (ctx por defecto)
        r = m.run(REAL)
        pedidos = [u.split("/repos/ivanjalda/")[1].split("/")[0] for u in self.red.pedidas if "/branches" in u]
        self.assertEqual(sorted(pedidos), sorted(total[:8]))
        self.red.pedidas.clear()
        m.run(REAL)
        pedidos = [u.split("/repos/ivanjalda/")[1].split("/")[0] for u in self.red.pedidas if "/branches" in u]
        self.assertEqual(sorted(pedidos), sorted(total[8:] + total[:4]))
        self.assertTrue(r["ok"])

    def test_repo_nuevo_en_la_rotacion_solo_crea_base(self):
        m = motor("ramas_sin_pr")
        self.repos("alfa")
        self.ramas("alfa", [])
        m.run({"seco": False, "repo": "ivanjalda/alfa"})
        self.repos("alfa", "beta")
        self.ramas("beta", ["vieja"])
        self.rama("beta", "vieja", 4, [])
        r = m.run({"seco": False, "repo": "ivanjalda/alfa"})
        self.assertEqual(r["avisos"], [])
        self.assertEqual(r["metrica"], 1)

    def test_sin_red_y_seco(self):
        m = motor("ramas_sin_pr")
        self.repos("alfa")
        self.ramas("alfa", [])
        m.run(REAL)
        self.sin_red_no_rompe(m)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 5. registro_duplicados
class RegistroDuplicados(Base):
    def plan(self, lineas):
        os.makedirs(os.path.join(self.raiz, "noche"), exist_ok=True)
        with open(os.path.join(self.raiz, "noche", "plan.md"), "w", encoding="utf-8") as f:
            f.write("# Plan\n\n## Pendiente\n- cosa\n- cosa\n\n## Registro de la noche\n" + "\n".join(lineas) + "\n\n## Otro\n- fin\n")

    def test_ciclo(self):
        m = motor("registro_duplicados")
        self.plan(["- 08/12 22:00 · DAZMOND · hecho A", "- 08/12 23:00 · Valmont · hecho B"])
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))
        self.plan(["- 08/12 22:00 · DAZMOND · hecho A", "- 08/12 23:00 · Valmont · hecho B", "- 08/12 22:00 · DAZMOND · hecho A"])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("DAZMOND", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.plan(["- 08/12 22:00 · DAZMOND · hecho A", "- 08/12 23:00 · Valmont · hecho B"])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]))

    def test_solo_cuenta_la_seccion_del_registro(self):
        m = motor("registro_duplicados")
        self.plan(["- uno"])
        m.run(REAL)
        self.assertEqual(m.run(REAL)["metrica"], 0)  # «- cosa» repetido está en otra sección

    def test_sin_datos(self):
        m = motor("registro_duplicados")
        r = self.sin_red_no_rompe(m)  # ni archivo en disco ni red
        self.assertIn("noche/plan.md", r["detalle"])
        os.makedirs(os.path.join(self.raiz, "noche"))
        with open(os.path.join(self.raiz, "noche", "plan.md"), "w", encoding="utf-8") as f:
            f.write("# Plan\n\n## Otra cosa\n- x\n")
        r = m.run(REAL)
        self.assertFalse(r["ok"])
        self.assertIsNone(self.memoria(m.NOMBRE))

    def test_lee_de_github_si_no_hay_archivo(self):
        m = motor("registro_duplicados")
        txt = "## Registro de la noche\n- a\n- a\n"
        self.api("/repos/ivanjalda/YARVIS/contents/noche/plan.md?ref=main", {"content": base64.b64encode(txt.encode()).decode()})
        os.environ["GH_TOKEN"] = "x"
        self.addCleanup(os.environ.pop, "GH_TOKEN", None)
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 1)


# ---------------------------------------------------------------- 6. plan_ceo_pendiente
class PlanCeo(Base):
    def plan(self, texto):
        self.api(f"/repos/{CEO}/contents/PLAN-CEO.md", {"content": base64.b64encode(texto.encode()).decode()})

    def test_ciclo(self):
        m = motor("plan_ceo_pendiente")
        self.plan("# Plan\n- Punto uno ✅\n- Punto dos\n- [x] Punto tres\n- [ ] Punto cuatro\n1. Punto cinco HECHO\n")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(r["avisos"], [])  # primera pasada: solo línea base
        self.plan("# Plan\n- Punto uno ✅\n- Punto dos\n- Punto seis nuevo\n- [ ] Punto cuatro\n")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 3)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Punto seis nuevo", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])

    def test_terminar_puntos_no_avisa(self):
        m = motor("plan_ceo_pendiente")
        self.plan("- A\n- B\n")
        m.run(REAL)
        self.plan("- A ✅\n- B hecho\n")
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))

    def test_sin_red_y_sin_archivo(self):
        m = motor("plan_ceo_pendiente")
        self.plan("- A\n")
        m.run(REAL)
        self.sin_red_no_rompe(m)
        self.red.paginas.clear()
        r = m.run(REAL)
        self.assertFalse(r["ok"])


# ---------------------------------------------------------------- 7. informe_ceo_fresco
class InformeCeo(Base):
    def informe(self, horas):
        self.api(f"/repos/{CEO}/commits?per_page=1&path=estado/INFORME.md", [{"commit": {"committer": {"date": iso(horas)}}}])

    def test_ciclo(self):
        m = motor("informe_ceo_fresco")
        self.informe(10)  # ya viejo en la primera pasada: solo línea base
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertEqual(r["metrica"], 10.0)
        self.informe(1)
        r = m.run(REAL)
        self.assertTrue(any("vuelve a estar al día" in a for a in r["avisos"]), r)
        self.informe(4)
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("4 horas", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])

    def test_limite_3_horas(self):
        m = motor("informe_ceo_fresco")
        self.informe(1)
        m.run(REAL)
        self.informe(2.9)
        self.assertEqual(m.run(REAL)["avisos"], [])

    def test_sin_red_y_seco(self):
        m = motor("informe_ceo_fresco")
        self.informe(1)
        m.run(REAL)
        self.sin_red_no_rompe(m)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 8, 9 y 10. motores sin red
class SinRed(Base):
    def estado(self, nombre, **campos):
        comun.guardar_json(os.path.join(self.tmp, nombre + ".json"), dict(nombre=nombre, **campos))

    def hist(self, *oks):
        return [{"t": "x", "ok": o, "metrica": 0} for o in oks]

    def sin_peticiones(self):
        self.assertEqual(self.red.pedidas, [], "este motor no debe usar la red")

    # 8
    def test_lentos(self):
        m = motor("motores_lentos")
        self.estado("uno", segundos=5.0)
        self.estado("dos", segundos=70.0)  # lento ya en la primera pasada: línea base
        self.estado("uno_datos_x", otra=1)
        comun.guardar_json(os.path.join(self.tmp, "uno_datos.json"), {"segundos": 999})
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual((r["metrica"], r["avisos"]), (1, []))
        self.assertIn("dos", r["detalle"])
        self.estado("uno", segundos=61.0)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("uno", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.estado("uno", segundos=2.0)
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en uno" in a for a in r["avisos"]))
        self.sin_peticiones()

    def test_lentos_sin_datos(self):
        m = motor("motores_lentos")
        r = m.run(REAL)
        self.assertTrue(r["ok"])  # sin datos todavía: no es un fallo
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.estado("sin_tiempo", ok=True)
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.sin_peticiones()

    # 9
    def test_intermitentes(self):
        m = motor("motores_intermitentes")
        self.estado("estable", historial=self.hist(True, True, True, True))
        self.estado("raro", historial=self.hist(True, False, True, False))  # 3 cambios: línea base
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual((r["metrica"], r["avisos"]), (1, []))
        self.estado("estable", historial=self.hist(True, False, True, False, True))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("estable", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.estado("estable", historial=self.hist(False, False, False, True, True))
        r = m.run(REAL)
        self.assertTrue(any("Arreglado en estable" in a for a in r["avisos"]))
        self.sin_peticiones()

    def test_intermitentes_solo_ultimas_10(self):
        m = motor("motores_intermitentes")
        self.estado("viejo", historial=self.hist(True, False, True, False, True, False) + self.hist(*[True] * 10))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.estado("dos_cambios", historial=self.hist(True, False, True))
        self.assertEqual(m.run(REAL)["metrica"], 0)

    def test_intermitentes_sin_datos(self):
        m = motor("motores_intermitentes")
        self.estado("sin_hist", segundos=1)
        r = m.run(REAL)
        self.assertTrue(r["ok"])  # sin datos todavía: no es un fallo
        self.assertEqual(r["metrica"], 0)
        self.assertEqual(r["avisos"], [])
        self.assertIsNone(self.memoria(m.NOMBRE))

    # 10
    def avisos_enviados(self, recientes, viejos=0):
        reg = {f"r{i}": iso(i % 20 * 0.5) for i in range(recientes)}
        reg.update({f"v{i}": iso(30 + i) for i in range(viejos)})
        comun.guardar_json(os.path.join(self.tmp, "_avisos.json"), reg)

    def test_volumen(self):
        m = motor("volumen_avisos")
        self.avisos_enviados(10, 5)
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual((r["metrica"], r["avisos"]), (10, []))
        self.avisos_enviados(25, 40)  # justo 25: no pasa
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.avisos_enviados(26, 3)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 26)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("agrupar", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.avisos_enviados(4)
        r = m.run(REAL)
        self.assertTrue(any("ritmo tranquilo" in a for a in r["avisos"]), r)
        self.sin_peticiones()

    def test_volumen_sin_datos(self):
        m = motor("volumen_avisos")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))
        self.assertIsNone(self.memoria(m.NOMBRE))
        with open(os.path.join(self.tmp, "_avisos.json"), "w") as f:
            f.write("esto no es json")
        r = m.run(REAL)
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertIsNone(self.memoria(m.NOMBRE))

    def test_volumen_seco_no_guarda(self):
        m = motor("volumen_avisos")
        self.avisos_enviados(30)
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- contrato de los 10 motores
class Contrato(unittest.TestCase):
    NOMBRES = ["commits_recientes", "fallos_seguidos", "pr_respaldo_sin_revisar", "ramas_sin_pr", "registro_duplicados",
               "plan_ceo_pendiente", "informe_ceo_fresco", "motores_lentos", "motores_intermitentes", "volumen_avisos"]
    HORAS = [6, 3, 6, 12, 12, 12, 1, 6, 12, 6]

    def test_campos(self):
        for n, h in zip(self.NOMBRES, self.HORAS):
            with self.subTest(motor=n):
                m = motor(n)
                self.assertEqual(m.NOMBRE, n)
                self.assertTrue(m.FUNCION and m.METRICA)
                self.assertEqual(m.CADA_HORAS, h)
                self.assertTrue(callable(m.run))

    def test_sin_urllib_directo_ni_getupdates(self):
        for n in self.NOMBRES:
            with self.subTest(motor=n):
                with open(os.path.join(CARPETA, f"m_{n}.py"), encoding="utf-8") as f:
                    t = f.read()
                self.assertNotIn("urllib.request", t)
                self.assertNotIn("getUpdates", t)

    def test_ejecutar_los_carga_sin_errores(self):
        motores, errores = ejecutar.cargar(CARPETA)
        self.assertEqual(errores, [])
        cargados = {m.NOMBRE for m in motores}
        self.assertTrue(set(self.NOMBRES) <= cargados)


if __name__ == "__main__":
    unittest.main()
