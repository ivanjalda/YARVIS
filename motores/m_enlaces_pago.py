"""Comprueba que los enlaces de pago ya existentes en cada portada siguen vivos (solo lectura)."""
import html
import re

from motores import webs

NOMBRE = "enlaces_pago"
FUNCION = "Comprueba que los enlaces de pago de Stripe puestos en cada portada siguen respondiendo (no paga ni cambia nada)"
METRICA = "enlaces de pago rotos"
CADA_HORAS = 6

PAGO = re.compile(r"https?://(?:buy|checkout|donate)\.stripe\.com/[^\s\"'<>\\)\]]+", re.I)
# Códigos que no significan enlace roto (el servidor solo está protegiéndose de robots)
PROTEGIDOS = {401, 403, 429}
# Textos que Stripe enseña cuando un enlace de pago ya no vale
# (se busca solo en el texto visible, no en el código: una página buena de Stripe lleva la palabra "inactive" dentro de su código)
MARCAS_INACTIVO = ("no longer active", "ya no está activo", "no longer accepting payments", "ya no acepta pagos")


def _revisar(url):
    r = webs.fetch(url)
    if r["codigo"] == 0:  # un reintento por si fue un tropiezo de red
        r = webs.fetch(url)
    c = r["codigo"]
    if c == 0:
        return False, "no responde"
    if c >= 400 and c not in PROTEGIDOS:
        return False, f"error {c}"
    visible = webs.Pagina(r["texto"]).texto_visible(con_pie=True).lower() if c == 200 else ""
    if any(m in visible for m in MARCAS_INACTIVO):
        return False, "el enlace está desactivado"
    return True, ""


def run(ctx):
    negocios = webs.negocios()
    nombres = {n["dominio"]: n["nombre"] for n in negocios}
    pags = webs.paralelo(lambda n: webs.fetch(webs.portada(n)), negocios)
    no_cargadas, enlaces = [], []  # enlaces: (dominio, url)
    for n, r in zip(negocios, pags):
        if "_error" in r or not webs.cargada(r):
            no_cargadas.append(n["dominio"])
            continue
        vistos = set()
        for u in PAGO.findall(html.unescape(r["texto"])):
            u = u.rstrip(".,;")
            if u not in vistos:
                vistos.add(u)
                enlaces.append((n["dominio"], u))
    res = webs.paralelo(lambda e: _revisar(e[1]), enlaces)
    problemas, textos = {}, {}
    for (dom, url), r in zip(enlaces, res):
        if "_error" in r:
            continue
        ok, motivo = r
        if not ok:
            clave = f"{dom}|{url}"
            problemas[clave] = f"Un enlace de pago de la portada está roto ({motivo}): {url.split('?')[0]}."
            textos[clave] = problemas[clave]
    nuevas = webs.nuevos(NOMBRE, problemas, no_cargadas, ctx.get("seco", False))
    detalle = f"{len(enlaces)} enlaces de pago revisados, {len(problemas)} rotos"
    if no_cargadas:
        detalle += f"; portada sin cargar: {len(no_cargadas)}"
    return {"ok": len(no_cargadas) < len(negocios), "metrica": len(problemas), "detalle": detalle,
            "avisos": webs.avisos_por_web(nuevas, textos, nombres)}
