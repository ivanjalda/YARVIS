"""Motor: avisa de marcos incrustados (iframe) que cargan con http:// en la portada."""
import re

from motores import util_t6d, webs2

NOMBRE = "iframes_inseguros"
FUNCION = "Busca en la portada marcos incrustados (iframe) cuya dirección empieza por http:// en vez de https://"
METRICA = "webs con iframes http://"
CADA_HORAS = 24
EN_SCRIPT = re.compile(r"""(?i)<iframe\b[^>]*?\ssrc=\\?["']http://([a-z0-9.-]+\.[a-z]{2,})[/:"'\\?]""")
HOST = re.compile(r"(?i)^\s*http://([a-z0-9.-]+\.[a-z]{2,}|\[[0-9a-f:]+\])")


def hosts_http(html):
    """Servidores de los iframe con http://, tanto en el HTML como escritos por un script."""
    limpio = util_t6d.sin_comentarios(html)
    hosts = []
    for a in webs2.etiquetas(util_t6d.sin_scripts(html), "iframe"):
        m = HOST.match(a.get("src", ""))
        if m:
            hosts.append(m.group(1).lower())
    hosts += [h.lower() for h in EN_SCRIPT.findall(limpio)]
    vistos = []
    for h in hosts:
        if h not in vistos:
            vistos.append(h)
    return vistos


def analizar(n, html):
    return {"iframe:" + h: f"Un iframe carga http://{h} sin cifrar; conviene cambiarlo a https://." for h in hosts_http(html)[:5]}


def run(ctx):
    return util_t6d.correr_web(NOMBRE, analizar, ctx)
