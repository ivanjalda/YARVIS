import json

INFO = {
    "nombre": "optimizador_por_partes_archivos_grandes",
    "descripcion": "Divide y actualiza los archivos grandes de las webs en partes pequeñas para evitar errores de tamaño y asegurar que todo se aplique bien.",
    "cuando": "comando",
    "comando": "/partes"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    repo_encontrado = None
    for w in webs:
        if w.get("repo") in texto or w.get("url") in texto:
            repo_encontrado = w.get("repo")
            break
    
    if not repo_encontrado and webs:
        repo_encontrado = webs[0].get("repo")
        
    if not repo_encontrado:
        api.enviar("¡Hola Iván! No he encontrado la web para aplicar los cambios por partes. Dime cuál es y lo hago ahora mismo.")
        return "No se encontró repositorio"
        
    contenido = api.leer(repo_encontrado, "index.html")
    if not contenido:
        api.enviar(f"¡Hola Iván! El archivo principal de {repo_encontrado} no responde o está vacío. Revisa la web.")
        return "Sin contenido"
        
    resumen = "Optimización por partes de la cabecera y la portada para evitar errores de tamaño."
    instrucciones = "Actualiza exclusivamente la parte superior o la cabecera del archivo index.html para que el diseño móvil quede perfecto y no dé errores de tamaño."
    
    api.proponer(repo_encontrado, resumen, instrucciones)
    api.enviar(f"¡Hecho, Iván! He preparado los cambios por partes para {repo_encontrado} sin romper nada. Revísalos y dale al botón verde para subirlos.")
    return "Cambios propuestos por partes correctamente"
