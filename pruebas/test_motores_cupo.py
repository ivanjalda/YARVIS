"""Pruebas: lecturas de GitHub reutilizadas en una pasada y cupo por hora agotado."""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun  # noqa: E402


def _con(falsa, fn):
    viejo = comun.http_json, comun.CACHE_ACTIVA, comun.CUPO_AGOTADO, dict(comun._CACHE)
    comun.http_json = falsa
    comun._CACHE.clear()
    try:
        fn()
    finally:
        comun.http_json, comun.CACHE_ACTIVA, comun.CUPO_AGOTADO = viejo[0], viejo[1], viejo[2]
        comun._CACHE.clear()
        comun._CACHE.update(viejo[3])


def prueba_cache_reutiliza_lecturas():
    llamadas = []

    def falsa(url, cab=None, datos=None, metodo=None, espera=30):
        llamadas.append(url)
        return 200, {"ok": True}

    def fn():
        comun.CACHE_ACTIVA, comun.CUPO_AGOTADO = True, False
        assert comun.gh("/repos/a/b") == (200, {"ok": True})
        assert comun.gh("/repos/a/b") == (200, {"ok": True})
        assert len(llamadas) == 1, llamadas
        comun.CACHE_ACTIVA = False  # en las pruebas de cada motor no hay caché
        comun.gh("/repos/a/b")
        assert len(llamadas) == 2
    _con(falsa, fn)


def prueba_cupo_agotado_deja_de_preguntar():
    llamadas = []

    def falsa(url, cab=None, datos=None, metodo=None, espera=30):
        llamadas.append(url)
        return 403, {"message": "API rate limit exceeded for user"}

    def fn():
        comun.CACHE_ACTIVA, comun.CUPO_AGOTADO = True, False
        c, _ = comun.gh("/repos/a/b")
        assert c == 0 and comun.CUPO_AGOTADO
        c2, _ = comun.gh("/repos/a/c")
        assert c2 == 0 and len(llamadas) == 1, llamadas
    _con(falsa, fn)


def prueba_403_normal_no_es_cupo():
    def falsa(url, cab=None, datos=None, metodo=None, espera=30):
        return 403, {"message": "Resource not accessible by integration"}

    def fn():
        comun.CACHE_ACTIVA, comun.CUPO_AGOTADO = True, False
        c, _ = comun.gh("/repos/a/b/actions/secrets")
        assert c == 403 and not comun.CUPO_AGOTADO
    _con(falsa, fn)


if __name__ == "__main__":
    for nombre, fn in list(globals().items()):
        if nombre.startswith("prueba_"):
            fn()
            print("OK", nombre)
    print("Todas las pruebas OK")
