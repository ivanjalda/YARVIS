"""Motor: avisa de archivos .json de data/ que no se pueden leer."""
from motores import util_t4, util_t6d

NOMBRE = "json_invalidos"
FUNCION = "Lee hasta 15 archivos .json de la carpeta data/ de cada repo y avisa de los que no se pueden leer como JSON"
METRICA = "archivos JSON de data/ que no se pueden leer"
CADA_HORAS = 24


def comprobar_texto(ruta, texto):
    if not texto.strip():
        return None  # vacío: lo mira datos_vacios, aquí no se marca
    if util_t6d.json_cargado(texto) is None and texto.strip() != "null":
        return f"{ruta} no se puede leer como JSON; la web podría no mostrar sus datos."
    return None


def run(ctx):
    return util_t6d.correr_data(NOMBRE, comprobar_texto, ctx, util_t4.lista_repos(ctx, True))
