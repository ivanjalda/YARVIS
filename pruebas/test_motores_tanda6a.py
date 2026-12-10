"""Pruebas de la tanda 6a de motores (10 motores de coordinación y control) con red y archivos simulados.

Se ejecuta con: python3 pruebas/test_motores_tanda6a.py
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
from motores import comun, ejecutar, util_negocio, util_t6a  # noqa: E402

CARPETA = os.path.join(RAIZ, "motores")
AHORA = dt.datetime(2026, 12, 9, 12, 0, tzinfo=dt.timezone.utc)
API = "https://api.github.com"
COMMITS = "/repos/ivanjalda/YARVIS/commits?per_page=100"
REAL = {"seco": False}
SECO = {"seco": True}


def iso(horas_atras):
    return (AHORA - dt.timedelta(hours=horas_atras)).strftime("%Y-%m-%dT%H:%M:%SZ")


def motor(nombre):
    spec = importlib.util.spec_from_file_location("t6a_" + nombre, os.path.join(CARPETA, "m_" + nombre + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cm(sha, msg, horas, autor="Claude", login="ivanjalda"):
    return {"sha": sha * 7 if len(sha) == 1 else sha, "commit": {"message": msg, "author": {"name": autor, "date": iso(horas)},
            "committer": {"name": autor, "date": iso(horas)}}, "author": {"login": login} if login else None}


def robot(sha, horas, autor="yarvis-motores", login="yarvis-motores"):
    return cm(sha, "Estado de los motores", horas, autor, login)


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
        gh = os.environ.pop("GH_TOKEN", None)
        if gh is not None:
            self.addCleanup(os.environ.__setitem__, "GH_TOKEN", gh)
        self.repos("alfa", "beta")

    @staticmethod
    def _restaurar(v):
        comun.ESTADO, comun.RAIZ, comun.http_json, comun.ahora, util_negocio.repos = v

    def repos(self, *nombres):
        util_negocio.repos = lambda: [{"nombre": n.capitalize(), "repo": "ivanjalda/" + n, "dominio": None} for n in nombres]

    def api(self, ruta, cuerpo, codigo=200):
        self.red.paginas[API + ruta] = (codigo, cuerpo)

    def escribir(self, rel, texto):
        p = os.path.join(self.raiz, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(texto)

    def borrar(self, rel):
        os.remove(os.path.join(self.raiz, rel))

    def memoria(self, nombre):
        ruta = os.path.join(self.tmp, nombre + "_datos.json")
        if not os.path.exists(ruta):
            return None
        with open(ruta, encoding="utf-8") as f:
            return f.read()

    def contrato(self, m):
        self.assertTrue(m.NOMBRE and m.FUNCION and m.METRICA and m.CADA_HORAS)
        self.assertTrue(callable(m.run))
        self.assertEqual(m.NOMBRE, os.path.basename(m.__file__ if hasattr(m, "__file__") else "m_" + m.NOMBRE + ".py")[2:-3])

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

    def commits(self, *lista):
        self.api(COMMITS, list(lista))


# ---------------------------------------------------------------- ayudas
class Ayudas(unittest.TestCase):
    def test_turno_de(self):
        f = util_t6a.turno_de
        self.assertEqual(f("Turno 9:05: DAZMOND y Valmont en curso"), ("09:05", "dazmond y valmont en curso"))
        self.assertEqual(f("otra cosa\nTurno 10:30: Nexus publicados"), ("10:30", "nexus publicados"))
        self.assertIsNone(f("Cambio normal"))
        self.assertIsNone(f("Un turno de noche"))

    def test_es_bot(self):
        i = lambda a, l="": {"autor": a, "login": l}  # noqa: E731
        for a in ("yarvis-motores", "YARVIS respaldo", "CEO Community16", "github-actions[bot]"):
            self.assertTrue(util_t6a.es_bot(i(a)), a)
        self.assertTrue(util_t6a.es_bot(i("x", "dependabot[bot]")))
        self.assertFalse(util_t6a.es_bot(i("Claude", "ivanjalda")))
        self.assertFalse(util_t6a.es_bot(i("Iván")))

    def test_puntos(self):
        t = ("# A\n## 1. Cosas\n1. **SportEVLab · fusionar PR** · desde ayer\n   urgente aquí\n2. DAZMOND · Merchant · otra\n"
             "   1. sub punto\n3. ✅ ya hecho\n## Hecho (se quita)\n- ✅ uno\n- ✅ dos\n4. **Fuera**\n## 10. Nuevas\n5. **Promozia** · x\n")
        p, hechos = util_t6a.puntos_autorizaciones(t)
        self.assertEqual([x["num"] for x in p], ["1", "2", "5"])
        self.assertEqual(p[0]["titulo"], "SportEVLab · fusionar PR")
        self.assertEqual(p[1]["titulo"], "DAZMOND")
        self.assertIn("urgente", p[0]["texto"])
        self.assertEqual(hechos, 2)


# ---------------------------------------------------------------- 1. turnos_colgados
class TurnosColgados(Base):
    def test_ciclo(self):
        m = motor("turnos_colgados")
        self.contrato(m)
        self.commits(cm("a", "Turno 08:00: DAZMOND y Valmont en curso", 5), cm("b", "Turno 08:00: DAZMOND y Valmont publicados", 4.5))
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        # turno nuevo abierto hace 3 h sin cierre: aviso
        self.commits(cm("c", "Turno 09:00: Nexus y Promozia en curso", 3), cm("a", "Turno 08:00: DAZMOND y Valmont en curso", 5),
                     cm("b", "Turno 08:00: DAZMOND y Valmont publicados", 4.5))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("09:00", r["avisos"][0])
        self.assertIn("YARVIS", r["avisos"][0])
        self.assertIn("09:00", r["detalle"])
        self.assertEqual(m.run(REAL)["avisos"], [])  # sin repetir
        # se cierra dentro de las 2 h siguientes: arreglado
        self.commits(cm("d", "Turno 09:00: Nexus y Promozia revisado", 1.5), cm("c", "Turno 09:00: Nexus y Promozia en curso", 3))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]), r)
        self.assertEqual(m.run(REAL)["avisos"], [])

    def test_primera_vez_solo_linea_base(self):
        m = motor("turnos_colgados")
        self.commits(cm("c", "Turno 09:00: Nexus y Promozia en curso", 6))
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (1, []))

    def test_plazos_y_otras_horas(self):
        m = motor("turnos_colgados")
        self.commits(cm("z", "otro", 1))
        m.run(REAL)  # línea base
        # abierto hace 1 h: todavía dentro del plazo
        self.commits(cm("c", "Turno 11:00: X y Y en curso", 1))
        self.assertEqual(m.run(REAL)["metrica"], 0)
        # cierre de otra hora (distinto HH:MM) no sirve
        self.commits(cm("d", "Turno 07:00: X y Y publicados", 2), cm("c", "Turno 09:00: X y Y en curso", 3.5))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        # cierre con la misma hora pero pasadas más de 2 h: se mantiene el aviso (no se repite)
        self.commits(cm("e", "Turno 09:00: X y Y publicados", 0.5), cm("c", "Turno 09:00: X y Y en curso", 3.5))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(r["avisos"], [])

    def test_si_sale_de_la_lista_no_dice_arreglado(self):
        m = motor("turnos_colgados")
        self.commits(cm("z", "otro", 1))
        m.run(REAL)
        self.commits(cm("c", "Turno 09:00: X y Y en curso", 4))
        self.assertEqual(m.run(REAL)["metrica"], 1)
        self.commits(cm("z", "otro", 1))
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))

    def test_sin_datos_sin_red_y_seco(self):
        m = motor("turnos_colgados")
        self.commits()
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.commits(cm("c", "Turno 09:00: X y Y en curso", 4))
        self.sin_red_no_rompe(m)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 2. silencio_commits
class SilencioCommits(Base):
    def test_ciclo(self):
        m = motor("silencio_commits")
        self.contrato(m)
        self.commits(robot("r", 0.5), cm("h", "Cambio", 1.5))
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1.5, []))
        # la última persona escribió hace 5 h; los robots no cuentan
        self.commits(robot("r", 0.5), robot("s", 1, "github-actions[bot]", "github-actions[bot]"), robot("t", 2, "CEO Community16", None),
                     robot("u", 3, "YARVIS respaldo", None), cm("h", "Cambio", 5))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 5.0)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("5 horas", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.commits(cm("n", "Nuevo", 0.2), robot("r", 0.5))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0.2)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]), r)

    def test_limite_y_solo_robots(self):
        m = motor("silencio_commits")
        self.commits(cm("h", "Cambio", 4))
        self.assertEqual(m.run(REAL)["metrica"], 4.0)
        self.commits(cm("h", "Cambio", 4))
        self.assertEqual(m.run(REAL)["avisos"], [])  # 4 h justas no pasan de 4
        self.commits(robot("r", 1), robot("s", 9))  # solo robots: al menos 9 h
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 9.0)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("más de 9", r["avisos"][0])

    def test_sin_datos_sin_red_y_seco(self):
        m = motor("silencio_commits")
        self.commits()
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.commits(cm("h", "Cambio", 9))
        self.sin_red_no_rompe(m)
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 3. autorizaciones_nuevas
AUT = """# Autorizaciones
## 1. Cosas
1. **SportEVLab · fusionar PR** · desde ayer
2. **DAZMOND · Merchant** · otra
## Hecho (se quita)
- ✅ uno
9. **No cuenta**
"""


class AutorizacionesNuevas(Base):
    def test_ciclo(self):
        m = motor("autorizaciones_nuevas")
        self.contrato(m)
        self.escribir("noche/autorizaciones.md", AUT)
        r = m.run(REAL)  # primera pasada: solo apunta lo que hay
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.escribir("noche/autorizaciones.md", AUT.replace("## Hecho", "3. **LotoPulse · textos legales** · nuevo\n4. **Promozia · altas** · nuevo\n## Hecho"))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("**LotoPulse · textos legales**", r["avisos"][0])
        self.assertIn("**Promozia · altas**", r["avisos"][0])
        self.assertNotIn("No cuenta", r["avisos"][0])
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))

    def test_quitar_no_avisa_y_muchos(self):
        m = motor("autorizaciones_nuevas")
        self.escribir("noche/autorizaciones.md", AUT)
        m.run(REAL)
        self.escribir("noche/autorizaciones.md", "# A\n1. **Solo uno**\n")
        self.assertEqual(m.run(REAL)["avisos"], [])
        extra = "".join(f"{n}. **Punto {n}**\n" for n in range(10, 18))
        self.escribir("noche/autorizaciones.md", "# A\n1. **Solo uno**\n" + extra)
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("y 3 más", r["avisos"][0])
        self.assertLessEqual(len(r["avisos"][0]), 400)

    def test_remoto_sin_archivo_y_sin_red(self):
        m = motor("autorizaciones_nuevas")
        url = "https://raw.githubusercontent.com/ivanjalda/YARVIS/main/noche/autorizaciones.md"
        self.red.paginas[url] = (200, AUT)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.sin_red_no_rompe(m)
        self.escribir("noche/autorizaciones.md", "# Sin puntos\n")
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))

    def test_seco_no_guarda(self):
        m = motor("autorizaciones_nuevas")
        self.escribir("noche/autorizaciones.md", AUT)
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 4. autorizaciones_urgentes
class AutorizacionesUrgentes(Base):
    def test_ciclo(self):
        m = motor("autorizaciones_urgentes")
        self.contrato(m)
        self.escribir("noche/autorizaciones.md", "# A\n1. **Uno** · tranquilo\n2. **Dos** · URGENTE: caduca hoy\n## Hecho\n- ✅ urgente ya hecho\n")
        r = m.run(REAL)  # primera vez: línea base
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1, []))
        self.assertIn("2", r["detalle"])
        self.escribir("noche/autorizaciones.md", "# A\n1. **Uno** · tranquilo\n   Es urgente de verdad\n2. **Dos** · URGENTE: caduca hoy\n3. **Tres** · urgente\n")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 3)
        self.assertEqual(len(r["avisos"]), 1)  # un solo aviso con los dos nuevos
        self.assertIn("«Uno»", r["avisos"][0])
        self.assertIn("«Tres»", r["avisos"][0])
        self.assertNotIn("«Dos»", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        # al resolverse baja la métrica y no se avisa de nada más
        self.escribir("noche/autorizaciones.md", "# A\n1. **Uno** · tranquilo\n")
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))

    def test_sin_datos_y_sin_red(self):
        m = motor("autorizaciones_urgentes")
        self.escribir("noche/autorizaciones.md", "# A\n")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.borrar("noche/autorizaciones.md")
        self.sin_red_no_rompe(m)

    def test_seco_no_guarda(self):
        m = motor("autorizaciones_urgentes")
        self.escribir("noche/autorizaciones.md", "# A\n1. **Uno** urgente\n")
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 5. cola_a_medias
def plan(filas):
    cuerpo = "".join(f"| {i} | {t} | repo | {e} |\n" for i, t, e in filas)
    return "# Plan\n## Cola (orden)\n| # | Negocio | Repositorio | Estado |\n|---|---|---|---|\n" + cuerpo + "## Registro de la noche\n- x\n"


class ColaAMedias(Base):
    def test_ciclo(self):
        m = motor("cola_a_medias")
        self.contrato(m)
        self.escribir("noche/plan.md", plan([("1", "DAZMOND catálogos", "hecho"), ("2", "Valmont cursos", "A medias (falta portada)"), ("3", "Nexus", "pendiente")]))
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 1, []))
        self.assertIn("2", r["detalle"])
        # pasan 2 días: aún no avisa
        comun.ahora = lambda: AHORA + dt.timedelta(days=2)
        self.assertEqual(m.run(REAL)["avisos"], [])
        # pasan 4 días: avisa una sola vez
        comun.ahora = lambda: AHORA + dt.timedelta(days=4)
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Valmont cursos", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        # se termina: métrica 0
        self.escribir("noche/plan.md", plan([("2", "Valmont cursos", "hecho")]))
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))
        # vuelve a quedar a medias: el contador empieza de nuevo
        self.escribir("noche/plan.md", plan([("2", "Valmont cursos", "a medias")]))
        self.assertEqual(m.run(REAL)["avisos"], [])

    def test_varias_y_tarea_cambiada(self):
        m = motor("cola_a_medias")
        self.escribir("noche/plan.md", plan([("4", "Una", "a medias"), ("7", "Otra", "en curso"), ("9", "Tercera", "a medias")]))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertIn("4", r["detalle"])
        self.assertIn("9", r["detalle"])
        comun.ahora = lambda: AHORA + dt.timedelta(days=5)
        self.escribir("noche/plan.md", plan([("4", "Una", "a medias"), ("9", "Tercera distinta", "a medias")]))
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)  # solo la 4: la 9 cambió de tarea y empieza de cero
        self.assertIn("tarea 4", r["avisos"][0])

    def test_sin_tabla_sin_red_y_seco(self):
        m = motor("cola_a_medias")
        self.escribir("noche/plan.md", "# Plan\nnada\n")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.borrar("noche/plan.md")
        self.sin_red_no_rompe(m)
        self.escribir("noche/plan.md", plan([("1", "T", "a medias")]))
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 6. plan_tamano
class PlanTamano(Base):
    def test_ciclo(self):
        m = motor("plan_tamano")
        self.contrato(m)
        self.escribir("noche/plan.md", "x" * (100 * 1024))
        self.escribir("noche/autorizaciones.md", "y" * (20 * 1024))
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertIn("100 KB", r["detalle"])
        self.escribir("noche/plan.md", "x" * (301 * 1024))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("plan.md", r["avisos"][0])
        self.assertIn("archivar", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.escribir("noche/autorizaciones.md", "y" * (151 * 1024))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 2)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("autorizaciones.md", r["avisos"][0])
        self.escribir("noche/plan.md", "x" * 1024)
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]), r)

    def test_limites_justos(self):
        m = motor("plan_tamano")
        self.escribir("noche/plan.md", "x" * (300 * 1024))
        self.escribir("noche/autorizaciones.md", "y" * (150 * 1024))
        self.assertEqual(m.run(REAL)["metrica"], 0)

    def test_un_archivo_falta_sin_red_y_seco(self):
        m = motor("plan_tamano")
        self.escribir("noche/plan.md", "x" * 1024)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.assertIn("sin leer", r["detalle"])
        self.borrar("noche/plan.md")
        self.sin_red_no_rompe(m)
        self.escribir("noche/plan.md", "x" * (400 * 1024))
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        r = m.run(SECO)
        self.assertEqual(r["metrica"], 1)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 7. negocios_sin_turno
class NegociosSinTurno(Base):
    def setUp(self):
        super().setUp()
        util_negocio.repos = lambda: [
            {"nombre": "DAZMOND", "repo": "ivanjalda/dazmond-store", "dominio": "dazmond.com"},
            {"nombre": "Nexus Terminal", "repo": "ivanjalda/nexus-terminal", "dominio": None},
            {"nombre": "Equity Intrinsic", "repo": "ivanjalda/equity-intelligence", "dominio": None}]

    def test_ciclo(self):
        m = motor("negocios_sin_turno")
        self.contrato(m)
        base = [cm("z", "Turno 10:00: dazmond y NEXUS terminal en curso", 5), cm("y", "Turno 11:00: Equity Intrinsic publicados", 40)]
        self.commits(*base, cm("x", "viejo", 60))
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        # EQUITY ya no sale en 48 h: la línea base la crea la primera vez que se lee... y luego aparece como nueva
        self.commits(cm("z", "Turno 10:00: dazmond y NEXUS terminal en curso", 5), cm("y", "Turno 11:00: Equity Intrinsic publicados", 50), cm("x", "viejo", 60))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Equity Intrinsic", r["avisos"][0])
        self.assertIn("Equity Intrinsic", r["detalle"])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.commits(cm("w", "Turno 12:00: Equity Intrínsic en curso", 1), cm("z", "Turno 10:00: dazmond y NEXUS terminal en curso", 5), cm("x", "viejo", 60))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado en Equity Intrinsic" in a for a in r["avisos"]), r)

    def test_nombres_pegados_alias_y_solo_turnos(self):
        m = motor("negocios_sin_turno")
        self.commits(cm("z", "Turno 10:00: DazMond y Nexus en curso", 5), cm("y", "Turno 10:30: EquityIntrinsic publicados", 6), cm("x", "viejo", 60))
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0, r)
        # un commit que nombra el negocio pero no es un «Turno» no cuenta
        self.commits(cm("z", "Turno 10:00: dazmond y Nexus en curso", 5), cm("y", "Arreglo de Equity Intrinsic", 6), cm("x", "viejo", 60))
        self.assertEqual(m.run(REAL)["metrica"], 1)

    def test_historial_corto_y_sin_turnos(self):
        m = motor("negocios_sin_turno")
        # 100 commits que no llegan a 48 h atrás: no se saca conclusión
        cien = [cm(f"{i:07d}", "Estado", 1 + i * 0.1) for i in range(100)]
        self.commits(*cien)
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertIn("48", r["detalle"])
        # con una segunda página que sí llega a las 48 h ya se puede decidir
        self.api(COMMITS + "&page=2", [cm("p2", "Turno 09:00: dazmond y Nexus Terminal en curso", 49), cm("p3", "viejo", 70)])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertNotIn("no saco", r["detalle"])
        # sin ningún turno en 48 h: sin datos, no se marca a nadie
        self.commits(cm("a", "Estado", 1), cm("b", "Estado", 60))
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))

    def test_sin_red_y_seco(self):
        m = motor("negocios_sin_turno")
        self.commits(cm("z", "Turno 10:00: dazmond en curso", 5), cm("x", "viejo", 60))
        m.run(REAL)
        self.sin_red_no_rompe(m)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 8 y 9. PR con conflicto / checks fallidos
class PrBase(Base):
    def prs(self, repo, numeros, titulo="Cambio"):
        self.api(f"/repos/ivanjalda/{repo}/pulls?state=open&per_page=50",
                 [{"number": n, "title": f"{titulo} {n}", "head": {"sha": f"sha{repo}{n}"}} for n in numeros])


class PrConConflicto(PrBase):
    def estado(self, repo, n, estado):
        self.api(f"/repos/ivanjalda/{repo}/pulls/{n}", {"number": n, "title": f"Cambio {n}", "mergeable_state": estado})

    def test_ciclo(self):
        m = motor("pr_con_conflicto")
        self.contrato(m)
        self.repos("alfa")
        self.prs("alfa", [1, 2])
        self.estado("alfa", 1, "clean")
        self.estado("alfa", 2, "blocked")
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.estado("alfa", 2, "dirty")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("#2", r["avisos"][0])
        self.assertIn("alfa#2", r["detalle"])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.estado("alfa", 2, "clean")
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]), r)

    def test_unknown_y_pr_cerrada(self):
        m = motor("pr_con_conflicto")
        self.repos("alfa")
        self.prs("alfa", [1, 2])
        self.estado("alfa", 1, "clean")
        self.estado("alfa", 2, "clean")
        m.run(REAL)
        self.estado("alfa", 2, "dirty")
        self.assertEqual(len(m.run(REAL)["avisos"]), 1)
        self.estado("alfa", 2, "unknown")  # GitHub aún lo calcula: se conserva, sin avisos
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (1, []))
        self.prs("alfa", [1])  # la PR se cierra: no se presenta como arreglo
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (0, []))

    def test_maximo_veinte_rotando(self):
        m = motor("pr_con_conflicto")
        self.repos("alfa")
        self.prs("alfa", list(range(1, 31)))
        for n in range(1, 31):
            self.estado("alfa", n, "clean")
        r = m.run(REAL)
        pedidas = [u for u in self.red.pedidas if "/pulls/" in u]
        self.assertEqual(len(pedidas), 20)
        self.assertIn("30 PR abiertas, 20 revisadas", r["detalle"])
        self.red.pedidas.clear()
        self.estado("alfa", 25, "dirty")
        r = m.run(REAL)  # segunda pasada: empieza en la 21 y da la vuelta
        pedidas = [u for u in self.red.pedidas if "/pulls/" in u]
        self.assertEqual(len(pedidas), 20)
        self.assertTrue(any(u.endswith("/pulls/25") for u in pedidas))
        self.assertTrue(any(u.endswith("/pulls/1") for u in pedidas))
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)

    def test_sin_datos_y_sin_red(self):
        m = motor("pr_con_conflicto")
        self.repos("alfa")
        self.prs("alfa", [])
        self.api("/repos/ivanjalda/YARVIS/pulls?state=open&per_page=50", [])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.prs("alfa", [1])
        self.estado("alfa", 1, "dirty")
        self.sin_red_no_rompe(m)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


class PrChecksFallidos(PrBase):
    def checks(self, repo, n, runs):
        self.api(f"/repos/ivanjalda/{repo}/commits/sha{repo}{n}/check-runs", {"total_count": len(runs), "check_runs": runs})

    def test_ciclo(self):
        m = motor("pr_checks_fallidos")
        self.contrato(m)
        self.repos("alfa")
        self.prs("alfa", [3])
        self.checks("alfa", 3, [{"name": "test", "status": "completed", "conclusion": "success"}])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.checks("alfa", 3, [{"name": "test", "status": "completed", "conclusion": "failure"},
                                {"name": "lint", "status": "completed", "conclusion": "success"}])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 1)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("#3", r["avisos"][0])
        self.assertIn("test", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.checks("alfa", 3, [{"name": "test", "status": "completed", "conclusion": "success"}])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 0)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]), r)

    def test_dudas_no_se_marcan(self):
        m = motor("pr_checks_fallidos")
        self.repos("alfa")
        self.prs("alfa", [1, 2, 3])
        self.checks("alfa", 1, [{"name": "a", "status": "completed", "conclusion": "cancelled"},
                                {"name": "b", "status": "completed", "conclusion": "timed_out"},
                                {"name": "c", "status": "completed", "conclusion": "skipped"}])
        self.checks("alfa", 2, [{"name": "a", "status": "in_progress", "conclusion": None}])
        self.checks("alfa", 3, [])
        self.assertEqual(m.run(REAL)["metrica"], 0)
        # un fallo que se reanuda (otra comprobación sigue en marcha) no se da por arreglado
        self.checks("alfa", 2, [{"name": "a", "status": "completed", "conclusion": "failure"}])
        m.run(REAL)
        self.checks("alfa", 2, [{"name": "a", "status": "queued", "conclusion": None}])
        r = m.run(REAL)
        self.assertEqual((r["metrica"], r["avisos"]), (1, []))
        # sin token de comprobaciones (404): tampoco se marca
        self.api("/repos/ivanjalda/alfa/commits/shaalfa1/check-runs", {}, 404)
        self.assertTrue(m.run(REAL)["ok"])

    def test_sin_datos_maximo_y_sin_red(self):
        m = motor("pr_checks_fallidos")
        self.repos("alfa")
        self.prs("alfa", list(range(1, 26)))
        for n in range(1, 26):
            self.checks("alfa", n, [{"name": "t", "status": "completed", "conclusion": "success"}])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))
        self.assertEqual(len([u for u in self.red.pedidas if "/check-runs" in u]), 20)
        self.sin_red_no_rompe(m)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- 10. respaldo_frecuencia
class RespaldoFrecuencia(Base):
    def runs(self, horas_lista, codigo=200):
        desde = iso(24)
        self.api(f"/repos/ivanjalda/YARVIS/actions/workflows/respaldo.yml/runs?per_page=100&created=>{desde}",
                 {"workflow_runs": [{"created_at": iso(h)} for h in horas_lista]}, codigo)

    def test_ciclo(self):
        m = motor("respaldo_frecuencia")
        self.contrato(m)
        self.runs([1, 4, 8, 12, 16, 20])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 6, []))
        self.runs([1, 4, 8])
        r = m.run(REAL)
        self.assertEqual(r["metrica"], 3)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("3 vez", r["avisos"][0])
        self.assertEqual(m.run(REAL)["avisos"], [])
        self.runs([1, 3, 5, 8, 12, 16, 20])
        r = m.run(REAL)
        self.assertTrue(any("Arreglado" in a for a in r["avisos"]), r)
        # última demasiado vieja aunque haya 6
        self.runs([7, 8, 9, 10, 11, 12])
        r = m.run(REAL)
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("7 horas", r["avisos"][0])

    def test_limites_sin_ejecuciones_y_sin_workflow(self):
        m = motor("respaldo_frecuencia")
        self.runs([6, 7, 8, 9, 10, 11])  # 6 justas y la última a 6 h justas: bien
        self.assertEqual((m.run(REAL)["metrica"], m.run(REAL)["avisos"]), (6, []))
        self.runs([])
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"]), (True, 0))
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("ninguna", r["detalle"])
        self.runs([], 404)  # el proceso no existe todavía: sin datos
        r = m.run(REAL)
        self.assertEqual((r["ok"], r["metrica"], r["avisos"]), (True, 0, []))

    def test_sin_red_y_seco(self):
        m = motor("respaldo_frecuencia")
        self.runs([1, 2, 3, 4, 5, 6])
        m.run(REAL)
        self.sin_red_no_rompe(m)
        self.runs([], 500)  # error del servidor: tampoco toca la memoria
        antes = self.memoria(m.NOMBRE)
        r = m.run(REAL)
        self.assertFalse(r["ok"])
        self.assertEqual(self.memoria(m.NOMBRE), antes)
        os.remove(os.path.join(self.tmp, m.NOMBRE + "_datos.json"))
        self.runs([1])
        m.run(SECO)
        self.assertIsNone(self.memoria(m.NOMBRE))


# ---------------------------------------------------------------- carga y reglas generales
class Conjunto(unittest.TestCase):
    NUEVOS = ("turnos_colgados", "silencio_commits", "autorizaciones_nuevas", "autorizaciones_urgentes", "cola_a_medias",
              "plan_tamano", "negocios_sin_turno", "pr_con_conflicto", "pr_checks_fallidos", "respaldo_frecuencia")

    def test_cargan_todos_sin_errores(self):
        motores, errores = ejecutar.cargar(CARPETA)
        self.assertEqual(errores, [])
        self.assertGreaterEqual(len(motores), 110)
        nombres = {m.NOMBRE for m in motores}
        for n in self.NUEVOS:
            self.assertIn(n, nombres)

    def test_codigo_sin_urllib_ni_getupdates_ni_claves(self):
        for n in self.NUEVOS + ("util_t6a",):
            with open(os.path.join(CARPETA, ("m_" + n if n != "util_t6a" else n) + ".py"), encoding="utf-8") as f:
                t = f.read()
            self.assertNotIn("urllib", t, n)
            self.assertNotIn("getUpdates", t, n)
            self.assertNotIn("TOKEN", t.replace("GH_TOKEN", ""), n)

    def test_textos_cortos(self):
        for n in self.NUEVOS:
            m = motor(n)
            self.assertLessEqual(len(m.FUNCION), 200, n)


if __name__ == "__main__":
    unittest.main()
