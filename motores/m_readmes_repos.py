"""Motor (sustituye a m_en_curso_bloqueos, que repetía m_cola): vigila que cada repo tenga README útil."""
from motores import comun, util_t3

NOMBRE = "readmes_repos"
FUNCION = "Comprueba que cada repositorio de negocio tiene un README con contenido y avisa de los que no"
METRICA = "repos sin README o con README casi vacío"
CADA_HORAS = 24
MINIMO = 300


def run(ctx):
    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/readme")
        if c == 404:
            return {"cargo": True, "problemas": {"sin_readme": "No tiene README."}}
        if c != 200 or not isinstance(d, dict):
            return {"cargo": False}
        if int(d.get("size") or 0) < MINIMO:
            return {"cargo": True, "problemas": {"corto": f"El README es muy corto (menos de {MINIMO} caracteres)."}}
        return {"cargo": True, "problemas": {}}
    r = util_t3.correr_repos(NOMBRE, comprobar, ctx)
    if r["ok"]:
        r["detalle"] = r["detalle"].replace("con problemas", "sin README útil")
    return r
