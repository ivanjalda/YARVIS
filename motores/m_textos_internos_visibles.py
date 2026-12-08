"""Detecta en las portadas textos internos que un cliente nunca debería ver."""
import html
import re

from motores import webs

NOMBRE = "textos_internos_visibles"
FUNCION = "Busca en cada portada textos de trabajo o errores visibles (TODO, lorem ipsum, undefined, NaN, avisos internos...)"
METRICA = "webs con textos internos visibles"
CADA_HORAS = 12

# (clave, expresión, descripción sencilla). Solo se mira el texto visible (no scripts ni estilos).
REGLAS = [
    ("revision_auto", re.compile(r"revisi[oó]n autom[aá]tica de la web", re.I), "«Revisión automática de la web»"),
    ("todo", re.compile(r"\bTODO\s*[:\-]"), "«TODO:»"),
    ("lorem", re.compile(r"lorem ipsum", re.I), "«lorem ipsum»"),
    ("undefined", re.compile(r"(?<![\w.])undefined(?![\w])"), "«undefined»"),
    ("nan", re.compile(r"(?<![A-Za-z0-9])NaN(?![A-Za-z0-9])"), "«NaN»"),
    ("objeto", re.compile(r"\[object Object\]"), "«[object Object]»"),
    ("pendiente_id", re.compile(r"PENDIENTE_ID"), "«PENDIENTE_ID»"),
    ("plantilla", re.compile(r"\{\{\s*[\w.]+\s*\}\}|\$\{[\w.]+\}"), "una plantilla sin rellenar ({{...}})"),
]


def hallazgos(html_texto):
    p = webs.Pagina(html_texto)
    texto = html.unescape(" ".join([p.title, p.texto_visible(con_pie=True)]))
    return {k: d for k, rx, d in REGLAS if rx.search(texto)}


def run(ctx):
    negocios = webs.negocios()
    nombres = {n["dominio"]: n["nombre"] for n in negocios}
    pags = webs.paralelo(lambda n: webs.fetch(webs.portada(n)), negocios)
    no_cargadas, problemas, con = [], {}, set()
    for n, r in zip(negocios, pags):
        if "_error" in r or not webs.cargada(r):
            no_cargadas.append(n["dominio"])
            continue
        for k, d in hallazgos(r["texto"]).items():
            problemas[f"{n['dominio']}|{k}"] = f"Texto interno visible en la portada: {d}."
            con.add(n["dominio"])
    nuevas = webs.nuevos(NOMBRE, problemas, no_cargadas, ctx.get("seco", False))
    detalle = f"{len(negocios) - len(no_cargadas)} portadas revisadas, {len(con)} con textos internos"
    if no_cargadas:
        detalle += f"; sin cargar: {len(no_cargadas)}"
    return {"ok": len(no_cargadas) < len(negocios), "metrica": len(con), "detalle": detalle,
            "avisos": webs.avisos_por_web(nuevas, problemas, nombres)}
