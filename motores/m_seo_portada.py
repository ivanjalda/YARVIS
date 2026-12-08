"""Revisa lo básico de buscadores en la portada de cada web."""
import json

from motores import webs

NOMBRE = "seo_portada"
FUNCION = "Revisa en cada portada título, descripción, idiomas (hreflang), datos estructurados y canonical"
METRICA = "webs con algún fallo de SEO"
CADA_HORAS = 24


def fallos_de(html):
    """Devuelve dict codigo->texto sencillo con los fallos de una portada."""
    p = webs.Pagina(html)
    f = {}
    titulo = " ".join(p.title.split())
    if not titulo:
        f["title"] = "La portada no tiene título."
    elif len(titulo) < 10:
        f["title"] = "El título de la portada es demasiado corto."
    desc = " ".join((p.metas.get("description") or "").split())
    if not desc:
        f["descripcion"] = "La portada no tiene descripción para Google."
    elif len(desc) < 50:
        f["descripcion"] = "La descripción de la portada es demasiado corta."
    alternos = {(l.get("hreflang") or "").lower() for l in p.links
                if "alternate" in (l.get("rel") or "").lower() and l.get("hreflang")}
    idiomas = {a.split("-")[0] for a in alternos if a != "x-default"}
    if not alternos:
        f["hreflang"] = "Faltan las marcas de idioma (hreflang) inglés y español."
    elif not {"en", "es"} <= idiomas:
        f["hreflang"] = "Las marcas de idioma no incluyen inglés y español a la vez."
    canon = [l.get("href", "").strip() for l in p.links if "canonical" in (l.get("rel") or "").lower()]
    if not any(canon):
        f["canonical"] = "Falta la dirección canónica (canonical)."
    validos = 0
    for t in p.ldjson:
        try:
            json.loads(t)
            validos += 1
        except Exception:  # noqa: BLE001
            pass
    if not p.ldjson:
        f["datos"] = "Faltan los datos estructurados (ld+json)."
    elif not validos:
        f["datos"] = "Los datos estructurados (ld+json) tienen errores."
    return f


def run(ctx):
    negocios = webs.negocios()
    nombres = {n["dominio"]: n["nombre"] for n in negocios}
    pags = webs.paralelo(lambda n: webs.fetch(webs.portada(n)), negocios)
    no_cargadas, problemas, con_fallo = [], {}, set()
    for n, r in zip(negocios, pags):
        if "_error" in r or not webs.cargada(r):
            no_cargadas.append(n["dominio"])
            continue
        for cod, txt in fallos_de(r["texto"]).items():
            problemas[f"{n['dominio']}|{cod}"] = txt
            con_fallo.add(n["dominio"])
    nuevas = webs.nuevos(NOMBRE, problemas, no_cargadas, ctx.get("seco", False))
    detalle = f"{len(negocios) - len(no_cargadas)} portadas revisadas, {len(con_fallo)} con fallos"
    if no_cargadas:
        detalle += f"; sin cargar: {len(no_cargadas)}"
    return {"ok": len(no_cargadas) < len(negocios), "metrica": len(con_fallo), "detalle": detalle,
            "avisos": webs.avisos_por_web(nuevas, problemas, nombres)}
