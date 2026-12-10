"""Motor: avisa de archivos con pinta de secretos (claves, .env, credenciales) subidos a un repo. Solo mira nombres."""
import fnmatch

from motores import util_t4, util_t6b

NOMBRE = "archivos_sensibles_repo"
FUNCION = "Busca en cada repo archivos con pinta de secretos (.env, claves .pem/.key, credenciales); solo mira los nombres"
METRICA = "archivos con pinta de secreto en repos"
CADA_HORAS = 12
MAXIMO = 5  # por repo
EXACTOS = {"id_rsa", "credentials.json", "secrets.json"}
PATRONES = ("*.pem", "*.key", "*.p12", "service-account*.json")
INOFENSIVOS = (".example", ".sample", ".template", ".dist", ".tpl", ".tmpl", ".defaults")
CARPETAS_IGNORADAS = {"node_modules", "vendor", "fixtures", "testdata", "test", "tests", "example", "examples", ".git"}


def parece_secreto(ruta):
    partes = ruta.split("/")
    base = partes[-1].lower()
    if any(p.lower() in CARPETAS_IGNORADAS for p in partes[:-1]):
        return False
    if base.endswith(INOFENSIVOS):
        return False
    if base == ".env" or (base.startswith(".env.") and len(base) > 5):
        return True
    if base in EXACTOS:
        return True
    if base.startswith("public") or ".pub." in base:
        return False
    return any(fnmatch.fnmatch(base, p) for p in PATRONES)


def run(ctx):
    def comprobar(n):
        blobs = util_t6b.arbol(n["repo"])
        if blobs is None:
            return {"cargo": False}
        rutas = sorted(b["path"] for b in blobs if parece_secreto(b["path"]))
        problemas = {}
        for ruta in rutas[:MAXIMO]:
            problemas["secreto:" + util_t4.huella(ruta)] = (
                f"URGENTE: el archivo {ruta} parece contener claves o secretos; conviene quitarlo del repositorio y cambiar esas claves.")
        return {"cargo": True, "problemas": problemas, "cuenta": len(rutas)}

    return util_t6b.correr(NOMBRE, comprobar, ctx, que="repos", suma=True, linea_base=False)
