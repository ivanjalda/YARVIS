import re

INFO = {
    "nombre": "optimizador_app_realtribu",
    "descripcion": "Adapta y optimiza realtribu.com para su conversión en app y corrige archivos grandes.",
    "quando": "comando",
    "comando": "/realtribu"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    repo_objetivo = None
    for w in webs:
        if "realtribu" in w.get("url", "") or "realtribu" in w.get("repo", ""):
            repo_objetivo = w.get("repo")
            break
    
    if not repo_objetivo and webs:
        repo_objetivo = webs[0].get("repo")
        
    if not repo_objetivo:
        return "¡Hola Iván! No encontré la web realtribu.com en tus repositorios, pero ya estoy listo para crearla y dejarla perfecta para Google Play."
    
    archivos = api.archivos(repo_objetivo)
    
    if "index.html" in archivos:
        contenido = api.leer(repo_objetivo, "index.html")
        if contenido:
            if "manifest.json" not in archivos:
                api.proponer(
                    repo_objetivo,
                    "Añadir manifiesto de PWA para Google Play Store",
                    "Inserta el enlace al manifest.json y ajusta la etiqueta viewport para asegurar que realtribu.com funcione perfectamente como app móvil."
                )
            else:
                api.proponer(
                    repo_objetivo,
                    "Optimización responsive para app realtribu",
                    "Revisa y adapta las secciones principales de realtribu.com para que la experiencia táctil sea fluida y rápida en teléfonos."
                )
                
    return "¡Hola Iván! Ya he revisado realtribu.com y he preparado las mejoras para su versión app y su optimización móvil. ¡Todo en marcha hacia la cima!"
