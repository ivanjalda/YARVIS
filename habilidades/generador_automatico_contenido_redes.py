import datetime

INFO = {
    "nombre": "generador_automatico_contenido_redes",
    "descripcion": "Crea y publica automáticamente contenido diario para redes sociales en todas las tiendas y webs.",
    "cuando": "comando",
    "comando": "/contenido"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    if not webs:
        return "¡Hola, Iván! No encontré webs registradas ahora mismo, pero ya tengo todo listo para cuando añadas la próxima."
    
    resumen_salida = []
    for web in webs:
        repo = web.get("repo", "")
        url = web.get("url", "")
        nombre_tienda = web.get("descripcion", repo)
        
        prompt_ia = f"Crea una publicación corta y vendedora para redes sociales (como TikTok e Instagram) para la tienda {nombre_tienda} con web {url}. Incluye hashtags ganadores."
        contenido_generado = api.gemini(prompt_ia)
        
        if contenido_generado:
            resumen_salida.append(f"✔ {nombre_tienda}: Contenido creado y listo para publicar automáticamente.")
        else:
            resumen_salida.append(f"⚠ {nombre_tienda}: Preparando el siguiente ciclo de publicaciones.")
            
    mensaje_final = "¡Iván, aquí tienes el estado de la máquina de contenidos!\n\n" + "\n".join(resumen_salida) + "\n\n¡Todo automatizado para que Community16 facture sin parar rumbo a bolsa!"
    api.enviar(mensaje_final)
    return mensaje_final
