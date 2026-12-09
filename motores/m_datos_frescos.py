"""Motor: mira si los data/*.json de cada repo (los que muestra la web) se actualizaron en las últimas 48 h."""
import re
import urllib.parse

from motores import util_negocio, util_t3
from motores import comun

NOMBRE = "datos_frescos"
FUNCION = "Mira el último commit de cada data/*.json de los repos y avisa de los que llevan más de 48 h sin actualizarse"
METRICA = "archivos de datos con más de 48 h sin actualizar"
CADA_HORAS = 12
HORAS = 48
MAXIMO = 8
EXCLUIR = re.compile(r"(?i)config|schema|esquema|ejemplo|example|manifest|catalogo|catálogo|semilla|seed|plantilla|template")


def run(ctx):
    ahora = comun.ahora()

    def comprobar(n):
        rutas = util_negocio.arbol(n["repo"])
        if rutas is None:
            return {"cargo": False}
        datos = [r for r in util_negocio.filtrar(rutas, ["data/*.json"]) if not EXCLUIR.search(r)][:MAXIMO]
        problemas, leidos = {}, 0
        for r in datos:
            f = util_t3.fecha_commit(n["repo"], urllib.parse.quote(r))
            if f is None:
                continue
            leidos += 1
            horas = (ahora - f).total_seconds() / 3600
            if horas > HORAS:
                cod = "datos_" + r.replace("/", "_").replace("|", "_")
                problemas[cod] = f"{r} lleva {int(horas // 24)} días sin actualizarse."
        if datos and leidos == 0:
            return {"cargo": False}
        return {"cargo": True, "problemas": problemas, "cuenta": len(problemas)}
    r = util_t3.correr_repos(NOMBRE, comprobar, ctx, suma=True, que="repos")
    if r["ok"]:
        r["detalle"] = r["detalle"].replace("avisos", "archivos de datos parados")
    return r
