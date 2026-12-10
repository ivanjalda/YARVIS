"""Motor: avisa de los repos con dos procesos automáticos que se llaman igual."""
import re

from motores import util_t4, util_t6b

NOMBRE = "workflows_nombre_repetido"
FUNCION = "Mira los procesos automáticos de cada repo y avisa si dos archivos tienen el mismo nombre (confunde)"
METRICA = "nombres de procesos repetidos"
CADA_HORAS = 24
_NAME = re.compile(r"""^name\s*:\s*(?:"([^"]*)"|'([^']*)'|([^#\n]*?))\s*(?:#.*)?$""", re.M)


def nombre_de(texto):
    m = _NAME.search(texto or "")
    if not m:
        return ""
    return " ".join((m.group(1) or m.group(2) or m.group(3) or "").split())


def run(ctx):
    def comprobar(n):
        cargo, wfs = util_t6b.workflows(n["repo"])
        if not cargo:
            return {"cargo": False}
        por = {}
        for arch, texto in sorted(wfs.items()):
            nom = nombre_de(texto)
            if nom:
                por.setdefault(nom, []).append(arch)
        problemas = {}
        for nom, archs in sorted(por.items()):
            if len(archs) > 1:
                problemas["dup:" + util_t4.huella(nom)] = (
                    f"Los procesos {' y '.join(archs[:3])} se llaman igual («{nom}»); conviene darles nombres distintos.")
        return {"cargo": True, "problemas": problemas}

    return util_t6b.correr(NOMBRE, comprobar, ctx)
