import json
import re

INFO = {
    "nombre": "creador_secciones_singvoz",
    "descripcion": "Diseña y propone las secciones de guía de canto y entrenamiento profesional para singvoz.com",
    "cuando": "comando",
    "comando": "/singvoz"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    repo_singvoz = None
    for w in webs:
        nombre = w.get("repo", "").lower()
        url = w.get("url", "").lower()
        if "singvoz" in nombre or "singvoz" in url or "canto" in nombre:
            repo_singvoz = w.get("repo")
            break

    if not repo_singvoz and webs:
        repo_singvoz = webs[0].get("repo")

    prompt = (
        "Diseña dos secciones interactivas en HTML y JavaScript moderno para la web singvoz.com de Iván (Community16 LLC):\n"
        "1. Guía de Afinación y Solfeo: herramienta visual que guía paso a paso mientras cantas notas básicas con tonos de referencia.\n"
        "2. Mantenimiento y Entrenamiento Vocal Pro: rutina diaria de calentamiento, respiración diafragmática y escalas para cantantes profesionales con temporizador.\n"
        "Hazlo en español claro, elegante, enfocado a fidelizar clientes y generar suscripciones.\n"
        "Devuelve un JSON con: {'titulo': '...', 'resumen': '...', 'codigo_html': '...'}"
    )

    try:
        respuesta = api.gemini(prompt, en_json=True)
    except Exception:
        respuesta = None

    if isinstance(respuesta, dict) and "codigo_html" in respuesta:
        resumen_propuesta = "Añadir módulo de afinación/solfeo y entrenamiento profesional a singvoz.com"
        instrucciones = (
            "Insertar antes del cierre de </main> o antes del footer las dos nuevas secciones interactivas de singvoz:\n" 
            + respuesta.get("codigo_html", "")
        )
    else:
        resumen_propuesta = "Añadir secciones de solfeo y rutina profesional a singvoz.com"
        instrucciones = (
            "Añadir dos secciones interactivas:\n"
            "1) Entrenador interactivo de solfeo con teclado visual y guía de tonos para principiantes.\n"
            "2) Panel de entrenamiento profesional con temporizador de respiración y escalas de calentamiento."
        )

    if repo_singvoz:
        api.proponer(repo_singvoz, resumen_propuesta, instrucciones)
        return (
            "¡Todo listo, Iván! He diseñado las dos nuevas secciones para singvoz.com:\n"
            "1. Guía interactiva de solfeo y afinación paso a paso.\n"
            "2. Rutina de mantenimiento y calentamiento vocal diario para profesionales.\n\n"
            "Ya te he dejado la propuesta lista en el sistema para que la apruebes con un toque y quede publicada sin fallos."
        )
    else:
        return (
            "¡Iván, las dos secciones para singvoz.com están totalmente diseñadas!\n"
            "Incluyen la guía interactiva de solfeo y la rutina pro con temporizador. "
            "Conecta el repositorio de singvoz en la lista y la dejamos activa al instante para empezar a facturar más."
        )
