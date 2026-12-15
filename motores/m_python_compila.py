"""Motor: comprueba que los archivos Python principales de cada repo no tienen errores de escritura (sin ejecutarlos)."""

from motores import util_t6b, util_t7c

NOMBRE = "python_compila"
FUNCION = "Lee hasta 12 archivos .py de la raíz y de scripts/ o motores/ de cada repo y avisa de los que Python no puede entender"
METRICA = "archivos Python con error de escritura"
CADA_HORAS = 24
MAXIMO = 12
CARPETAS = ("scripts", "motores")


def candidatos(blobs):
    rutas = [b["path"] for b in blobs if b["path"].endswith(".py")]
    raiz = sorted(r for r in rutas if "/" not in r)
    otras = sorted(r for r in rutas if r.count("/") == 1 and r.split("/")[0] in CARPETAS)
    return raiz + otras


def error_de(texto, ruta):
    """Texto del error de sintaxis o None. Solo compila, nunca ejecuta."""
    try:
        compile(texto, ruta, "exec", dont_inherit=True)
    except SyntaxError as e:
        return f"línea {e.lineno}" if e.lineno else "sintaxis"
    except Exception:  # noqa: BLE001  (p. ej. caracteres nulos: no se opina)
        return None
    return None


def run(ctx):
    def comprobar(n):
        repo = n["repo"]
        blobs = util_t6b.arbol(repo)
        if blobs is None:
            return {"cargo": False}
        previas = util_t7c.previos(NOMBRE, repo, "py:")
        rutas = util_t7c.elegir(candidatos(blobs), previas, MAXIMO)
        textos = util_t7c.leer_textos(repo, rutas) if rutas else {}
        if textos is None:
            return {"cargo": False}
        problemas = {}
        for r in rutas:
            e = error_de(textos[r], r)
            if e:
                problemas["py:" + util_t7c.codigo_seguro(r)] = f"El archivo {r} tiene un error de escritura ({e}) y Python no lo entiende."
        return {"cargo": True, "problemas": problemas}

    return util_t6b.correr(NOMBRE, comprobar, ctx, que="repos")
