"""Motor: avisa de los procesos que usan una versión de Python anterior a la 3.9."""
import re

from motores import util_t6b

NOMBRE = "python_viejo"
FUNCION = "Mira los procesos de cada repo y avisa si piden una versión de Python anterior a la 3.9"
METRICA = "procesos con Python anterior a 3.9"
CADA_HORAS = 24
MINIMA = (3, 9)
_VER = re.compile(r"""^['"]?v?(\d+)(?:\.(\d+))?""")


def _versiones(valor):
    """Versiones (mayor, menor) numéricas de un valor como 3.8, "3.8", [3.7, '3.10'] (lo no numérico se ignora)."""
    res = []
    for trozo in re.split(r"[,\[\]]", valor):
        m = _VER.match(trozo.strip())
        if m and m.group(2) is not None:
            res.append((int(m.group(1)), int(m.group(2))))
        elif m and int(m.group(1)) < 3:
            res.append((int(m.group(1)), 0))
    return res


def viejas(texto):
    """Versiones antiguas de python-version en el texto de un proceso, como «3.7»."""
    lineas = util_t6b.sin_comentarios(texto).splitlines()
    encontradas = []
    for i, l in enumerate(lineas):
        m = re.match(r"^(\s*)(?:-\s*)?python-version\s*:\s*(.*)$", l)
        if not m:
            continue
        valor = re.sub(r"\s+#.*$", "", m.group(2)).strip()
        if valor:
            vs = _versiones(valor)
        else:  # lista en varias líneas
            vs, ind = [], len(m.group(1))
            for sig in lineas[i + 1:]:
                if not sig.strip():
                    continue
                s = re.match(r"^(\s*)-\s*(.*)$", sig)
                if not s or len(s.group(1)) < ind:
                    break
                vs += _versiones(re.sub(r"\s+#.*$", "", s.group(2)).strip())
        for v in vs:
            if v < MINIMA and f"{v[0]}.{v[1]}" not in encontradas:
                encontradas.append(f"{v[0]}.{v[1]}")
    return encontradas


def run(ctx):
    def comprobar(n):
        cargo, wfs = util_t6b.workflows(n["repo"])
        if not cargo:
            return {"cargo": False}
        problemas = {}
        for arch, texto in sorted(wfs.items()):
            v = viejas(texto)
            if v:
                problemas["py:" + arch] = (f"El proceso {arch} usa Python {', '.join(v[:3])}; "
                                           "conviene subir a la 3.9 o a una más nueva.")
        return {"cargo": True, "problemas": problemas}

    return util_t6b.correr(NOMBRE, comprobar, ctx)
