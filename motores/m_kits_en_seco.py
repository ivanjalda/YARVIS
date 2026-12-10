"""Motor: cuenta los negocios cuyo kit de motores sigue en modo seco (solo lectura en GitHub)."""
import json
import re

from motores import comun, util_negocio, util_t4

NOMBRE = "kits_en_seco"
FUNCION = "Mira la configuración del kit de motores de cada repo y avisa de los negocios que siguen en modo seco (lo que enciende el apartado 10 de autorizaciones)"
METRICA = "negocios con el kit de motores en modo seco"
CADA_HORAS = 24
PATRONES = ["yarvis/kit.json", "kit/config.json", ".github/workflows/kit-*.yml", ".github/workflows/kit-*.yaml"]
MAX_ARCHIVOS = 6
VERDAD = ("true", "1", "si", "sí", "yes", "on")
LINEA = re.compile(r"""(?im)^\s*(?:-\s*)?["']?seco["']?\s*[:=]\s*["']?(true|1|si|sí|yes|on)["']?\s*,?\s*(?:#.*)?$""")


def _busca(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() == "seco" and (v is True or (isinstance(v, (str, int)) and not isinstance(v, bool) and str(v).strip().lower() in VERDAD)):
                return True
            if _busca(v):
                return True
    elif isinstance(obj, list):
        return any(_busca(x) for x in obj)
    return False


def es_seco(texto, ruta):
    if ruta.endswith(".json"):
        try:
            return _busca(json.loads(texto))
        except Exception:  # noqa: BLE001
            pass
    return bool(LINEA.search(texto or ""))


def run(ctx):
    def comprobar(n):
        rutas = util_negocio.arbol(n["repo"])
        if rutas is None:
            return {"cargo": False}
        en_seco, ilegibles = [], 0
        for r in util_negocio.filtrar(rutas, PATRONES)[:MAX_ARCHIVOS]:
            try:
                txt = comun.raw(n["repo"], r)
            except Exception:  # noqa: BLE001
                txt = None
            if txt is None:
                ilegibles += 1
            elif es_seco(txt, r):
                en_seco.append(r)
        if en_seco:
            return {"cargo": True, "problemas": {"seco": f"El kit de motores está en modo seco ({en_seco[0]})."}}
        if ilegibles:
            return {"cargo": False}  # ante la duda no se cambia nada
        return {"cargo": True, "problemas": {}}

    r = util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx), que="repos")
    if r["ok"]:
        r["detalle"] = util_t4.recortar(r["detalle"].replace(" problemas", " negocios con el kit en modo seco", 1))
    return r
