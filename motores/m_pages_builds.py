"""Motor: avisa de los repos cuya última publicación de GitHub Pages terminó con error."""
from motores import comun, util_t4

NOMBRE = "pages_builds"
FUNCION = "Mira la última publicación de la web (GitHub Pages) de cada repo y avisa si terminó con error"
METRICA = "repos con la última publicación de Pages en error"
CADA_HORAS = 6


def run(ctx):
    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/pages/builds/latest")
        if c == 404:
            return {"cargo": True, "problemas": {}}  # sin Pages: no es fallo
        if c != 200 or not isinstance(d, dict):
            return {"cargo": False}
        if str(d.get("status", "")).lower() == "errored":
            return {"cargo": True, "problemas": {"errored": "La última publicación de la web terminó con error; conviene revisarla."}}
        return {"cargo": True, "problemas": {}}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx), que="repos")
