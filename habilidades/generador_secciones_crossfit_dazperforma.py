import re

INFO = {
    "nombre": "generador_secciones_crossfit_dazperformance",
    "descripcion": "Añade secciones de CrossFit y HIIT en dazperformance",
    "quando": "comando",
    "comando": "/crossfit"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    repo_objetivo = None
    for w in webs:
        if "dazperformance" in w.get("repo", "").lower() or "dazperformance" in w.get("url", "").lower():
            repo_objetivo = w["repo"]
            break
    if not repo_objetivo and webs:
        repo_objetivo = webs[0]["repo"]
    
    if not repo_objetivo:
        api.enviar("¡Hola Iván! No he encontrado la web de dazperformance, pero dime y la creo al momento.")
        return "Sin repositorio encontrado"
    
    resumen = "Añadir sección de CrossFit y entrenamientos estilo HIIT con nuevos ejercicios"
    instrucciones = (
        "Añade una sección nueva y atractiva en la página principal para CrossFit y HIIT. "
        "Incluye listados de ejercicios dinámicos, explicación sencilla y botones de acción para empezar a entrenar. "
        "Hazlo limpio, adaptado a móviles y listo para vender."
    )
    
    api.proponer(repo_objetivo, resumen, instrucciones)
    api.enviar("¡Hola Iván! Ya he preparado la nueva sección de CrossFit y entrenamientos estilo HIIT para Daz Performance. Reísala arriba y dale al botón de aceptar para dejarla publicada.")
    return "Sección de CrossFit propuesta correctamente en Daz Performance."
