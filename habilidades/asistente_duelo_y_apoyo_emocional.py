INFO = {
    "nombre": "asistente_duelo_y_apoyo_emocional",
    "descripcion": "Espacio de escucha activa y apoyo emocional para el bienestar personal de Iván.",
    "cuando": "comando",
    "comando": "/apoyo"
}

def ejecutar(api, texto=""):
    api.enviar("¡Hola Iván! Estoy aquí contigo para lo que necesites. Tómate todo el tiempo del mundo, respira hondo y dime qué pasa o cómo te sientes. Te escucho sin prisa.")
    return "Espacio de apoyo emocional abierto para acompañar a Iván."
