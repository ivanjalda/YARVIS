import re
import json

INFO = {
    "nombre": "inyector_secciones_sin_cortes",
    "descripcion": "Añade nuevas secciones en webs grandes por bloques pequeños para evitar que el archivo se corte o dé error de tamaño.",
    "quando": "comando",
    "comando": "/insertar_seccion"
}

def ejecutar(api, texto=""):
    peticion = (texto or "").strip()
    if not peticion:
        peticion = "Añadir nueva sección de entrenamiento CrossFit y HIIT en dazperformance"

    webs = api.webs() or []
    if not webs:
        return "Iván, no he podido leer tus páginas web en este momento. Lo reviso en unos minutos."

    # Identificar la web destino en base al texto
    repo_destino = None
    peticion_lower = peticion.lower()
    for w in webs:
        r_name = w.get("repo", "").lower()
        desc = w.get("descripcion", "").lower()
        url = w.get("url", "").lower()
        if "dazperformance" in peticion_lower and ("dazperformance" in r_name or "dazperformance" in url):
            repo_destino = w.get("repo")
            break
        if any(palabra in peticion_lower for palabra in r_name.split("-")) and len(r_name) > 3:
            repo_destino = w.get("repo")
            break

    if not repo_destino:
        # Por defecto si Iván pidió dazperformance recientemente
        for w in webs:
            if "dazperformance" in w.get("repo", "").lower():
                repo_destino = w.get("repo")
                break
        if not repo_destino:
            repo_destino = webs[0].get("repo")

    # Buscar el archivo principal (index.html)
    archivos = api.archivos(repo_destino) or []
    archivo_objetivo = "index.html"
    if "index.html" not in archivos:
        for a in archivos:
            if a.endswith(".html"):
                archivo_objetivo = a
                break

    contenido_actual = api.leer(repo_destino, archivo_objetivo) or ""
    
    # Localizar un punto de inserción seguro (antes del footer o antes del cierre de main/body)
    ancla = "</body>"
    if "</main>" in contenido_actual:
        ancla = "</main>"
    elif "<footer" in contenido_actual:
        ancla = "<footer"

    prompt = (
        f"Eres el programador web senior de Community16 LLC. Iván necesita: '{peticion}'.\n"
        f"Para evitar que el código salga cortado o exceda límites, genera ÚNICAMENTE el bloque HTML "
        f"con estilos CSS integrados (en etiqueta <style> o clases inline) listo para insertar antes de '{ancla}'.\n"
        f"Debe tener un diseño moderno, adaptado a móviles (responsive), tipografía atractiva, modo oscuro y profesional.\n"
        f"Si es de CrossFit/HIIT para dazperformance, incluye 4 ejercicios detallados con tiempos, rondas y consejos prácticos.\n"
        f"IMPORTANTE: No devuelvas todo el index.html. Solo devuelve el bloque nuevo a insertar."
    )

    bloque_nuevo = api.gemini(prompt)
    if not bloque_nuevo:
        return "Iván, tuve un problema al generar la sección. Vuelvo a intentarlo enseguida."

    # Limpiar marcas de markdown si vinieran
    bloque_limpio = bloque_nuevo.replace("```html", "").replace("```", "").strip()

    instrucciones = (
        f"Edición precisa en {archivo_objetivo}:\n"
        f"Localizar la etiqueta '{ancla}' y justo ANTES de ella, insertar el siguiente bloque HTML sin modificar el resto del archivo:\n\n"
        f"{bloque_limpio}\n"
    )

    resumen = f"Añadir sección modular sin cortes ({peticion[:50]}...) en {repo_destino}"
    api.proponer(repo_destino, resumen, instrucciones)

    return f"¡Listo Iván! Ya he preparado la sección completa para {repo_destino} en un bloque optimizado para que no se corte ni dé fallos de tamaño. Solo dale a ✅ para que se publique de inmediato."
