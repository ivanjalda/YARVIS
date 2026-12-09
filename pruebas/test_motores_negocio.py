#!/usr/bin/env python3
"""Pruebas de los 10 motores de negocio (tanda 2) con red simulada."""
import datetime as dt
import importlib.util
import json
import os
import shutil
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, negocios  # noqa: E402

REPO_A = negocios.NEGOCIOS[0]["repo"]  # dazmond-store


def cargar(nombre):
    ruta = os.path.join(RAIZ, "motores", nombre + ".py")
    spec = importlib.util.spec_from_file_location("t2_" + nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Entorno:
    def __init__(self):
        self.tmp = tempfile.mkdtemp()
        self.orig = {k: getattr(comun, k) for k in ("ESTADO", "RAIZ", "http_json", "gh", "raw")}

    def __enter__(self):
        comun.ESTADO = os.path.join(self.tmp, "estado")
        comun.RAIZ = self.tmp
        self.env = {k: os.environ.pop(k, None) for k in ("GH_TOKEN", "STRIPE_KEY")}
        return self

    def __exit__(self, *a):
        for k, v in self.env.items():
            if v is not None:
                os.environ[k] = v
            else:
                os.environ.pop(k, None)
        for k, v in self.orig.items():
            setattr(comun, k, v)
        shutil.rmtree(self.tmp)


def hace(h):
    return comun.iso(comun.ahora() - dt.timedelta(hours=h))


def repo_falso(archivos):
    """gh y raw simulados: {repo: {ruta: objeto}}; devuelve (gh_base, raw)."""
    def gh(ruta, *a, **k):
        for repo, fs in archivos.items():
            if f"/repos/{repo}/git/trees/" in ruta:
                return 200, {"tree": [{"path": p, "type": "blob"} for p in fs]}
        if "/git/trees/" in ruta:
            return 200, {"tree": []}
        return 404, {}

    def raw(repo, ruta, rama="main"):
        o = archivos.get(repo, {}).get(ruta)
        return None if o is None else json.dumps(o)
    return gh, raw


def sin_memoria_en_seco(m, nombre):
    assert not os.path.exists(os.path.join(comun.ESTADO, nombre + "_datos.json")), "el modo seco guardó memoria"


def fallo_de_red(m):
    comun.gh = lambda *a, **k: (0, "sin red")
    comun.http_json = lambda *a, **k: (0, "sin red")
    comun.raw = lambda *a, **k: None
    r = m.run({})
    assert r["ok"] is False and r["detalle"], r
    comun.gh = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom"))
    assert m.run({})["ok"] is False


def prueba_cargan_y_sin_repetidos():
    import motores.ejecutar as ej
    motores, errores = ej.cargar(os.path.join(RAIZ, "motores"))
    assert not errores, errores
    nuevos = {"ventas_stripe", "suscriptores", "publicaciones_redes", "viralidad", "previsiones",
              "motores_por_negocio", "workflows_desactivados", "tamano_repos", "issues_abiertas", "kits_negocio"}
    assert nuevos <= {m.NOMBRE for m in motores}
    assert len({m.NOMBRE for m in motores}) == len(motores)


def prueba_ventas_stripe():
    m = cargar("m_ventas_stripe")
    peticiones = []
    cobros = {"data": [
        {"id": "ch_1", "paid": True, "refunded": False, "amount": 2500, "currency": "usd", "billing_details": {"name": "Ana", "email": "a@x.com"}},
        {"id": "ch_2", "paid": True, "refunded": False, "amount": 1000, "currency": "eur"},
        {"id": "ch_3", "paid": False, "refunded": False, "amount": 900, "currency": "usd"}]}

    def http(url, cab=None, datos=None, metodo=None, espera=30):
        peticiones.append((url, datos, metodo, cab))
        if "/charges" in url:
            return 200, cobros
        if "/subscriptions" in url:
            return 200, {"data": [{"id": "s1"}, {"id": "s2"}], "has_more": False}
        return 404, {}
    with Entorno():
        comun.http_json = http
        r = m.run({})  # sin clave
        assert r["ok"] is True and r["metrica"] is None and "sin clave" in r["detalle"] and not peticiones, r
        os.environ["STRIPE_KEY"] = "sk_test_x"
        r = m.run({})  # primera vez: línea base, sin avisos
        assert r["ok"] and r["metrica"] == 2 and r["avisos"] == [] and "suscripciones activas: 2" in r["detalle"], r
        assert "25.00 USD" in r["detalle"] and "10.00 EUR" in r["detalle"], r
        cobros["data"].append({"id": "ch_4", "paid": True, "refunded": False, "amount": 4999, "currency": "usd",
                               "billing_details": {"name": "Luis", "email": "l@x.com"}})
        r = m.run({})
        assert len(r["avisos"]) == 1 and "49.99 USD" in r["avisos"][0], r
        assert "Luis" not in r["avisos"][0] and "@" not in r["avisos"][0]
        assert m.run({})["avisos"] == []  # no se repite
        assert peticiones and all(p[2] == "GET" and p[1] is None for p in peticiones), peticiones
        assert all(p[3]["Authorization"].startswith("Bearer ") for p in peticiones)
        comun.http_json = lambda *a, **k: (0, "sin red")
        antes = open(os.path.join(comun.ESTADO, "ventas_stripe_datos.json")).read()
        r = m.run({})
        assert r["ok"] is False
        assert open(os.path.join(comun.ESTADO, "ventas_stripe_datos.json")).read() == antes
    with Entorno():
        comun.http_json = http
        os.environ["STRIPE_KEY"] = "sk_test_x"
        m.run({"seco": True})
        sin_memoria_en_seco(m, "ventas_stripe")


def prueba_suscriptores():
    m = cargar("m_suscriptores")
    datos = {REPO_A: {"data/suscriptores.json": [{"x": 1}] * 3, "yarvis/estado.json": {"suscriptores": 2}}}
    with Entorno():
        gh, raw = repo_falso(datos)
        comun.gh, comun.raw = gh, raw
        r = m.run({})
        assert r["ok"] and r["metrica"] == 3 and r["avisos"] == [], r
        datos[REPO_A]["data/suscriptores.json"] = [{"x": 1}] * 5
        r = m.run({})
        assert r["metrica"] == 5 and len(r["avisos"]) == 1 and "2 suscriptores nuevos" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        fallo_de_red(m)
    with Entorno():
        comun.gh, comun.raw = repo_falso(datos)
        m.run({"seco": True})
        sin_memoria_en_seco(m, "suscriptores")


def prueba_publicaciones_redes():
    m = cargar("m_publicaciones_redes")
    cola = [{"estado": "publicado", "publicado_en": hace(3)}, {"estado": "publicado", "publicado_en": hace(30)},
            {"estado": "vetado"}, {"estado": "pendiente"}, {"estado": "pendiente"}]
    datos = {REPO_A: {"data/cola_redes.json": {"items": cola}}}
    with Entorno():
        comun.gh, comun.raw = repo_falso(datos)
        r = m.run({})
        assert r["ok"] and r["metrica"] == 1 and "1 vetadas" in r["detalle"] and "2 en espera" in r["detalle"], r
        assert r["avisos"] == [], r
        fallo_de_red(m)
    with Entorno():  # cola parada 4 días
        cola2 = [{"estado": "publicado", "publicado_en": hace(96)}, {"estado": "pendiente"}]
        comun.gh, comun.raw = repo_falso({REPO_A: {"data/cola_redes.json": cola2}})
        r = m.run({})
        assert r["metrica"] == 0 and len(r["avisos"]) == 1 and "sin publicar" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        cola2.append({"estado": "publicado", "publicado_en": hace(1)})
        comun.gh, comun.raw = repo_falso({REPO_A: {"data/cola_redes.json": cola2}})
        r = m.run({})
        assert r["metrica"] == 1 and r["avisos"] == []
    with Entorno():
        comun.gh, comun.raw = repo_falso({REPO_A: {"data/cola_redes.json": cola2[:2]}})
        m.run({"seco": True})
        sin_memoria_en_seco(m, "publicaciones_redes")


def prueba_viralidad():
    m = cargar("m_viralidad")
    v = {"muestras": 40, "mejor_gancho": "pregunta", "formatos": {"reel": 2.0, "carrusel": 5.5}, "mejor_hora": "19:00"}
    datos = {REPO_A: {"data/viralidad.json": v}, negocios.NEGOCIOS[1]["repo"]: {"data/viralidad.json": {"muestras": 3}}}
    with Entorno():
        comun.gh, comun.raw = repo_falso(datos)
        r = m.run({})
        assert r["ok"] and r["metrica"] == 1, r
        assert len(r["avisos"]) == 1 and "pregunta" in r["avisos"][0] and "carrusel" in r["avisos"][0] and "19:00" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        fallo_de_red(m)
    with Entorno():
        comun.gh, comun.raw = repo_falso(datos)
        m.run({"seco": True})
        sin_memoria_en_seco(m, "viralidad")


def prueba_previsiones():
    m = cargar("m_previsiones")
    datos = {REPO_A: {"data/prediccion_semanal.json": {"fecha": hace(24), "partidos": [1]}},
             negocios.NEGOCIOS[1]["repo"]: {"data/prediccion.json": {"demo": True, "x": 1}}}
    with Entorno():
        comun.gh, comun.raw = repo_falso(datos)
        r = m.run({})
        assert r["ok"] and r["metrica"] == 1, r
        datos[negocios.NEGOCIOS[1]["repo"]]["data/prediccion.json"] = {"fecha": hace(5), "x": [1]}
        r = m.run({})
        assert r["metrica"] == 2 and len(r["avisos"]) == 1, r
        assert m.run({})["avisos"] == []
        fallo_de_red(m)
    with Entorno():
        comun.gh, comun.raw = repo_falso(datos)
        m.run({"seco": True})
        sin_memoria_en_seco(m, "previsiones")


def _workflows(estados):
    def gh(ruta, *a, **k):
        if "/actions/workflows" in ruta:
            repo = ruta.split("/repos/")[1].split("/actions")[0]
            return 200, {"workflows": [{"id": i, "name": f"w{i}", "state": s} for i, s in enumerate(estados.get(repo, []))]}
        return 404, {}
    return gh


def prueba_motores_por_negocio():
    m = cargar("m_motores_por_negocio")
    estados = {REPO_A: ["active"] * 9 + ["disabled_inactivity"]}
    with Entorno():
        comun.gh = _workflows(estados)
        r = m.run({})
        assert r["ok"] and r["metrica"] == len(negocios.NEGOCIOS) and r["avisos"] == [], r
        estados[REPO_A] = ["active"] * 10
        r = m.run({})
        assert r["metrica"] == len(negocios.NEGOCIOS) - 1 and len(r["avisos"]) == 1 and "10 motores" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        fallo_de_red(m)
    with Entorno():
        comun.gh = _workflows(estados)
        m.run({"seco": True})
        sin_memoria_en_seco(m, "motores_por_negocio")


def prueba_workflows_desactivados():
    m = cargar("m_workflows_desactivados")
    estados = {REPO_A: ["active", "disabled_inactivity"]}
    with Entorno():
        comun.gh = _workflows(estados)
        r = m.run({})
        assert r["ok"] and r["metrica"] == 1 and len(r["avisos"]) == 1 and "w1" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        estados[REPO_A] = ["active", "disabled_inactivity", "disabled_manually"]
        r = m.run({})
        assert r["metrica"] == 2 and len(r["avisos"]) == 1 and "w2" in r["avisos"][0] and "w1" not in r["avisos"][0], r
        fallo_de_red(m)
    with Entorno():
        comun.gh = _workflows(estados)
        m.run({"seco": True})
        sin_memoria_en_seco(m, "workflows_desactivados")


def prueba_tamano_repos():
    m = cargar("m_tamano_repos")
    tam = {REPO_A: 100 * 1024}

    def gh(ruta, *a, **k):
        repo = ruta.split("/repos/")[1]
        return 200, {"size": tam.get(repo, 1024)}
    with Entorno():
        comun.gh = gh
        r = m.run({})
        assert r["ok"] and r["metrica"] == 0 and r["avisos"] == [], r
        tam[REPO_A] = 130 * 1024  # +30 %
        r = m.run({})
        assert len(r["avisos"]) == 1 and "30 %" in r["avisos"][0], r
        tam[REPO_A] = 135 * 1024  # +3,8 %
        assert m.run({})["avisos"] == []
        tam[REPO_A] = 950 * 1024
        r = m.run({})
        assert r["metrica"] == 1 and any("900 MB" in a for a in r["avisos"]), r
        tam[REPO_A] = 951 * 1024
        assert m.run({})["avisos"] == []
        fallo_de_red(m)
    with Entorno():
        comun.gh = gh
        m.run({"seco": True})
        sin_memoria_en_seco(m, "tamano_repos")


def prueba_issues_abiertas():
    m = cargar("m_issues_abiertas")
    issues = {REPO_A: [{"number": 1, "title": "mantenimiento", "user": {"login": "github-actions[bot]", "type": "Bot"}},
                       {"number": 2, "title": "pr", "pull_request": {"url": "u"}, "user": {"login": "x"}},
                       {"number": 3, "title": "idea", "user": {"login": "ivanjalda", "type": "User"}}]}

    def gh(ruta, *a, **k):
        repo = ruta.split("/repos/")[1].split("/issues")[0]
        return 200, issues.get(repo, [])
    with Entorno():
        comun.gh = gh
        r = m.run({})
        assert r["ok"] and r["metrica"] == 2 and len(r["avisos"]) == 1 and "de motores: 1" in r["avisos"][0], r
        assert m.run({})["avisos"] == []
        issues[REPO_A].append({"number": 9, "title": "n", "user": {"login": "y", "type": "User"}})
        r = m.run({})
        assert r["metrica"] == 3 and len(r["avisos"]) == 1, r
        fallo_de_red(m)
    with Entorno():
        comun.gh = gh
        m.run({"seco": True})
        sin_memoria_en_seco(m, "issues_abiertas")


def prueba_kits_negocio():
    m = cargar("m_kits_negocio")
    fechas = {}

    def gh(ruta, *a, **k):
        for archivo, dias in fechas.items():
            if archivo in ruta:
                f = comun.iso(comun.ahora() - dt.timedelta(days=dias))
                return 200, [{"commit": {"committer": {"date": f}}}]
        return 200, []
    with Entorno():
        carpeta = os.path.join(comun.RAIZ, "noche", "kits")
        os.makedirs(carpeta)
        for nombre in ("dazmond", "valmont"):
            open(os.path.join(carpeta, nombre + ".md"), "w").write("kit")
        fechas.update({"dazmond.md": 3, "valmont.md": 20})
        comun.gh = gh
        r = m.run({})
        assert r["ok"] and r["metrica"] == 1, r
        assert any("Valmont" in a for a in r["avisos"]) and any("sin kit" in a for a in r["avisos"]), r
        assert m.run({})["avisos"] == []
        fechas["valmont.md"] = 1
        r = m.run({})
        assert r["metrica"] == 0 and r["avisos"] == [], r
        comun.gh = lambda *a, **k: (0, "sin red")
        r = m.run({})
        assert r["ok"] is False
    with Entorno():
        comun.gh = gh
        m.run({"seco": True})
        sin_memoria_en_seco(m, "kits_negocio")


if __name__ == "__main__":
    for nombre, fn in list(globals().items()):
        if nombre.startswith("prueba_"):
            fn()
            print("OK", nombre)
    print("Todas las pruebas de negocio OK")
