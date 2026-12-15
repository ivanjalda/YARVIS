"""Motor: marca los repos cuya carpeta data/ pesa más de 200 MB."""
from motores import util_t6b

NOMBRE = "tamano_data"
FUNCION = "Suma el tamaño de la carpeta data/ de cada repo y avisa si pasa de 200 MB"
METRICA = "repos con data/ de más de 200 MB"
CADA_HORAS = 24
LIMITE = 200 * 1024 * 1024


def run(ctx):
    def comprobar(n):
        blobs = util_t6b.arbol(n["repo"])
        if blobs is None:
            return {"cargo": False}
        total = sum(int(b["size"]) for b in blobs
                    if b["path"].startswith("data/") and isinstance(b.get("size"), (int, float)) and not isinstance(b.get("size"), bool))
        problemas = {}
        if total > LIMITE:
            problemas["data:grande"] = (f"La carpeta data/ ya pesa unos {total // (1024 * 1024)} MB (más de 200 MB); "
                                        "conviene limpiarla o archivar lo antiguo.")
        return {"cargo": True, "problemas": problemas}

    return util_t6b.correr(NOMBRE, comprobar, ctx, que="repos")
