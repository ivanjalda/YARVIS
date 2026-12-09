"""Motor: avisa de los repos de negocio archivados o vacíos."""
from motores import comun, util_negocio, util_t4

NOMBRE = "repos_archivados_o_vacios"
FUNCION = "Mira si algún repo de negocio está archivado (solo lectura) o vacío y avisa"
METRICA = "repos archivados o vacíos"
CADA_HORAS = 24


def run(ctx):
    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}")
        if c != 200 or not isinstance(d, dict):
            return {"cargo": False}
        problemas = {}
        if d.get("archived") is True:
            problemas["archivado"] = "Está archivado (solo lectura); los motores no podrán cambiarlo."
        if d.get("size") == 0:
            problemas["vacio"] = "Está vacío; conviene subir el contenido de la web."
        return {"cargo": True, "problemas": problemas}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, list(util_negocio.repos()), que="repos")
