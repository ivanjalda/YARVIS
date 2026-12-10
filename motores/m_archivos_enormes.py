"""Motor: avisa de los archivos de más de 50 MB en los repos (GitHub avisa a 50 MB y rechaza a 100 MB)."""
from motores import util_t4, util_t6b

NOMBRE = "archivos_enormes"
FUNCION = "Busca en cada repo archivos de más de 50 MB (GitHub avisa a los 50 y rechaza a los 100)"
METRICA = "archivos de más de 50 MB"
CADA_HORAS = 24
LIMITE = 50 * 1024 * 1024
MAXIMO = 5  # por repo, los más grandes


def run(ctx):
    def comprobar(n):
        blobs = util_t6b.arbol(n["repo"])
        if blobs is None:
            return {"cargo": False}
        grandes = sorted(((int(b.get("size") or 0), b["path"]) for b in blobs
                          if isinstance(b.get("size"), (int, float)) and not isinstance(b.get("size"), bool) and b["size"] > LIMITE),
                         key=lambda x: (-x[0], x[1]))
        problemas = {}
        for tam, ruta in grandes[:MAXIMO]:
            problemas["grande:" + util_t4.huella(ruta)] = (
                f"El archivo {ruta} pesa {tam // (1024 * 1024)} MB; GitHub avisa a los 50 MB y rechaza a los 100 MB.")
        return {"cargo": True, "problemas": problemas, "cuenta": len(grandes)}

    return util_t6b.correr(NOMBRE, comprobar, ctx, que="repos", suma=True)
