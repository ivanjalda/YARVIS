"""Motor: avisa de archivos .json de data/ que se quedan vacíos."""
from motores import util_t4, util_t6d

NOMBRE = "datos_vacios"
FUNCION = "Mira hasta 15 archivos .json de data/ de cada repo y avisa de los que se quedan vacíos ([] o {} o casi sin contenido)"
METRICA = "archivos JSON de data/ vacíos"
CADA_HORAS = 24
MINIMO = 3


def comprobar_texto(ruta, texto):
    util = "".join(texto.split())
    if len(util) < MINIMO:
        return f"{ruta} está vacío; conviene revisar que la web tenga datos que mostrar."
    return None


def run(ctx):
    return util_t6d.correr_data(NOMBRE, comprobar_texto, ctx, util_t4.lista_repos(ctx, False))
