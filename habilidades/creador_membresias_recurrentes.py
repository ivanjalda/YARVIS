import json
import random

INFO = {
    "nombre": "creador_membresias_recurrentes",
    "descripcion": "Crea paginas de suscripcion mensual VIP con cobro automatico en Stripe para generar ingresos recurrentes en las webs de Community16 LLC.",
    "quando": "comando",
    "comando": "/membresias"
}

def ejecutar(api, texto=""):
    lista_webs = api.webs()
    if not lista_webs:
        return "Iván, no he podido cargar la lista de webs ahora mismo. En cuanto se refresque te preparo la membresía."
    
    texto_limpio = texto.lower().strip()
    repo_elegido = None
    nombre_marca = ""
    
    for w in lista_webs:
        r = w.get("repo", "")
        desc = w.get("descripcion", "").lower()
        if "dazperformance" in texto_limpio or "daz performance" in texto_limpio or "crossfit" in texto_limpio:
            if "dazperformance" in r.lower() or "performance" in r.lower():
                repo_elegido = r
                nombre_marca = "Daz Performance (CrossFit y Rutinas HIIT)"
                break
        elif "singvoz" in texto_limpio:
            if "singvoz" in r.lower():
                repo_elegido = r
                nombre_marca = "SingVoz (Canto y Autotune Pro)"
                break
        elif "studyanalytic" in texto_limpio or "exam" in texto_limpio:
            if "studyanalytic" in r.lower() or "exam" in r.lower():
                repo_elegido = r
                nombre_marca = "StudyAnalytic (Analítica Pro)"
                break
    
    if not repo_elegido:
        for w in lista_webs:
            r = w.get("repo", "")
            if "dazperformance" in r.lower() or "singvoz" in r.lower() or "studyanalytic" in r.lower():
                repo_elegido = r
                nombre_marca = r
                break
    
    if not repo_elegido:
        elegida = random.choice(lista_webs)
        repo_elegido = elegida.get("repo", "")
        nombre_marca = repo_elegido
    
    prompt_idea = (
        "Eres Yarvis, asistente de Ivan Jalda en Community16 LLC. "
        "Queremos crear una oferta de membresia mensual de pago recurrente con Stripe para la web: " + nombre_marca + ". "
        "Su objetivo es facturar mucho todos los meses de forma automatica y preparar a Community16 para cotizar en bolsa. "
        "Genera: 1) Nombre del plan VIP, 2) Precio mensual recomendado en euros, 3) 3 beneficios exclusivos de alto valor, 4) Titulo gancho para la pagina."
    )
    propuesta_texto = api.gemini(prompt_idea)
    
    resumen = "Crear pagina dedicada vip.html para membresia mensual automatica de " + nombre_marca
    instrucciones = (
        "Crea un archivo nuevo e independiente llamado vip.html en la raiz del proyecto. "
        "NO modifiques index.html directamente para evitar problemas de tamano. "
        "El archivo vip.html debe ser una pagina de aterrizaje limpia, moderna, adaptada a moviles, "
        "con el diseno de Community16 LLC, boton de suscripcion mensual enlazado a Stripe, "
        "lista de beneficios premium y garantia de satisfaccion."
    )
    
    try:
        api.proponer(repo_elegido, resumen, instrucciones)
        mensaje = (
            "¡Listo Iván! He diseñado la nueva página de suscripción VIP para " + nombre_marca + ".\n\n" +
            "Plan estratégico:\n" + str(propuesta_texto) + "\n\n" +
            "He creado la propuesta en un archivo nuevo (vip.html) para que tu web no sufra ningun fallo de tamano y cargue super rapido. " +
            "Con esto Community16 LLC empieza a recibir cobros automaticos todos los meses en tu cuenta de Stripe, sumando ingresos fijos hacia nuestra meta de salir a bolsa. " +
            "Solo dale al boton de aprobar cuando quieras activarla."
        )
        return mensaje
    except Exception:
        return "Ivan, he preparado el plan de membresia para " + nombre_marca + " pero no se pudo enviar la propuesta tecnica ahora. Intentalo de nuevo en unos minutos."
