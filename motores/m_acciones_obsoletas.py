"""Motor: avisa de los procesos que usan versiones antiguas de las acciones oficiales de GitHub."""
import re

from motores import util_t6b

NOMBRE = "acciones_obsoletas"
FUNCION = "Mira los procesos de cada repo y avisa si usan versiones antiguas de checkout, setup-python, setup-node, upload-artifact o cache"
METRICA = "procesos con acciones antiguas"
CADA_HORAS = 24
# acción -> última versión mayor considerada antigua
VIEJAS = {"checkout": 3, "setup-python": 4, "setup-node": 3, "upload-artifact": 3, "cache": 3}
_USO = re.compile(r"""\buses\s*:\s*['"]?actions/([\w\-]+)@v(\d+)""")


def antiguas(texto):
    """['checkout@v3', ...] sin repetir, en orden."""
    res = []
    for m in _USO.finditer(util_t6b.sin_comentarios(texto)):
        acc, ver = m.group(1), int(m.group(2))
        if acc in VIEJAS and ver <= VIEJAS[acc]:
            etiqueta = f"{acc}@v{ver}"
            if etiqueta not in res:
                res.append(etiqueta)
    return res


def run(ctx):
    def comprobar(n):
        cargo, wfs = util_t6b.workflows(n["repo"])
        if not cargo:
            return {"cargo": False}
        problemas = {}
        for arch, texto in sorted(wfs.items()):
            viejas = antiguas(texto)
            if viejas:
                problemas["vieja:" + arch] = (f"El proceso {arch} usa versiones antiguas ({', '.join(viejas[:4])}); "
                                              "conviene subirlas a la última.")
        return {"cargo": True, "problemas": problemas}

    return util_t6b.correr(NOMBRE, comprobar, ctx)
