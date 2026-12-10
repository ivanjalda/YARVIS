"""Motor: avisa si una web deja a la vista archivos de claves, copias o configuración."""
import re

from motores import util_t6d, webs

NOMBRE = "archivos_sensibles_web"
FUNCION = "Comprueba que /.env, /config.json, /secrets.json, /backup.zip y /.DS_Store no se pueden descargar desde fuera"
METRICA = "webs con archivos sensibles a la vista"
CADA_HORAS = 24
ARCHIVOS = [(".env", "env"), ("config.json", "config_json"), ("secrets.json", "secrets_json"),
            ("backup.zip", "backup_zip"), (".DS_Store", "ds_store")]
LINEA_CLAVE = re.compile(r"(?m)^\s*(?:export\s+)?[A-Za-z_][A-Za-z0-9_.]*\s*=\s*\S")
SECRETO = re.compile(r"""(?i)["']?[\w.-]*(?:token|secret|password|passwd|api[_-]?key|apikey|private[_-]?key)[\w.-]*["']?\s*[:=]\s*["']?(?!(?:null|none)\b)[^\s"',}\]]""")
CONTROL = "yarvis-control-no-existe-x9.txt"


def _visible(n, ruta, codigo):
    r = webs.fetch(webs.portada(n) + ruta)
    texto = r["texto"] or ""
    if r["codigo"] != 200 or len(texto.strip()) < 2 or util_t6d.es_html(texto):
        return False
    if codigo == "env" and not LINEA_CLAVE.search(texto):
        return False
    if codigo in ("config_json", "secrets_json") and not SECRETO.search(texto):
        return False  # un JSON público sin claves con aspecto de secreto no es un fallo
    c = webs.fetch(webs.portada(n) + CONTROL)  # webs que contestan 200 a todo con el mismo texto: no cuentan
    return not (c["codigo"] == 200 and c["texto"].strip() == texto.strip())


def analizar(n, html):
    p = {}
    for ruta, codigo in ARCHIVOS:
        if _visible(n, ruta, codigo):
            p[codigo] = f"Se puede descargar /{ruta} desde fuera; conviene taparlo y cambiar las claves que tuviera."
    return p


def run(ctx):
    return util_t6d.correr_web(NOMBRE, analizar, ctx)
