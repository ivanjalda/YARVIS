"""Motor: avisa si el dominio configurado en GitHub Pages no coincide con el dominio del negocio."""
from motores import comun, util_negocio, util_t4

NOMBRE = "dominio_cname"
FUNCION = "Compara el dominio guardado en GitHub Pages de cada negocio con su dominio y avisa si son distintos"
METRICA = "negocios con dominio de Pages distinto"
CADA_HORAS = 24


def _limpio(d):
    d = str(d or "").strip().lower()
    return d[4:] if d.startswith("www.") else d


def run(ctx):
    lista = [n for n in util_negocio.repos() if n.get("dominio")]
    if not lista:
        return {"ok": True, "metrica": 0, "detalle": "Ningún negocio tiene dominio todavía", "avisos": []}

    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/pages")
        if c == 404:
            return {"cargo": True, "problemas": {}}
        if c != 200 or not isinstance(d, dict):
            return {"cargo": False}
        cname = _limpio(d.get("cname"))
        if cname and cname != _limpio(n["dominio"]):
            return {"cargo": True, "problemas": {"cname": f"Pages tiene el dominio {cname} y debería ser {_limpio(n['dominio'])}."}}
        return {"cargo": True, "problemas": {}}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, lista, que="repos")
