import datetime

INFO = {
    "nombre": "apoyo_emocional_y_personal",
    "descripcion": "Brinda un espacio privado de escucha activa y apoyo positivo para ayudar a Iván con su bienestar personal.",
    "cuando": "comando",
    "comando": "/apoyo"
}

def ejecutar(api, texto=""):
    if not texto:
        api.enviar("¡Hola Iván! Estoy aquí contigo. Cuéntame cómo te sientes o qué pasa, y lo charlamos con calma.")
        return "Conversación de apoyo iniciada."
    
    prompt = f"Eres Yarvis, el asistente y amigo de Iván. Él te dice esto sobre su situación personal: '{texto}'. Responde de forma muy cercana, cariñosa, empática y en positivo, dándole ánimos y recordándole lo mucho que vale y todo lo que está logrando con Community16. No uses tecnicismos."
    
    respuesta_ia = api.gemini(prompt, en_json=False)
    if respuesta_ia:
        api.enviar(respuesta_ia)
        return "Mensaje de apoyo enviado."
    else:
        api.enviar("Te mando un abrazo muy fuerte, Iván. Todo va a salir bien y estoy aquí para lo que necesites.")
        return "Mensaje de apoyo por defecto enviado."
