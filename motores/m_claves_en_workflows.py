"""Motor: URGENTE si un workflow tiene una clave escrita a mano (solo se dice repo y archivo, nunca el valor)."""
from motores import util_t7c

NOMBRE = "claves_en_workflows"
FUNCION = "Busca claves escritas a mano en los procesos de cada repo (GitHub, Stripe, Slack, AWS, Google); nunca muestra el valor"
METRICA = "procesos con una clave escrita a mano"
CADA_HORAS = 12


def evaluar(arch, texto):
    if util_t7c.tiene_clave(texto):
        return (f"URGENTE: el archivo {arch} parece tener una clave escrita a mano; conviene quitarla, "
                "guardarla como secreto del repositorio y cambiarla por una nueva.")
    return None


def run(ctx):
    return util_t7c.por_workflow(NOMBRE, "clave", evaluar, ctx, linea_base=False)
