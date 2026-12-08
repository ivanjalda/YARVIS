#!/usr/bin/env python3
"""Pruebas en seco de los 7 motores de salud (red simulada)."""
import importlib.util
import os
import shutil
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, negocios  # noqa: E402


def cargar(nombre):
    ruta = os.path.join(RAIZ, "motores", nombre + ".py")
    spec = importlib.util.spec_from_file_location("t_" + nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Entorno:
    def __init__(self):
        self.tmp = tempfile.mkdtemp()
        self.orig = {k: getattr(comun, k) for k in ("ESTADO", "http_json", "gh", "raw")}

    def __enter__(self):
        comun.ESTADO = self.tmp
        self.token = os.environ.pop("GH_TOKEN", None)
        return self

    def __exit__(self, *a):
        if self.token is not None:
            os.environ["GH_TOKEN"] = self.token
        for k, v in self.orig.items():
            setattr(comun, k, v)
        shutil.rmtree(self.tmp)


def hace(h):
    return comun.iso(comun.ahora() - __import__("datetime").timedelta(hours=h))


def prueba_negocios():
    assert len(negocios.NEGOCIOS) == 19
    assert all({"nombre", "repo", "dominio"} <= set(n) for n in negocios.NEGOCIOS)


def prueba_salud_workflows():
    m = cargar("m_salud_workflows")
    estado = {"mal": True}

    def gh(ruta, *a, **k):
        if "dazmond-store" in ruta:
            concl = "failure" if estado["mal"] else "success"
            return 200, {"workflow_runs": [
                {"workflow_id": 1, "name": "build", "status": "completed", "conclusion": concl, "html_url": "u"},
                {"workflow_id": 1, "name": "build", "status": "completed", "conclusion": "success"},
                {"workflow_id": 2, "name": "otro", "status": "completed", "conclusion": "success"}]}
        return 200, {"workflow_runs": []}
    with Entorno():
        comun.gh = gh
        r = m.run({})
        assert r["ok"] and r["metrica"] == 1 and len(r["avisos"]) == 1 and "build" in r["avisos"][0], r
        r = m.run({})
        assert r["metrica"] == 1 and r["avisos"] == [], r
        estado["mal"] = False
        r = m.run({})
        assert r["metrica"] == 0 and len(r["avisos"]) == 1 and "arreglado" in r["avisos"][0], r
        comun.gh = lambda *a, **k: (0, "sin red")
        r = m.run({})
        assert r["ok"] is False and r["detalle"], r
        comun.gh = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom"))
        assert m.run({})["ok"] is False


def prueba_directores_frescos():
    m = cargar("m_directores_frescos")
    datos = {"sports-edge": hace(10), "Visados": None}

    def raw(repo, ruta, rama="main"):
        nombre = repo.split("/")[-1]
        v = datos.get(nombre, hace(1))
        return None if v is None else '{"actualizado": "%s"}' % v
    with Entorno():
        comun.raw = raw
        comun.gh = lambda *a, **k: (404, {})
        r = m.run({})
        # 19 repos, 2 privados se saltan sin GH_TOKEN
        assert r["ok"] and r["metrica"] == 2, r
        assert len(r["avisos"]) == 1 and "sports-edge" in r["avisos"][0] and "Visados" in r["avisos"][0], r
        r = m.run({})
        assert r["avisos"] == [], r
        datos["sports-edge"] = hace(2)
        r = m.run({})
        assert r["metrica"] == 1 and "sports-edge" in r["avisos"][0], r
        comun.raw = lambda *a, **k: (_ for _ in ()).throw(OSError("red"))
        r = m.run({})
        assert r["ok"] is False and r["detalle"], r
        comun.raw = lambda *a, **k: None
        r = m.run({})
        assert r["ok"] is False and "conexión" in r["detalle"], r


def prueba_webs_vivas():
    m = cargar("m_webs_vivas")
    caida = {"dazmond.com"}

    def hj(url, *a, **k):
        return (500, "") if any(d in url for d in caida) else (200, "<html>")
    with Entorno():
        comun.http_json = hj
        r = m.run({})
        assert r["ok"] and r["metrica"] == 15 and "dazmond.com" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        caida.clear()
        r = m.run({})
        assert r["metrica"] == 16 and "recuperada" in r["avisos"][0], r
        comun.http_json = lambda *a, **k: (0, "sin red")
        r = m.run({})
        assert r["ok"] is False and r["detalle"], r


def prueba_certificados():
    m = cargar("m_certificados")
    dias = {"x": 60}

    def fake(d):
        if d == "dazmond.com":
            return dias["x"]
        return 90
    m._dias = fake
    with Entorno():
        r = m.run({})
        assert r["ok"] and r["metrica"] == 60 and r["avisos"] == [], r
        dias["x"] = 10
        r = m.run({})
        assert r["metrica"] == 10 and "dazmond.com" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        dias["x"] = 2
        assert "dazmond.com" in m.run({})["avisos"][0]
        dias["x"] = 80
        assert "renovado" in m.run({})["avisos"][0]

        def roto(d):
            raise OSError("sin red")
        m._dias = roto
        r = m.run({})
        assert r["ok"] is False and r["detalle"], r


def prueba_dns():
    m = cargar("m_dns")
    mal = {"promozia.com"}
    m._resuelve = lambda d: d not in mal
    with Entorno():
        r = m.run({})
        assert r["ok"] and r["metrica"] == 15 and "promozia.com" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        mal.clear()
        r = m.run({})
        assert r["metrica"] == 16 and "vuelve" in r["avisos"][0], r
        m._resuelve = lambda d: False
        r = m.run({})
        assert r["ok"] is False and r["detalle"], r


def prueba_sitemaps():
    m = cargar("m_sitemaps")
    n = {"v": 100}

    def hj(url, *a, **k):
        if "dazmond.com" in url:
            return 200, "".join("<loc>https://x/%d</loc>" % i for i in range(n["v"]))
        if "valmontco.com" in url:
            return 404, ""
        return 200, "<urlset><loc>https://a</loc><loc>https://b</loc></urlset>"
    with Entorno():
        comun.http_json = hj
        r = m.run({})
        assert r["ok"] and r["metrica"] == 100 + 14 * 2, r
        assert len(r["avisos"]) == 1 and "valmontco.com" in r["avisos"][0], r
        # mismo día: reescribe, sin avisos nuevos
        assert m.run({})["avisos"] == []
        # simula que lo guardado es de ayer y hoy baja un 30 %
        ruta = os.path.join(comun.ESTADO, "sitemaps_datos.json")
        d = comun.leer_json(ruta)
        d["series"]["dazmond.com"] = [{"dia": "2000-01-01", "n": 100}]
        comun.guardar_json(ruta, d)
        n["v"] = 70
        r = m.run({})
        assert any("20 %" in a and "dazmond.com" in a for a in r["avisos"]), r
        d = comun.leer_json(ruta)
        d["series"]["dazmond.com"] = [{"dia": "2000-01-01", "n": 100}]
        comun.guardar_json(ruta, d)
        n["v"] = 90
        assert not any("20 %" in a for a in m.run({})["avisos"])
        comun.http_json = lambda *a, **k: (0, "sin red")
        r = m.run({})
        assert r["ok"] is False and r["detalle"], r


def prueba_pr_abiertas():
    m = cargar("m_pr_abiertas")
    prs = {"l": [{"number": 1, "title": "vieja", "created_at": hace(100)},
                 {"number": 2, "title": "nueva", "created_at": hace(1)}]}

    def gh(ruta, *a, **k):
        return (200, prs["l"]) if "/dazmond-store/" in ruta else (200, [])
    with Entorno():
        comun.gh = gh
        r = m.run({})
        assert r["ok"] and r["metrica"] == 1 and len(r["avisos"]) == 1 and "dazmond-store#1" in r["avisos"][0], r
        r = m.run({})
        assert r["avisos"] == [] and r["metrica"] == 1, r
        prs["l"] = []
        r = m.run({})
        assert r["metrica"] == 0 and "ninguna" in r["avisos"][0], r
        comun.gh = lambda *a, **k: (0, "sin red")
        r = m.run({})
        assert r["ok"] is False and r["detalle"], r


if __name__ == "__main__":
    for nombre, fn in list(globals().items()):
        if nombre.startswith("prueba_"):
            fn()
            print("OK", nombre)
    print("Todas las pruebas de salud OK")
