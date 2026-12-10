"""Motor: avisa si la portada carga jQuery o Bootstrap en versiones antiguas."""
import re

from motores import util_t6d

NOMBRE = "librerias_viejas"
FUNCION = "Mira si la portada carga jQuery por debajo de 3.5 o Bootstrap por debajo de 4.6 (por la versión que aparece en el nombre o la dirección)"
METRICA = "webs con jQuery o Bootstrap antiguos"
CADA_HORAS = 24
MIN_JQUERY = (3, 5)
MIN_BOOTSTRAP = (4, 6)
CANDIDATO = re.compile(r"[\w./@:+~%-]*?(?:jquery|bootstrap)[\w./@:+~%-]*\.(?:js|css)\b", re.I)
NUM = r"v?(\d+)\.(\d+)(?:\.\d+)?"
JQ_BASE = re.compile(r"jquery(?:[-.]" + NUM + r")?(?:\.slim)?(?:\.min)?\.js$")
BS_BASE = re.compile(r"bootstrap(?:[-.]" + NUM + r")?(?:\.bundle)?(?:\.min)?\.(?:js|css)$")
JQ_RUTA = re.compile(r"jquery(?:/|@)" + NUM + r"(?:/|$)")
BS_RUTA = re.compile(r"bootstrap(?:/|@)" + NUM + r"(?:/|$)")


def _version(base_re, ruta_re, candidato):
    ruta = candidato.split("?")[0].split("#")[0].lower()
    m = base_re.fullmatch(ruta.rsplit("/", 1)[-1])
    if not m:
        return None
    if m.group(1) is not None:
        return int(m.group(1)), int(m.group(2))
    r = ruta_re.search(ruta)
    return (int(r.group(1)), int(r.group(2))) if r else None


def versiones(html):
    """({versiones de jQuery}, {versiones de Bootstrap}) de lo que carga la página, scripts incluidos."""
    jq, bs = set(), set()
    for c in CANDIDATO.findall(util_t6d.sin_comentarios(html)):
        v = _version(JQ_BASE, JQ_RUTA, c)
        if v:
            jq.add(v)
        v = _version(BS_BASE, BS_RUTA, c)
        if v:
            bs.add(v)
    return jq, bs


def _texto(v):
    return ".".join(str(x) for x in v)


def analizar(n, html):
    jq, bs = versiones(html)
    p = {}
    if jq and all(v < MIN_JQUERY for v in jq):
        p["jquery"] = f"Carga jQuery {_texto(max(jq))}, una versión antigua; conviene pasar a la 3.5 o más nueva."
    if bs and all(v < MIN_BOOTSTRAP for v in bs):
        p["bootstrap"] = f"Carga Bootstrap {_texto(max(bs))}, una versión antigua; conviene pasar a la 4.6 o más nueva."
    return p


def run(ctx):
    return util_t6d.correr_web(NOMBRE, analizar, ctx)
