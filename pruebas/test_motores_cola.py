#!/usr/bin/env python3
"""Pruebas en seco de los 7 motores de cola/autorizaciones/respaldo (archivos de ejemplo y red simulada)."""
import datetime as dt
import importlib.util
import os
import shutil
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun  # noqa: E402


def cargar(nombre):
    spec = importlib.util.spec_from_file_location("t_" + nombre, os.path.join(RAIZ, "motores", nombre + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Entorno:
    def __enter__(self):
        self.tmp = tempfile.mkdtemp()
        self.o = (comun.RAIZ, comun.ESTADO, comun.gh, comun.http_json, comun.raw)
        comun.RAIZ = self.tmp
        comun.ESTADO = os.path.join(self.tmp, "motores", "estado")
        os.makedirs(os.path.join(self.tmp, "noche", "propuestas", "2026-12-08"))
        os.makedirs(os.path.join(self.tmp, "respaldo"))
        def sin_red(*a, **k):
            raise OSError("red caída")
        comun.gh = comun.http_json = comun.raw = sin_red
        return self

    def __exit__(self, *a):
        comun.RAIZ, comun.ESTADO, comun.gh, comun.http_json, comun.raw = self.o
        shutil.rmtree(self.tmp)

    def escribir(self, rel, texto):
        p = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(texto)


def fecha_madrid(delta_h):
    d = (comun.ahora() + dt.timedelta(hours=1)) - dt.timedelta(hours=delta_h)
    return d.strftime("%d/%m"), d.strftime("%H:%M")


PLAN = """# Plan
## Cola (orden)
| # | Negocio | Repositorio | Estado |
|---|---|---|---|
| 1 | DAZMOND catálogos | dazmond-store | hecho (conversación) |
| 2 | Valmont cursos | Vamont-Academy | en curso (turno) |
| 3 | Nexus motor | nexus-market-scanner | pendiente |
| 4 | Promozia altas | Rastreador-de-Precios | en espera |
## Registro de la noche
{reg}
## Otra
"""


def plan(reg):
    return PLAN.format(reg="\n".join(reg))


def prueba_registro_al_dia():
    m = cargar("m_registro_al_dia")
    m.NEGOCIOS = [{"nombre": "DAZMOND", "repo": "x/a", "dominio": ""}, {"nombre": "Valmont", "repo": "x/b", "dominio": ""},
              {"nombre": "Nexus Terminal", "repo": "x/c", "dominio": ""}]
    with Entorno() as e:
        d1, h1 = fecha_madrid(1)
        d2, h2 = fecha_madrid(30)
        e.escribir("noche/plan.md", plan([f"- {h1} ({d1}) · DAZMOND · punto 1", f"- {d2} {h2} · Valmont & Co. (conversación) · viejo",
                                          "- 05:00 · Nexus Terminal · sin fecha"]))
        r = m.run({"seco": True})
        assert r["ok"] and r["metrica"] == 1, r  # Valmont viejo; Nexus sin fecha cuenta desde ahora
        assert len(r["avisos"]) == 1 and "Valmont" in r["avisos"][0], r
        r2 = m.run({"seco": True})
        assert r2["metrica"] == 1 and r2["avisos"] == [], r2  # sin repetir
        # fallo de lectura no rompe
        os.remove(os.path.join(e.tmp, "noche", "plan.md"))
        r3 = m.run({"seco": True})
        assert r3["ok"] is False and r3["avisos"] == []


AUT = """# Autorizaciones
## 1. Cosas
1. **SportEVLab · fusionar PR** · desde ayer
2. **DAZMOND · Merchant** · otra
## Hecho (se quita)
- ✅ uno
- ✅ dos
## 10. Nuevas
3. **Promozia · altas** · x
"""


def prueba_autorizaciones():
    m = cargar("m_autorizaciones")
    with Entorno() as e:
        e.escribir("noche/autorizaciones.md", AUT)
        r = m.run({})
        assert r["metrica"] == 3 and r["avisos"] == [] and "2 hechos" in r["detalle"], r  # primera vez: línea base
        e.escribir("noche/autorizaciones.md", AUT + "4. **LotoPulse · textos legales** · nuevo\n")
        r = m.run({})
        assert r["metrica"] == 4 and len(r["avisos"]) == 1 and "4: LotoPulse" in r["avisos"][0], r
        r = m.run({})
        assert r["avisos"] == [], r
        os.remove(os.path.join(e.tmp, "noche", "autorizaciones.md"))
        assert m.run({})["ok"] is False


def prueba_cola():
    m = cargar("m_cola")
    with Entorno() as e:
        e.escribir("noche/plan.md", plan([]))
        r = m.run({})
        assert r["metrica"] == 2 and "1 en curso" in r["detalle"] and "1 hechas" in r["detalle"], r
        assert r["avisos"] == []
        # simular que lleva 13 h en curso
        p = os.path.join(comun.ESTADO, "cola_datos.json")
        mem = comun.leer_json(p)
        mem["en_curso"]["2"]["desde"] = comun.iso(comun.ahora() - dt.timedelta(hours=13))
        comun.guardar_json(p, mem)
        r = m.run({})
        assert len(r["avisos"]) == 1 and "tarea 2" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        # si cambia el estado se reinicia
        e.escribir("noche/plan.md", plan([]).replace("en curso (turno)", "en curso (turno 2)"))
        assert m.run({})["avisos"] == []
        os.remove(os.path.join(e.tmp, "noche", "plan.md"))
        assert m.run({})["ok"] is False


def prueba_revision_respaldo():
    m = cargar("m_revision_respaldo")
    with Entorno() as e:
        base = "noche/propuestas/2026-12-08/"
        e.escribir(base + "0941-dazmond-revision.md", "# Propuesta · DAZMOND · revision\n\n- Hecha por: IA de respaldo **Groq** (no es Claude)\n- Estado: **SIN REVISAR** — Claude\n")
        e.escribir(base + "1041-valmont-publicaciones.md", "# Propuesta · Valmont · publicaciones\n- Estado: **REVISADA por Claude**\n")
        e.escribir(base + "1141-nexus-revision.md", "# Propuesta · Nexus · revision\n- Estado: **PUBLICADA**\n")
        e.escribir("noche/propuestas/LEEME.md", "leeme")
        r = m.run({"seco": False})
        assert r["metrica"] == 2, r
        assert len(r["avisos"]) == 1 and "nexus" in r["avisos"][0], r
        j = comun.leer_json(os.path.join(e.tmp, "respaldo", "pendiente_revision.json"))
        assert j["total"] == 2 and j["pendientes"][0]["ia"] == "Groq", j
        assert m.run({})["avisos"] == []
        e.escribir("respaldo/revisadas.json", '["' + base + '0941-dazmond-revision.md"]')
        assert m.run({})["metrica"] == 1
        shutil.rmtree(os.path.join(e.tmp, "noche", "propuestas"))
        assert m.run({})["ok"] is False


def prueba_ceo_sincronia():
    m = cargar("m_ceo_sincronia")
    with Entorno():
        estado = {"texto": "Informe\n**10 de 14 en verde**\n", "fecha": comun.iso(comun.ahora() - dt.timedelta(hours=1))}
        comun.raw = lambda repo, ruta, rama="main": estado["texto"]
        comun.gh = lambda ruta, *a, **k: (200, [{"commit": {"committer": {"date": estado["fecha"]}}}])
        r = m.run({})
        assert r["metrica"] == 4 and r["avisos"] == [] and "10 de 14" in r["detalle"], r
        estado["fecha"] = comun.iso(comun.ahora() - dt.timedelta(hours=6))
        estado["texto"] = "**9 de 14 en verde**"
        r = m.run({})
        assert r["metrica"] == 5 and len(r["avisos"]) == 2, r
        r = m.run({})
        assert r["avisos"] == [], r
        comun.raw = lambda *a, **k: None
        assert m.run({})["ok"] is False
        def roto(*a, **k):
            raise OSError("x")
        comun.raw = lambda *a, **k: "**9 de 14 en verde**"
        comun.gh = roto
        try:
            m.run({})
            raise SystemExit("debía lanzar para que el ejecutor lo marque como fallo")
        except OSError:
            pass


def prueba_ramas_viejas():
    m = cargar("m_ramas_viejas")
    m.NEGOCIOS = [{"nombre": "A", "repo": "x/a", "dominio": ""}, {"nombre": "B", "repo": "x/b", "dominio": ""}]
    viejo = comun.iso(comun.ahora() - dt.timedelta(days=20))
    nuevo = comun.iso(comun.ahora() - dt.timedelta(days=1))
    estado = {"nueva_rama": False}

    def gh(ruta, *a, **k):
        if ruta.startswith("/repos/x/b"):
            return 500, "error"
        if "/branches" in ruta:
            ramas = [{"name": "main", "commit": {"sha": "m"}}, {"name": "vieja", "commit": {"sha": "v"}},
                     {"name": "conpr", "commit": {"sha": "v"}}, {"name": "fresca", "commit": {"sha": "n"}}]
            if estado["nueva_rama"]:
                ramas.append({"name": "otra", "commit": {"sha": "v"}})
            return 200, ramas
        if "/pulls" in ruta:
            return 200, [{"head": {"ref": "conpr"}}]
        if "/commits/" in ruta:
            return 200, {"commit": {"committer": {"date": nuevo if ruta.endswith("/n") else viejo}}}
        return 404, ""
    with Entorno():
        comun.gh = gh
        r = m.run({})
        assert r["ok"] and r["metrica"] == 1 and "1 sin leer" in r["detalle"], r
        assert r["avisos"] == []  # primera pasada: línea base
        assert m.run({})["avisos"] == []
        estado["nueva_rama"] = True
        r = m.run({})
        assert r["metrica"] == 2 and len(r["avisos"]) == 1 and "otra" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        def roto(*a, **k):
            raise OSError("x")
        comun.gh = roto
        assert m.run({})["ok"] is False


def prueba_tokens_caducados():
    m = cargar("m_tokens_caducados")
    m.NEGOCIOS = [{"nombre": "A", "repo": "x/a", "dominio": ""}, {"nombre": "B", "repo": "x/b", "dominio": ""},
                  {"nombre": "C", "repo": "x/c", "dominio": ""}]
    ahora = comun.iso()

    def gh(ruta, *a, **k):
        repo = ruta.split("/")[3]
        if repo == "c":
            raise OSError("red")
        if "/actions/runs?" in ruta:
            return 200, {"workflow_runs": [{"id": 7, "created_at": ahora}]}
        if ruta.endswith("/jobs"):
            return 200, {"jobs": [{"id": 9, "conclusion": "failure"}]}
        if ruta.endswith("/logs"):
            if repo == "a":
                return 200, "paso 1\nenv GH_TOKEN: ***\nError: Bad credentials (401)\n"
            return 200, "env GH_TOKEN: ***\nTraceback: KeyError\n"
        return 404, ""
    with Entorno():
        comun.gh = gh
        r = m.run({})
        assert r["ok"] and r["metrica"] == 1 and len(r["avisos"]) == 1 and "x/a" in r["avisos"][0], r
        assert "***" not in r["avisos"][0] and "Bad credentials" not in r["avisos"][0]
        r = m.run({})
        assert r["metrica"] == 1 and r["avisos"] == [], r
        def roto(*a, **k):
            raise OSError("x")
        comun.gh = roto
        assert m.run({})["ok"] is False


if __name__ == "__main__":
    for nombre, fn in list(globals().items()):
        if nombre.startswith("prueba_"):
            fn()
            print("OK", nombre)
    print("Todas las pruebas OK")
