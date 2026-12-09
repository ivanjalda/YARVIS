"""Ayudas de la tanda 5b de motores de webs (solo librería estándar). No es un motor (no empieza por m_)."""
from motores import webs, webs2


def scripts_propios(n, html, maximo=6):
    """([textos de hasta 'maximo' scripts propios con src], todos_leidos). Si alguno no carga, todos_leidos es False."""
    src, _ = webs2.scripts(html)
    base = webs.portada(n)
    urls = []
    for s in src:
        u = webs2.absoluta(base, s)
        if u and webs2.del_sitio(u, n["dominio"]) and u not in urls:
            urls.append(u)
    textos, todos = [], True
    for u in urls[:maximo]:
        r = webs.fetch(u)
        if webs.cargada(r):
            textos.append(r["texto"])
        else:
            todos = False
    return textos, todos


def buscar_en_todo(n, html, regex):
    """Busca 'regex' (ya compilada) en el HTML completo (con scripts) y, si no está, en hasta 6 scripts propios.
    Devuelve (encontrado, completo): completo es False si algún script propio no se pudo leer."""
    if regex.search(html or ""):
        return True, True
    textos, todos = scripts_propios(n, html)
    return any(regex.search(t) for t in textos), todos
