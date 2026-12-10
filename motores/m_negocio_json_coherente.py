"""Motor: comprueba que negocio.json de cada repo dice el mismo dominio y nombre que la lista oficial."""
from motores import comun, util_negocio, util_t4, util_t6d

NOMBRE = "negocio_json_coherente"
FUNCION = "Si el repo tiene negocio.json (o yarvis/negocio.json), comprueba que su dominio y su nombre coinciden con los de negocios.py"
METRICA = "repos con negocio.json que no coincide"
CADA_HORAS = 24
RUTAS = ("negocio.json", "yarvis/negocio.json")
CLAVES_DOMINIO = ("dominio", "domain", "sitio_web", "website", "web")
CLAVES_NOMBRE = ("nombre", "name", "marca", "brand")
ANIDADOS = ("negocio", "business", "empresa", "marca", "identidad", "brand")


def _buscar(d, claves):
    """Primer valor de texto de esas claves en el nivel superior o en un bloque anidado conocido."""
    niveles = [d] + [d[k] for k in ANIDADOS if isinstance(d.get(k), dict)]
    for nivel in niveles:
        for k in claves:
            v = nivel.get(k)
            if isinstance(v, str) and v.strip():
                return v.strip()
    return None


def diferencias(n, datos):
    """{codigo: texto} de lo que no coincide entre el negocio.json y negocios.py."""
    p = {}
    if not isinstance(datos, dict):
        return p
    dom = _buscar(datos, CLAVES_DOMINIO)
    if dom and n.get("dominio") and util_t6d.norm_dominio(dom) != util_t6d.norm_dominio(n["dominio"]):
        p["dominio"] = f"En negocio.json el dominio es «{dom[:60]}» y en la lista oficial es {n['dominio']}; conviene ponerlos iguales."
    nom = _buscar(datos, CLAVES_NOMBRE)
    if nom:
        a, b = util_t6d.norm_nombre(nom), util_t6d.norm_nombre(n["nombre"])
        if a != b and not (min(len(a), len(b)) >= 4 and (a in b or b in a)):
            p["nombre"] = f"En negocio.json el nombre es «{nom[:60]}» y en la lista oficial es «{n['nombre']}»; conviene ponerlos iguales."
    return p


def run(ctx):
    vistos = {}

    def comprobar(n):
        textos = [util_t6d.texto_json(n["repo"], r) for r in RUTAS]
        for t in textos:
            if t:
                datos = util_t6d.json_cargado(t)
                p = diferencias(n, datos)
                for cod, txt in p.items():
                    vistos[(util_negocio.corto(n["repo"]), cod)] = txt
                return {"cargo": True, "problemas": p}
        c, _ = comun.gh(f"/repos/{n['repo']}")
        return {"cargo": c == 200, "problemas": {}}  # sin negocio.json: nada que comparar

    r = util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx, False), que="repos")
    if r["ok"] and vistos:
        r["detalle"] = util_t4.recortar(r["detalle"] + " · " + " ".join(f"{k}: {t}" for (k, _), t in sorted(vistos.items())))
    return r
