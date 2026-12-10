"""Motor: comprueba la longitud del título (title) de la portada."""
from motores import util_t6c, webs

NOMBRE = "titulo_longitud"
FUNCION = "Comprueba que el título de la portada (title) tiene entre 10 y 70 caracteres para que Google lo muestre entero"
METRICA = "webs con el título de la portada demasiado corto o largo"
CADA_HORAS = 24
MINIMO, MAXIMO = 10, 70


def analizar(n, html):
    titulo = " ".join(webs.Pagina(html).title.split())
    if not titulo or "${" in titulo or "{{" in titulo:
        return {}  # sin título lo avisa otro motor; un título con trozos de código lo rellena un script
    largo = len(titulo)
    if largo < MINIMO:
        return {"titulo_longitud": f"El título de la portada tiene {largo} caracteres; lo ideal es de {MINIMO} a {MAXIMO}."}
    if largo > MAXIMO:
        return {"titulo_longitud": f"El título de la portada tiene {largo} caracteres; lo ideal es de {MINIMO} a {MAXIMO} para que Google lo muestre entero."}
    return {}


def run(ctx):
    return util_t6c.correr_portada(NOMBRE, analizar, ctx)
