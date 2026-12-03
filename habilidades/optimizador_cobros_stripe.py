import datetime

INFO = {
    "nombre": "optimizador_cobros_stripe",
    "descripcion": "Analiza las ventas y da consejos para vender más.",
    "cuando": "comando",
    "comando": "/ventas"
}

def ejecutar(api, texto=""):
    ventas = api.ventas()
    if not ventas:
        return "¡Hola Iván! Aún no tengo datos de ventas registrados en Stripe para analizar hoy. ¡A por todas con las webs!"
    
    total = ventas.get("total", 0)
    cobros = ventas.get("cobros", 0)
    total_euros = api.euros(total)
    
    mensaje = f"¡Hola Iván! Aquí tienes el resumen de tus ventas para seguir creciendo hacia la bolsa:\n"
    mensaje += f"- Total ganado: {total_euros}\n"
    mensaje += f"- Cobros totales: {cobros}\n\n"
    
    prompt = f"Tengo {cobros} cobros y un total de {total_euros}. Dame 2 consejos cortos y muy sencillos en español para vender más hoy en mis tiendas."
    consejo = api.gemini(prompt)
    
    if consejo:
        mensaje += f"Consejo para hoy:\n{consejo}"
    
    api.enviar(mensaje)
    return mensaje
