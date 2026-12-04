INFO = {"nombre": "psicologo_privado_ia", "descripcion": "Espacio de conversacion privada y apoyo personal", "cuando": "comando", "comando": "/psicologo"}

def ejecutar(api, texto=""):
    if not texto:
        api.enviar("¡Hola Iván! Aquí tienes tu espacio privado y seguro para hablar de lo que necesites o para revisar cómo mejorar las rutinas de ejercicios en Daz Performance. Escribe lo que quieras después del comando.")
        return "Espacio privado abierto"
    
    prompt = f"Eres el asistente personal y de apoyo de Iván, dueño de Community16 LLC. Iván te ha comentado lo siguiente: '{texto}'. Responde de forma muy cercana, positiva, sencilla y motivadora en español, sin tecnicismos, ayudándole a sentirse bien y dándole ideas prácticas si habla de entrenamiento o bienestar."
    
    respuesta = api.gemini(prompt)
    if respuesta:
        api.enviar(respuesta)
        return "Conversación privada atendida con éxito"
    else:
        api.enviar("¡Hola Iván! Te leo perfectamente. Sigamos adelante con toda la energía hacia nuestros objetivos en Community16 LLC.")
        return "Mensaje recibido"
