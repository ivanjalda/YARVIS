"""Motor: comprueba que la rama principal de cada repo se llama main o master."""
from motores import util_t6b

NOMBRE = "rama_principal"
FUNCION = "Comprueba que la rama principal de cada repo se llama main o master y avisa si tiene otro nombre"
METRICA = "repos con la rama principal con otro nombre"
CADA_HORAS = 24


def run(ctx):
    def comprobar(n):
        ok, d = util_t6b.repo_ok(n["repo"])
        rama = (d or {}).get("default_branch")
        if not ok or not isinstance(rama, str) or not rama:
            return {"cargo": False}
        if rama in ("main", "master"):
            return {"cargo": True, "problemas": {}}
        return {"cargo": True, "problemas": {
            "rama": f"Su rama principal se llama «{rama}»; lo habitual es main (o master) y otras piezas pueden no encontrarla."}}

    return util_t6b.correr(NOMBRE, comprobar, ctx)
