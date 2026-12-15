"""Motor: URGENTE si un archivo de código tiene una clave escrita a mano (solo repo y archivo, nunca el valor)."""
from motores import util_t6b, util_t7c

NOMBRE = "claves_en_codigo"
FUNCION = "Busca claves escritas a mano en hasta 30 archivos .py, .js, .html y .json de cada repo; nunca muestra el valor"
METRICA = "archivos con una clave escrita a mano"
CADA_HORAS = 24
MAXIMO = 30
LIMITE_TAM = 300 * 1024
EXT = (".py", ".js", ".html", ".json")
IGNORAR = {"node_modules", "vendor", ".git", "test", "tests", "__tests__", "pruebas", "fixtures", "testdata", "dist"}


def candidatos(blobs):
    sal = []
    for b in blobs:
        r = b["path"]
        base = r.lower().rsplit("/", 1)[-1]
        if not base.endswith(EXT) or base.endswith(".min.js") or base in ("package-lock.json", "yarn.lock"):
            continue
        if any(p.lower() in IGNORAR for p in r.split("/")[:-1]):
            continue
        tam = b.get("size")
        if isinstance(tam, (int, float)) and not isinstance(tam, bool) and tam > LIMITE_TAM:
            continue
        sal.append(r)
    return sorted(sal, key=lambda r: (EXT.index(next(e for e in EXT if r.lower().endswith(e))), r))


def run(ctx):
    def comprobar(n):
        repo = n["repo"]
        blobs = util_t6b.arbol(repo)
        if blobs is None:
            return {"cargo": False}
        previas = util_t7c.previos(NOMBRE, repo, "clave:")
        rutas = util_t7c.elegir(candidatos(blobs), previas, MAXIMO)
        textos = util_t7c.leer_textos(repo, rutas) if rutas else {}
        if textos is None:
            return {"cargo": False}
        problemas = {}
        for r in rutas:
            if util_t7c.tiene_clave(textos[r], ignorar_aiza_firebase=True):
                problemas["clave:" + util_t7c.codigo_seguro(r)] = (
                    f"URGENTE: el archivo {r} parece tener una clave escrita a mano; conviene quitarla y cambiarla por una nueva.")
        return {"cargo": True, "problemas": problemas}

    return util_t6b.correr(NOMBRE, comprobar, ctx, que="repos", linea_base=False)
