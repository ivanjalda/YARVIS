INFO = {
    "nombre": "detector_paginas_legales",
    "descripcion": "Revisa las webs para comprobar avisos legales",
    "cuando": "comando",
    "comando": "/legales"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    if not webs:
        return "No encontré ninguna web para revisar, jefe."
    
    resultado = []
    for w in webs:
        repo = w.get("repo", "")
        url = w.get("url", "")
        archivos = api.archivos(repo) or []
        
        # Buscar palabras clave en los archivos
        texto_archivos = " ".join(archivos).lower()
        tiene_legal = any(palabra in texto_archivos for _ in ["legal", "privacidad", "aviso", "terms", "privacy"] for palabra in ["legal", "privacidad", "aviso", "terms", "privacy"])
        
        if tiene_legal:
            resultado.append(f"✅ {url}: Tiene páginas legales.")
        else:
            resultado.append(f"⚠️ {url}: Falta aviso legal o privacidad visible.")
            # Proponer la solución automáticamente
            api.proponer(repo, "Añadir aviso legal", "Crea una página de aviso legal y política de privacidad para cumplir con la ley y dar confianza.")
    
    mensaje = "Revisión de páginas legales terminada:\n\n" + "\n".join(resultado)
    api.enviar(mensaje)
    return mensaje
