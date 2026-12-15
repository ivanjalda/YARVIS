"""Pruebas de la tanda 7e de motores (10 motores de calidad y coordinación de YARVIS) con archivos y red simulados.

Se ejecuta con: python3 pruebas/test_motores_tanda7e.py
No hace ninguna petición de verdad: todo pasa por una red falsa y carpetas temporales.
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
from motores import comun, ejecutar, util_negocio  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 9, 12, 0, tzinfo=dt.timezone.utc)
API = "https://api.github.com"
REAL = {"seco": False}
SECO = {"seco": True}
NUEVOS = ["funcion_duplicada", "pasada_tiempo_total", "estados_huerfanos", "huecos_historial", "cupo_github",
          "cola_runs_yarvis", "autorizaciones_duplicadas", "cola_numeros_repetidos", "registro_fechas_futuras",
          "propuestas_viejas"]


def iso(horas_atras):
    return (AHORA - dt.timedelta(hours=horas_atras)).strftime("%Y-%m-%dT%H:%M:%SZ")


def motor(nombre):
    spec = importlib.util.spec_from_file_location("t7e_" + nombre, os.path.join(CARPETA, "m_" + nombre + ".py"))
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


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.raiz = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.addCleanup(shutil.rmtree, self.raiz, True)
        viejo = (comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_negocio.repos, os.environ.get("GH_TOKEN"))
        self.addCleanup(self._restaurar, viejo)
        os.environ.pop("GH_TOKEN", None)
        comun.ESTADO, comun.RAIZ = self.tmp, self.raiz
        self.red = Red()
        comun.http_json = self.red.http_json
        comun.ahora = lambda: AHORA

    @staticmethod
    def _restaurar(v):
        comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_negocio.repos, token = v
        if token is not None:
            os.environ["GH_TOKEN"] = token

    def api(self, ruta, cuerpo, codigo=200):
        self.red.paginas[API + ruta] = (codigo, cuerpo)

    def escribir(self, rel, texto):
        p = os.path.join(self.raiz, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(texto)

    def borrar(self, rel):
        os.remove(os.path.join(self.raiz, rel))

    def estado(self, nombre, **campos):
        d = {"nombre": nombre}
        d.update(campos)
        comun.guardar_json(os.path.join(self.tmp, nombre + ".json"), d)

    def memoria(self, nombre):
        ruta = os.path.join(self.tmp, nombre + "_datos.json")
        if not os.path.exists(ruta):
            return None
        with open(ruta, encoding="utf-8") as f:
            return f.read()

    def contrato(self, m, cada):
        self.assertTrue(m.NOMBRE and m.FUNCION and m.METRICA)
        self.assertEqual(m.CADA_HORAS, cada)
        self.assertTrue(callable(m.run))

    def ciclo(self, m, bueno, malo, avisa_texto=None, metrica_ok=0):
        """bueno() y malo() preparan los datos. Línea base, aviso nuevo, sin repetir y arreglado."""
        bueno()
        r = m.run(REAL)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["avisos"], [])
        self.assertLessEqual(len(r["detalle"]), 400)
        malo()
        r = m.run(REAL)
        self.assertTrue(r["ok"], r)
        self.assertEqual(len(r["avisos"]), 1, r)
        if avisa_texto:
            self.assertIn(avisa_texto, r["avisos"][0])
        self.assertLessEqual(len(r["detalle"]), 400)
        self.assertGreaterEqual(r["metrica"], 1)
        r = m.run(REAL)
        self.assertEqual(r["avisos"], [])
        bueno()
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Arreglado", r["avisos"][0])
        self.assertEqual(r["metrica"], metrica_ok)
        self.assertEqual(m.run(REAL)["avisos"], [])

    def seco_no_escribe(self, m):
        self.assertTrue(m.run(SECO)["ok"])
        self.assertIsNone(self.memoria(m.NOMBRE))


def motor_py(base, nombre, funcion):
    return f'NOMBRE = "{nombre}"\nFUNCION = "{funcion}"\nMETRICA = "x"\nCADA_HORAS = 1\ndef run(ctx):\n    return {{}}\n'


# ---------------------------------------------------------------- carga
class Carga(unittest.TestCase):
    def test_160_motores_cargan(self):
        motores, errores = ejecutar.cargar(CARPETA)
        self.assertEqual(errores, [])
        self.assertGreaterEqual(len(motores), 160)
        nombres = {m.NOMBRE for m in motores}
        for n in NUEVOS:
            self.assertIn(n, nombres)
            self.assertTrue(os.path.exists(os.path.join(CARPETA, "m_" + n + ".py")))


# ---------------------------------------------------------------- 1
class FuncionDuplicada(Base):
    def poner(self, a, b):
        self.escribir("motores/m_uno.py", motor_py(0, "uno", a))
        self.escribir("motores/m_dos.py", motor_py(0, "dos", b))

    def test_ciclo(self):
        m = motor("funcion_duplicada")
        self.contrato(m, 24)
        self.ciclo(m, lambda: self.poner("Mira las webs de los negocios", "Revisa los repositorios de pagos"),
                   lambda: self.poner("Mira las webs de los negocios y avisa", "Mira las webs de los negocios y avisa."),
                   "dos y uno")

    def test_mayusculas_no_cuentan(self):
        m = motor("funcion_duplicada")
        self.poner("Mira las Webs de los Negocios", "mira las webs de los negocios")
        m.run(REAL)
        self.assertEqual(m.run(REAL)["metrica"], 1)

    def test_sin_datos_y_seco(self):
        m = motor("funcion_duplicada")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.poner("Mira las webs", "Mira las webs")
        self.seco_no_escribe(m)


# ---------------------------------------------------------------- 2
class PasadaTiempoTotal(Base):
    def poner(self, seg_b):
        self.estado("a", ultima=iso(0.5), segundos=600)
        self.estado("b", ultima=iso(1), segundos=seg_b)
        self.estado("viejo", ultima=iso(5), segundos=9000)  # fuera de las 2 h

    def test_ciclo(self):
        m = motor("pasada_tiempo_total")
        self.contrato(m, 2)
        self.ciclo(m, lambda: self.poner(600), lambda: self.poner(2000), "minutos", metrica_ok=20)

    def test_metrica_y_umbral_justo(self):
        m = motor("pasada_tiempo_total")
        self.poner(1800)  # 2400 s = 40 min: no pasa
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 40)
        self.assertEqual(r["avisos"], [])

    def test_sin_datos_y_seco(self):
        m = motor("pasada_tiempo_total")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.poner(100)
        self.seco_no_escribe(m)


# ---------------------------------------------------------------- 3
class EstadosHuerfanos(Base):
    def setUp(self):
        super().setUp()
        self.escribir("motores/m_vivo.py", motor_py(0, "vivo", "x"))
        self.estado("vivo", ultima=iso(1))
        comun.guardar_json(os.path.join(self.tmp, "_avisos.json"), {})
        comun.guardar_json(os.path.join(self.tmp, "vivo_datos.json"), {})
        comun.guardar_json(os.path.join(self.tmp, "resumen.json"), {})

    def test_ciclo(self):
        m = motor("estados_huerfanos")
        self.contrato(m, 24)
        ruta = os.path.join(self.tmp, "muerto.json")

        def malo():
            comun.guardar_json(ruta, {"nombre": "muerto"})

        self.ciclo(m, lambda: os.path.exists(ruta) and os.remove(ruta), malo, "muerto")

    def test_ignora_datos_y_guion_bajo(self):
        m = motor("estados_huerfanos")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertIn("1 estados", r["detalle"])

    def test_sin_motores_y_seco(self):
        self.borrar("motores/m_vivo.py")
        m = motor("estados_huerfanos")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.escribir("motores/m_vivo.py", motor_py(0, "vivo", "x"))
        self.seco_no_escribe(m)


# ---------------------------------------------------------------- 4
class HuecosHistorial(Base):
    def hist(self, horas):
        return [{"t": iso(h), "ok": True, "metrica": 0} for h in horas]

    def poner(self, horas):
        self.estado("lento", cada_horas=2, historial=self.hist(horas))
        self.estado("diario", cada_horas=24, historial=self.hist([100, 76, 52, 28, 4]))

    def test_ciclo(self):
        m = motor("huecos_historial")
        self.contrato(m, 12)
        self.ciclo(m, lambda: self.poner([30, 26, 22, 18, 14, 10, 6, 2]),
                   lambda: self.poner([60, 40, 22, 18, 14, 10, 6, 2]), "lento")

    def test_minimo_6_horas_y_limite(self):
        m = motor("huecos_historial")
        self.poner([30, 24, 18, 12, 6, 0])  # huecos de 6 h: justo el mínimo, no se marca
        self.assertEqual(m.run(REAL)["metrica"], 0)

    def test_hueco_antiguo_no_cuenta(self):
        m = motor("huecos_historial")
        self.poner([400, 300, 200, 196, 192, 188])  # el hueco acaba hace más de 7 días
        self.assertEqual(m.run(REAL)["metrica"], 0)

    def test_detalle_5_peores_y_sin_datos(self):
        m = motor("huecos_historial")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertIsNone(self.memoria(m.NOMBRE))
        for i in range(7):
            self.estado(f"m{i}", cada_horas=1, historial=self.hist([100 - i, 50 - i, 2]))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 7)
        self.assertEqual(r["detalle"].count(" h)"), 5)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        self.seco_no_escribe(m)


# ---------------------------------------------------------------- 5
class CupoGithub(Base):
    def cupo(self, resto, limite=5000):
        self.api("/rate_limit", {"resources": {"core": {"limit": limite, "remaining": resto}}})

    def test_ciclo(self):
        m = motor("cupo_github")
        self.contrato(m, 2)
        self.ciclo(m, lambda: self.cupo(4000), lambda: self.cupo(120), "120", metrica_ok=4000)

    def test_metrica_y_cupo_sin_clave(self):
        m = motor("cupo_github")
        self.cupo(4000)
        self.assertEqual(m.run(REAL)["metrica"], 4000)
        self.cupo(30, limite=60)  # cupo sin clave: no se marca
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 30)
        self.assertEqual(r["avisos"], [])

    def test_red_caida_y_seco(self):
        m = motor("cupo_github")
        self.cupo(4000)
        m.run(REAL)
        antes = self.memoria(m.NOMBRE)
        self.red.caida = True
        r = m.run(REAL)
        self.red.caida = False
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertEqual(self.memoria(m.NOMBRE), antes)
        self.assertLessEqual(len(r["detalle"]), 400)
        self.api("/rate_limit", "raro")
        self.assertFalse(m.run(REAL)["ok"])


# ---------------------------------------------------------------- 6
class ColaRuns(Base):
    def runs(self, cola, marcha):
        self.api("/repos/ivanjalda/YARVIS/actions/runs?status=queued&per_page=1", {"total_count": cola})
        self.api("/repos/ivanjalda/YARVIS/actions/runs?status=in_progress&per_page=1", {"total_count": marcha})

    def test_ciclo(self):
        m = motor("cola_runs_yarvis")
        self.contrato(m, 2)
        self.ciclo(m, lambda: self.runs(1, 2), lambda: self.runs(3, 3), "6", metrica_ok=3)

    def test_limite_justo(self):
        m = motor("cola_runs_yarvis")
        self.runs(2, 2)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 4)
        self.assertEqual(r["avisos"], [])

    def test_red_caida_sin_datos_y_seco(self):
        m = motor("cola_runs_yarvis")
        self.runs(0, 0)
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)
        antes = self.memoria(m.NOMBRE)
        self.red.caida = True
        r = m.run(REAL)
        self.red.caida = False
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertEqual(self.memoria(m.NOMBRE), antes)
        self.red.paginas.clear()
        self.assertFalse(m.run(REAL)["ok"])
        self.runs(9, 9)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        self.seco_no_escribe(m)


# ---------------------------------------------------------------- 7
AUT_BUENA = "# Autorizaciones\n1. **SportEVLab · fusionar PR** · pendiente\n2. **DAZMOND · Merchant** · pendiente\n## Hecho\n- ✅ uno\n"
AUT_MALA = AUT_BUENA.replace("## Hecho", "3. **Sportevlab · Fusionar  PR** · otra vez\n## Hecho")


class AutorizacionesDuplicadas(Base):
    def test_ciclo(self):
        m = motor("autorizaciones_duplicadas")
        self.contrato(m, 12)
        self.ciclo(m, lambda: self.escribir("noche/autorizaciones.md", AUT_BUENA),
                   lambda: self.escribir("noche/autorizaciones.md", AUT_MALA), "1, 3")

    def test_sin_negrita_ni_hechos_no_cuentan(self):
        m = motor("autorizaciones_duplicadas")
        self.escribir("noche/autorizaciones.md",
                      "# A\n1. Uno · x\n2. Uno · y\n3. **Dos** · z\n## Hecho\n- **Dos** hecho\n- **Dos** hecho\n")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertEqual(r["avisos"], [])

    def test_red_caida_sin_puntos_y_seco(self):
        m = motor("autorizaciones_duplicadas")
        antes = self.memoria(m.NOMBRE)
        self.red.caida = True
        r = m.run(REAL)
        self.red.caida = False
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertEqual(self.memoria(m.NOMBRE), antes)
        self.escribir("noche/autorizaciones.md", "# Sin puntos\n")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)
        self.escribir("noche/autorizaciones.md", AUT_MALA)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        self.seco_no_escribe(m)


# ---------------------------------------------------------------- 8
def plan(filas, extra=""):
    cuerpo = "".join(f"| {i} | {t} | repo | hecho |\n" for i, t in filas)
    return "# Plan\n## Cola (orden)\n| # | Negocio | Repositorio | Estado |\n|---|---|---|---|\n" + cuerpo + extra


class ColaNumeros(Base):
    def test_ciclo(self):
        m = motor("cola_numeros_repetidos")
        self.contrato(m, 12)
        self.ciclo(m, lambda: self.escribir("noche/plan.md", plan([("1", "A"), ("2", "B")])),
                   lambda: self.escribir("noche/plan.md", plan([("1", "A"), ("2", "B"), ("2", "C")])), "2")

    def test_sin_tabla_red_caida_y_seco(self):
        m = motor("cola_numeros_repetidos")
        self.escribir("noche/plan.md", "# Plan\nnada\n")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.borrar("noche/plan.md")
        self.red.caida = True
        r = m.run(REAL)
        self.red.caida = False
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.escribir("noche/plan.md", plan([("1", "A"), ("1", "B")]))
        self.seco_no_escribe(m)


# ---------------------------------------------------------------- 9
def registro(*lineas):
    return "# Plan\n## Registro de la noche\n" + "".join(f"- {l}\n" for l in lineas) + "## Otra\n- 31/12 23:59 · X · no cuenta\n"


class RegistroFuturas(Base):
    # AHORA = 09/12 12:00 UTC = 13:00 en Madrid
    def test_ciclo(self):
        m = motor("registro_fechas_futuras")
        self.contrato(m, 6)
        self.ciclo(m, lambda: self.escribir("noche/plan.md", registro("09/12 12:30 · DAZMOND · hecho", "09/12 13:20 · Valmont · ok")),
                   lambda: self.escribir("noche/plan.md", registro("09/12 12:30 · DAZMOND · hecho", "09/12 15:00 · Valmont · reloj mal")),
                   "09/12 15:00")

    def test_tolerancia_30_min(self):
        m = motor("registro_fechas_futuras")
        self.escribir("noche/plan.md", registro("09/12 13:30 · DAZMOND · justo"))
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.escribir("noche/plan.md", registro("09/12 13:31 · DAZMOND · pasa"))
        self.assertEqual(m.run(REAL)["metrica"], 1)

    def test_fin_de_ano_no_marca(self):
        m = motor("registro_fechas_futuras")
        comun.ahora = lambda: dt.datetime(2027, 1, 2, 12, 0, tzinfo=dt.timezone.utc)
        self.escribir("noche/plan.md", registro("31/12 23:00 · DAZMOND · del año pasado"))
        self.assertEqual(m.run(REAL)["metrica"], 0)

    def test_sin_datos_red_caida_y_seco(self):
        m = motor("registro_fechas_futuras")
        self.escribir("noche/plan.md", "# Plan\n## Registro de la noche\n- sin fecha · X · y\n")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.borrar("noche/plan.md")
        self.red.caida = True
        r = m.run(REAL)
        self.red.caida = False
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.escribir("noche/plan.md", registro("09/12 20:00 · DAZMOND · futuro"))
        self.seco_no_escribe(m)


# ---------------------------------------------------------------- 10
def propuesta(estado):
    return f"# Propuesta · DAZMOND · revision\n\n- Hecha por: IA de respaldo **Groq**\n- Estado: **{estado}** — Claude\n"


class PropuestasViejas(Base):
    # AHORA = 09/12 12:00 UTC = 13:00 Madrid; 48 h antes = 07/12 13:00 Madrid
    def poner(self, estado):
        self.escribir("noche/propuestas/2026-12-07/0900-dazmond-revision.md", propuesta(estado))
        self.escribir("noche/propuestas/2026-12-09/1100-valmont-revision.md", propuesta("SIN REVISAR"))  # reciente

    def test_ciclo(self):
        m = motor("propuestas_viejas")
        self.contrato(m, 6)
        self.ciclo(m, lambda: self.poner("REVISADA"), lambda: self.poner("SIN REVISAR"), "0900-dazmond")

    def test_justo_dentro_de_48_h_y_marcadas(self):
        m = motor("propuestas_viejas")
        self.escribir("noche/propuestas/2026-12-07/1400-a-revision.md", propuesta("SIN REVISAR"))
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.escribir("noche/propuestas/2026-12-06/0900-b-revision.md", propuesta("SIN REVISAR"))
        self.assertEqual(m.run(REAL)["metrica"], 1)
        self.escribir("respaldo/revisadas.json", json.dumps(["noche/propuestas/2026-12-06/0900-b-revision.md"]))
        self.assertEqual(m.run(REAL)["metrica"], 0)

    def test_detalle_5_mas_viejas(self):
        m = motor("propuestas_viejas")
        for d in range(1, 8):
            self.escribir(f"noche/propuestas/2026-12-0{d}/0800-x{d}-revision.md", propuesta("SIN REVISAR"))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 7)
        self.assertEqual(r["detalle"].count(".md"), 5)
        self.assertIn("2026-12-01", r["detalle"])
        self.assertNotIn("2026-12-06", r["detalle"])
        self.assertLessEqual(len(r["detalle"]), 400)

    def test_sin_datos_y_seco(self):
        m = motor("propuestas_viejas")
        r = m.run(REAL)
        self.assertTrue(r["ok"])
        self.assertEqual(r["metrica"], 0)
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.escribir("noche/propuestas/LEEME.md", "leeme")
        self.poner("SIN REVISAR")
        self.seco_no_escribe(m)


if __name__ == "__main__":
    unittest.main()
