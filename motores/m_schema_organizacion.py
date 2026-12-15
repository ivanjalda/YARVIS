"""Motor: los datos estructurados de organización de la portada llevan el nombre de la marca."""
import json

from motores import util_t6c, util_t7a, webs

NOMBRE = "schema_organizacion"
FUNCION = "Comprueba que el JSON-LD de organización o tienda de la portada (Organization, OnlineStore, Store, WebSite) tiene un name que se parece a la marca"
METRICA = "webs con el nombre de organización del JSON-LD distinto a la marca"
CADA_HORAS = 24
TIPOS = {"organization", "onlinestore", "store", "website"}


def nodos(obj):
    if isinstance(obj, list):
        for x in obj:
            yield from nodos(x)
    elif isinstance(obj, dict):
        yield obj
        for v in obj.values():
            if isinstance(v, (list, dict)):
                yield from nodos(v)


def tipos(nodo):
    t = nodo.get("@type")
    return {str(x).lower() for x in (t if isinstance(t, list) else [t])}


def analizar(n, html):
    claves = util_t7a.claves_marca(n)
    nombres = []
    for texto in webs.Pagina(html).ldjson:
        try:
            datos = json.loads(texto)
        except Exception:  # noqa: BLE001  JSON roto: lo vigila otro motor
            continue
        for nodo in nodos(datos):
            if tipos(nodo) & TIPOS and isinstance(nodo.get("name"), str) and nodo["name"].strip():
                nombres.append(nodo["name"].strip())
    propios = [x for x in nombres if "community16" not in util_t7a.compacto(x)]
    if not propios or not claves:
        return {}
    for x in propios:
        c = util_t7a.compacto(x)
        if any(k in c for k in claves) or (len(c) >= 4 and any(c in k for k in claves)):
            return {}
    return {"schema_nombre": f"Los datos estructurados de la portada llaman a la organización «{propios[0][:50]}» y no se parece a {n['nombre']}."}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
