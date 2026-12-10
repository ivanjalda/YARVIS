import json

INFO = {
    "nombre": "optimizador_responsive_automatico",
    "descripcion": "Revisa y ajusta automáticamente la cabecera y el diseño móvil de cualquier web de Community16 donde se vea cortada.",
    "cuando": "comando",
    "comando": "/revisar_movil"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    repo_encontrado = None
    texto_lower = (texto or "").lower()
    
    for w in webs:
        if w["repo"].lower() in texto_lower or w["descripcion"].lower() in texto_lower:
            repo_encontrado = w["repo"]
            break
            
    if not repo_encontrado:
        for w in webs:
            if "studyanalytic" in w["repo"].lower():
                repo_encontrado = w["repo"]
                break
                
    if not repo_encontrado and webs:
        repo_encontrado = webs[0]["repo"]
        
    if not repo_encontrado:
        api.enviar("¡Hola Iván! No he encontrado ninguna web para revisar ahora mismo.")
        return "Sin webs"
        
    archivos = api.archivos(repo_encontrado)
    html_path = None
    for arch in archivos:
        if arch.endswith(".html"):
            html_path = arch
            break
            
    if not html_path:
        api.enviar(f"¡Hola Iván! No encontré archivos html en {repo_encontrado}.")
        return "Sin html"
        
    contenido = api.leer(repo_encontrado, html_path)
    if not contenido:
        api.enviar(f"¡Hola Iván! El archivo {html_path} está vacío.")
        return "Archivo vacío"
        
    prompt = f"Corrige los estilos CSS de cabecera y diseño móvil para que en teléfonos no se corte la parte de arriba. Devuelve solo el código HTML corregido o los cambios necesarios."
    resultado_ia = api.gemini(f"Código actual:\n{contenido[:4000]}\n\n{prompt}")
    
    if not resultado_ia:
        api.enviar("¡Hola Iván! Ha ocurrido un pequeño fallo al revisar el diseño, pero ya estoy listo para intentarlo otra vez.")
        return "Error ia"
        
    api.proponer(repo_encontrado, f"Optimización responsive para móviles en {html_path}", resultado_ia)
    api.enviar(f"¡Listo Iván! Ya he preparado la mejora para que tu web se vea perfecta en el teléfono sin cortes.")
    return "Optimización enviada"
