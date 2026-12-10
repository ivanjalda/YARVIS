"""Pruebas de la tanda 6e de motores (10 motores de autocontrol) con archivos y red simulados.

Se ejecuta con: python3 pruebas/test_motores_tanda6e.py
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
from motores import comun, negocios, util_negocio  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 9, 12, 0, tzinfo=dt.timezone.utc)
API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com/"
SECO = {"seco": True}
REAL = {"seco": False}
NUEVOS = {"disponibilidad_7d": 24, "lentitud_tendencia": 24, "metrica_anomala": 12, "motores_sin_ejecutar": 6,
          "avisos_repetidos": 24, "total_motores": 6, "kits_en_seco": 24, "autorizaciones_por_negocio": 24,
          "estado_tamano": 24, "pruebas_cobertura": 24}


def motor(nombre):
    ruta = os.path.join(CARPETA, "m_" + nombre + ".py")
    spec = importlib.util.spec_from_file_location("t6e_" + nombre, ruta)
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
        viejo = (comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_negocio.repos, negocios.NEGOCIOS,
                 os.environ.get("GH_TOKEN"))
        self.addCleanup(self._restaurar, viejo)
        os.environ.pop("GH_TOKEN", None)
        comun.ESTADO, comun.RAIZ = self.tmp, self.raiz
        self.red = Red()
        comun.http_json = self.red.http_json
        self.t = AHORA
        comun.ahora = lambda: self.t
        self.repos("alfa", "beta")

    @staticmethod
    def _restaurar(v):
        comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_negocio.repos, negocios.NEGOCIOS, token = v
        if token is not None:
            os.environ["GH_TOKEN"] = token

    # ----- utilidades
    def repos(self, *nombres):
        util_negocio.repos = lambda: [{"nombre": n.capitalize(), "repo": "ivanjalda/" + n, "dominio": None} for n in nombres]

    def iso(self, horas_atras=0):
        return (self.t - dt.timedelta(hours=horas_atras)).strftime("%Y-%m-%dT%H:%M:%SZ")

    def avanzar(self, **kw):
        self.t += dt.timedelta(**kw)

    def estado(self, nombre, metricas=None, cada=1, ultima_horas=0, oks=None, paso_h=1):
        """Escribe <nombre>.json con un historial: la última pasada es la más reciente."""
        metricas = metricas or []
        n = len(metricas)
        hist = [{"t": self.iso(ultima_horas + (n - 1 - i) * paso_h), "ok": True if oks is None else oks[i], "metrica": m}
                for i, m in enumerate(metricas)]
        est = {"nombre": nombre, "cada_horas": cada, "ultima": self.iso(ultima_horas), "ok": True,
               "metrica": metricas[-1] if metricas else None, "historial": hist}
        comun.guardar_json(os.path.join(self.tmp, nombre + ".json"), est)

    def escribir(self, ruta, texto):
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)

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

    def sin_pedir_red(self, m, ctx=REAL):
        """Estos motores leen archivos: con la red caída funcionan igual y no piden nada."""
        self.red.caida = True
        r = m.run(ctx)
        self.red.caida = False
        self.assertEqual(self.red.pedidas, [])
        return r

    def forma(self, r):
        self.assertEqual(set(r), {"ok", "metrica", "detalle", "avisos"})
        self.assertLessEqual(len(r["detalle"]), 400)


# ---------------------------------------------------------------- reglas generales
class General(unittest.TestCase):
    def test_contrato_y_reglas(self):
        for nombre, cada in NUEVOS.items():
            ruta = os.path.join(CARPETA, "m_" + nombre + ".py")
            with open(ruta, encoding="utf-8") as f:
                txt = f.read()
            m = motor(nombre)
            self.assertEqual(m.NOMBRE, nombre)
            self.assertEqual(m.CADA_HORAS, cada)
            self.assertTrue(m.FUNCION and m.METRICA and callable(m.run))
            self.assertNotIn("urllib", txt, nombre)
            self.assertNotIn("getUpdates", txt, nombre)
            self.assertNotIn("TOKEN", txt, nombre)


# ---------------------------------------------------------------- 1. disponibilidad_7d
class Disponibilidad(Base):
    def webs(self, metricas, paso_h=1):
        self.estado("webs_vivas", metricas, paso_h=paso_h)

    def test_ciclo(self):
        m = motor("disponibilidad_7d")
        self.contrato(m, 24)
        self.webs([16] * 10)
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 100, []))
        self.webs([16, 16, 14, 16, 16, 14, 16, 14, 16, 16])  # 70 %
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 70)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("70 %", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])  # sin repetir
        self.avanzar(days=8)  # las pasadas malas ya son viejas
        self.webs([16] * 10)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 100)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertTrue(r["avisos"][0].startswith("Arreglado"))

    def test_conservador_sin_datos_y_red_caida(self):
        m = motor("disponibilidad_7d")
        r = m.run(REAL)  # sin archivo
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.webs([16, 10, 16])  # pocas pasadas: no se juzga
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.estado("webs_vivas", [16, 16, 0, 0, 16, 16, 16, 16], oks=[True, True, False, False, True, True, True, True])
        r = self.sin_pedir_red(m)  # las pasadas con ok False (sin conexión del ejecutor) no cuentan
        self.assertEqual((r["ok"], r["metrica"]), (True, 100))

    def test_modo_seco_no_guarda(self):
        m = motor("disponibilidad_7d")
        self.webs([16, 14, 14, 14, 14, 14, 14, 14])
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))

    def test_usa_tambien_los_datos(self):
        m = motor("disponibilidad_7d")
        self.webs([16] * 3)
        comun.guardar_json(os.path.join(self.tmp, "webs_vivas_datos.json"), {"historial": [
            {"t": self.iso(24 + i), "ok": True, "metrica": 16} for i in range(5)]})
        self.assertIn("100", m.run(REAL)["detalle"])
        self.assertEqual(m.run(REAL)["metrica"], 100)


# ---------------------------------------------------------------- 2. lentitud_tendencia
class Lentitud(Base):
    def test_ciclo(self):
        m = motor("lentitud_tendencia")
        self.contrato(m, 24)
        self.estado("velocidad", [1, 1, 2, 1, 1, 1, 1])
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.estado("velocidad", [1, 1, 2, 1, 1, 1, 5])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("5", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.estado("velocidad", [1, 1, 2, 1, 1, 1, 5, 1])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(r["avisos"][0].startswith("Arreglado"))

    def test_en_la_duda_no_marca(self):
        m = motor("lentitud_tendencia")
        r = m.run(REAL)  # sin estado
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.estado("velocidad", [1, 1, 5])  # historial corto
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.estado("velocidad", [0, 0, 0, 0, 0, 0, 5])  # mediana 0: no se juzga
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.estado("velocidad", [1, 1, 1, 1, 1, 1, 2])  # justo el doble: no pasa
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.estado("velocidad", [1, 1, 1, 1, 1, 1, 9], oks=[True] * 6 + [False])  # última pasada fallida
        antes = self.memoria(m.NOMBRE)
        r = self.sin_pedir_red(m)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertEqual(self.memoria(m.NOMBRE), antes)  # no se juzga: no se toca la memoria


# ---------------------------------------------------------------- 3. metrica_anomala
class MetricaAnomala(Base):
    def test_ciclo(self):
        m = motor("metrica_anomala")
        self.contrato(m, 12)
        self.estado("uno", [2, 2, 2, 2, 2, 2, 3])
        self.estado("dos", [5, 5, 5, 5, 5, 5, 5])
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.estado("uno", [2, 2, 2, 2, 2, 2, 10])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("«uno»", r["avisos"][0])
        self.assertIn("uno", r["detalle"])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.estado("uno", [2, 2, 2, 2, 2, 2, 10, 2])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(r["avisos"][0].startswith("Arreglado"))

    def test_detalle_con_los_5_mayores(self):
        m = motor("metrica_anomala")
        for i in range(7):
            self.estado(f"m{i}", [1] * 6 + [4 + i])
        r = m.run(SECO)
        self.assertEqual(r["metrica"], 7)
        self.assertLessEqual(len(r["detalle"]), 400)
        for i in range(2, 7):
            self.assertIn(f"m{i} ", r["detalle"])
        self.assertNotIn("m0 ", r["detalle"])
        self.assertNotIn("m1 ", r["detalle"])

    def test_requisitos_minimos(self):
        m = motor("metrica_anomala")
        self.assertEqual(m.run(REAL)["metrica"], 0)  # sin estados
        self.estado("corto", [1, 1, 1, 1, 50])  # solo 4 previas
        self.estado("cero", [0, 0, 0, 0, 0, 0, 50])  # mediana 0
        self.estado("justo", [1, 1, 1, 1, 1, 3])  # exactamente 3 veces
        self.estado("fallo", [1, 1, 1, 1, 1, 1, 50], oks=[True] * 6 + [False])
        os.makedirs(self.tmp, exist_ok=True)
        comun.guardar_json(os.path.join(self.tmp, "_avisos.json"), {"x": "y"})
        comun.guardar_json(os.path.join(self.tmp, "resumen.json"), {"total": 1})
        r = self.sin_pedir_red(m, SECO)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 4. motores_sin_ejecutar
class SinEjecutar(Base):
    def test_ciclo(self):
        m = motor("motores_sin_ejecutar")
        self.contrato(m, 6)
        self.estado("a", [1], cada=1, ultima_horas=2)
        self.estado("b", [1], cada=24, ultima_horas=50)
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.estado("a", [1], cada=1, ultima_horas=7)  # más de 6 h
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("«a»", r["avisos"][0])
        self.assertIn("a (7 h)", r["detalle"])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.estado("a", [1], cada=1, ultima_horas=1)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(r["avisos"][0].startswith("Arreglado"))

    def test_minimo_6h_tres_veces_y_motores_borrados(self):
        m = motor("motores_sin_ejecutar")
        self.estado("rapido", [1], cada=1, ultima_horas=5.5)  # cada 1 h: el mínimo es 6 h
        self.estado("lento", [1], cada=24, ultima_horas=72)  # justo 3 veces: no pasa
        self.estado("raro", [1], cada=0, ultima_horas=900)  # intervalo sin sentido: no se juzga
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.estado("lento", [1], cada=24, ultima_horas=73)
        self.assertEqual(m.run(REAL)["metrica"], 1)
        # con carpeta de motores conocida, el estado de un motor borrado no cuenta
        self.escribir(os.path.join(self.raiz, "motores", "m_rapido.py"), "")
        r = self.sin_pedir_red(m, SECO)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))

    def test_sin_datos(self):
        m = motor("motores_sin_ejecutar")
        r = self.sin_pedir_red(m)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 5. avisos_repetidos
class AvisosRepetidos(Base):
    def registro(self, **claves):
        comun.guardar_json(os.path.join(self.tmp, "_avisos.json"), claves)

    def test_ciclo_por_dias(self):
        m = motor("avisos_repetidos")
        self.contrato(m, 24)
        self.registro(abc123def456=self.iso(2))
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.avanzar(days=1)
        self.registro(abc123def456=self.iso(2))
        self.assertEqual(m.run(REAL)["metrica"], 0)  # dos días distintos: aún no
        self.avanzar(days=1)
        self.registro(abc123def456=self.iso(2))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("3 días", r["avisos"][0])
        self.assertIn("abc123de", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.avanzar(days=20)  # ya no se repite
        self.registro()
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(r["avisos"][0].startswith("Arreglado"))

    def test_registro_con_varias_fechas(self):
        m = motor("avisos_repetidos")
        self.registro(k1=[self.iso(2), self.iso(26), self.iso(50)], k2={"texto": "Web caída", "fechas": [self.iso(2), self.iso(30)]})
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1, []))  # línea base
        self.registro(k1=[self.iso(2), self.iso(26), self.iso(50)],
                      k2={"texto": "Web caída", "fechas": [self.iso(2), self.iso(30), self.iso(55)]})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("«Web caída»", r["avisos"][0])

    def test_sin_registro_registro_roto_y_seco(self):
        m = motor("avisos_repetidos")
        r = self.sin_pedir_red(m)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        comun.guardar_json(os.path.join(self.tmp, "_avisos.json"), ["no", "es", "un", "dict"])
        r = m.run(REAL)
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.registro(a=self.iso(1))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 6. total_motores
class TotalMotores(Base):
    def resumen(self, total, errores=()):
        comun.guardar_json(os.path.join(self.tmp, "resumen.json"), {"total": total, "errores_carga": list(errores)})

    def test_ciclo_baja_y_arreglo(self):
        m = motor("total_motores")
        self.contrato(m, 6)
        self.resumen(110)
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 110, []))  # lo ya alcanzado no se celebra
        self.resumen(120)
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.resumen(105, ["m_x.py: no carga (SyntaxError)"])
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("120", r["avisos"][0])
        self.assertIn("m_x.py", r["detalle"])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.resumen(120)
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertTrue(r["avisos"][0].startswith("Arreglado"))

    def test_hitos_una_sola_vez(self):
        m = motor("total_motores")
        self.resumen(110)
        m.run(REAL)
        self.resumen(150)
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("150", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.resumen(149)  # baja: avisa de la bajada, no repite el hito
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertNotIn("Hito", r["avisos"][0])
        self.resumen(250)  # salto de varios hitos: un solo mensaje con el mayor
        r = m.run(REAL)
        self.assertEqual(len([a for a in r["avisos"] if "Hito" in a]), 1)
        self.assertTrue(any("250" in a for a in r["avisos"]))
        self.assertEqual(m.run(REAL)["avisos"], [])

    def test_sin_datos_y_seco(self):
        m = motor("total_motores")
        r = self.sin_pedir_red(m)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        comun.guardar_json(os.path.join(self.tmp, "resumen.json"), {"fecha": "x"})
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.resumen(120)
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 7. kits_en_seco
class KitsEnSeco(Base):
    def arbol(self, repo, archivos):
        self.red.paginas[f"{API}/repos/ivanjalda/{repo}/git/trees/HEAD?recursive=1"] = (
            200, {"tree": [{"type": "blob", "path": a} for a in archivos] + [{"type": "blob", "path": "README.md"}]})

    def archivo(self, repo, ruta, contenido):
        self.red.paginas[f"{RAW}ivanjalda/{repo}/main/{ruta}"] = (200, contenido)

    def test_ciclo(self):
        m = motor("kits_en_seco")
        self.contrato(m, 24)
        self.arbol("alfa", ["yarvis/kit.json"])
        self.archivo("alfa", "yarvis/kit.json", {"modo": {"seco": True}})
        self.arbol("beta", [])
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1, []))  # línea base
        self.assertIn("alfa", r["detalle"])
        self.arbol("beta", [".github/workflows/kit-motores.yml"])
        self.archivo("beta", ".github/workflows/kit-motores.yml", "env:\n  SECO: \"1\"\n")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Beta", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.archivo("alfa", "yarvis/kit.json", {"modo": {"seco": False}})
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertTrue(any("Arreglado en Alfa" in a for a in r["avisos"]))

    def test_en_la_duda_no_marca(self):
        m = motor("kits_en_seco")
        self.arbol("alfa", ["kit/config.json", ".github/workflows/kit-a.yml"])
        self.archivo("alfa", "kit/config.json", {"seco": "false"})
        self.archivo("alfa", ".github/workflows/kit-a.yml", "env:\n  SECO: ${{ vars.SECO }}\n  # seco: true\n")
        self.arbol("beta", ["otro/archivo.json"])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        # un archivo del kit que no se puede leer no cambia nada
        self.arbol("alfa", ["yarvis/kit.json"])
        self.assertEqual(m.run(REAL)["metrica"], 0)

    def test_sin_red(self):
        m = motor("kits_en_seco")
        self.arbol("alfa", ["yarvis/kit.json"])
        self.archivo("alfa", "yarvis/kit.json", '{"seco": true}')
        self.arbol("beta", [])
        m.run(REAL)
        antes = self.memoria(m.NOMBRE)
        self.red.caida = True
        r = m.run(REAL)
        self.red.caida = False
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertLessEqual(len(r["detalle"]), 400)
        self.assertEqual(self.memoria(m.NOMBRE), antes)

    def test_seco_no_guarda(self):
        m = motor("kits_en_seco")
        self.arbol("alfa", ["yarvis/kit.json"])
        self.archivo("alfa", "yarvis/kit.json", '{"seco": true}')
        self.arbol("beta", [])
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 8. autorizaciones_por_negocio
class AutorizacionesPorNegocio(Base):
    def setUp(self):
        super().setUp()
        negocios.NEGOCIOS = [
            {"nombre": "DAZMOND", "repo": "ivanjalda/dazmond-store", "dominio": "dazmond.com", "privado": False},
            {"nombre": "Valmont", "repo": "ivanjalda/Vamont-Academy", "dominio": "valmontco.com", "privado": False},
            {"nombre": "CEO", "repo": "ivanjalda/CEO-Community16", "dominio": None, "privado": True}]

    def md(self, dazmond=0, valmont=0, ceo=0, hechos=0):
        l = ["# Autorizaciones", "", "## Pendiente"]
        n = 0
        for _ in range(dazmond):
            n += 1
            l.append(f"{n}. **Subir producto** · DAZMOND necesita tu sí")
        for _ in range(valmont):
            n += 1
            l.append(f"{n}. Revisar guía de Valmont & Co.")
        for _ in range(ceo):
            n += 1
            l.append(f"{n}. Orden del CEO")
        l += ["", "## Hecho"] + [f"- {i}. DAZMOND cosa terminada" for i in range(hechos)]
        self.escribir(os.path.join(self.raiz, "noche", "autorizaciones.md"), "\n".join(l) + "\n")

    def test_ciclo(self):
        m = motor("autorizaciones_por_negocio")
        self.contrato(m, 24)
        self.md(dazmond=5, valmont=3, ceo=20, hechos=9)
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertIn("DAZMOND (5)", r["detalle"])
        self.assertNotIn("CEO", r["detalle"])  # «CEO» no es una marca
        self.md(dazmond=10, valmont=3)
        self.assertEqual(m.run(REAL)["avisos"], [])  # justo 10: no sube de 10
        self.md(dazmond=11, valmont=3)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("DAZMOND", r["avisos"][0])
        self.assertIn("11", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.md(dazmond=4, valmont=3)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado en DAZMOND" in a for a in r["avisos"]))

    def test_lee_de_github_y_sin_datos(self):
        m = motor("autorizaciones_por_negocio")
        self.red.caida = True  # sin archivo local y sin red
        r = m.run(REAL)
        self.red.caida = False
        self.assertFalse(r["ok"])
        self.assertEqual(r["avisos"], [])
        self.assertIsNone(self.memoria(m.NOMBRE))
        self.red.paginas[RAW + "ivanjalda/YARVIS/main/noche/autorizaciones.md"] = (
            200, "## Pendiente\n1. Algo de dazmond.com\n2. Otra de Valmont\n   (detalle de DAZMOND)\n")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.assertIn("DAZMOND (2)", r["detalle"])
        self.red.paginas[RAW + "ivanjalda/YARVIS/main/noche/autorizaciones.md"] = (200, "## Pendiente\n")
        self.assertEqual(m.run(SECO)["metrica"], 0)


# ---------------------------------------------------------------- 9. estado_tamano
class EstadoTamano(Base):
    def grande(self, nombre, mb):
        with open(os.path.join(self.tmp, nombre), "wb") as f:
            f.truncate(int(mb * 1048576))

    def test_ciclo(self):
        m = motor("estado_tamano")
        self.contrato(m, 24)
        self.estado("uno", [1, 2])
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["avisos"]), (True, []))
        self.assertLess(r["metrica"], 1)
        self.grande("historial_enorme.json", 21)
        r = m.run(REAL)
        self.assertGreater(r["metrica"], 20)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("recortar", r["avisos"][0])
        self.assertIn("historial_enorme.json", r["detalle"])
        self.assertEqual(m.run(REAL)["avisos"], [])
        os.remove(os.path.join(self.tmp, "historial_enorme.json"))
        r = m.run(REAL)
        self.assertTrue(r["avisos"][0].startswith("Arreglado"))

    def test_justo_20_no_marca_sin_carpeta_y_seco(self):
        m = motor("estado_tamano")
        self.grande("a.json", 20)
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.assertEqual(m.run(REAL)["metrica"], 20.0)
        shutil.rmtree(self.tmp)
        r = self.sin_pedir_red(m)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        os.makedirs(self.tmp)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.grande("b.json", 25)
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 10. pruebas_cobertura
class PruebasCobertura(Base):
    def motor_local(self, nombre):
        self.escribir(os.path.join(self.raiz, "motores", f"m_{nombre}.py"), "")

    def prueba(self, archivo, texto):
        self.escribir(os.path.join(self.raiz, "pruebas", archivo), texto)

    def test_ciclo(self):
        m = motor("pruebas_cobertura")
        self.contrato(m, 24)
        self.motor_local("alfa")
        self.motor_local("beta")
        self.prueba("test_motores_uno.py", 'm = motor("alfa")\nn = cargar("m_beta")\n')
        r = m.run(REAL)
        self.forma(r)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.motor_local("gamma")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("«gamma»", r["avisos"][0])
        self.assertIn("gamma", r["detalle"])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.prueba("test_motores_dos.py", 'cargar("m_gamma")\n')
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(r["avisos"][0].startswith("Arreglado"))

    def test_formas_de_nombrar_y_sin_datos(self):
        m = motor("pruebas_cobertura")
        r = self.sin_pedir_red(m)  # sin carpeta motores
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.motor_local("a")
        self.motor_local("b")
        self.motor_local("c")
        r = m.run(REAL)  # sin carpeta de pruebas: ante la duda no marca
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.prueba("test_motores_x.py", "A = \"m_a\"\nB = motor('b')\nCASOS = {'c': 1}\n")
        self.prueba("otra_cosa.py", 'motor("d")')  # no es test_motores_*: no cuenta
        self.assertEqual(m.run(REAL)["metrica"], 0)
        self.motor_local("d")
        antes = self.memoria(m.NOMBRE)
        r = m.run(SECO)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(self.memoria(m.NOMBRE), antes)

    def test_los_diez_motores_nuevos_tienen_prueba(self):
        m = motor("pruebas_cobertura")
        with open(os.path.abspath(__file__), encoding="utf-8") as f:
            self.escribir(os.path.join(self.raiz, "pruebas", "test_motores_tanda6e.py"), f.read())
        for n in NUEVOS:
            self.motor_local(n)
        self.assertEqual(m.run(SECO)["metrica"], 0)


if __name__ == "__main__":
    unittest.main()
