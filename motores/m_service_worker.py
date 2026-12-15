"""Motor: comprueba que el service worker de la portada existe."""
import re

from motores import util_t7b, webs

NOMBRE = "service_worker"
FUNCION = "Si la portada registra un service worker, comprueba que ese archivo responde bien"
METRICA = "webs con un service worker que no existe"
CADA_HORAS = 24
REGISTRO = re.compile(r"""(?i)serviceWorker\s*\.\s*register\(\s*['"]([^'"\s]+)['"]""")


def analizar(n, html):
    h = util_t7b.limpio(html)
    m = REGISTRO.search(h)
    if not m:
        textos, _ = util_t7b.scripts_propios(n, html)
        for t in textos:
            m = REGISTRO.search(t)
            if m:
                break
    if not m:
        return {}
    u = util_t7b.propia(n, m.group(1))
    if not u:
        return {}
    r = webs.fetch(u)
    if r["codigo"] in (404, 410):
        return {"service_worker": f"La portada registra el service worker {m.group(1)} pero ese archivo no existe ({r['codigo']}); conviene subirlo o quitar el registro."}
    return {}


def run(ctx):
    return util_t7b.corr(NOMBRE, analizar, ctx)
