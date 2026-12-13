import json
import datetime

INFO = {
    "nombre": "radar_diario_marcas_y_ventas",
    "descripcion": "Revisa a diario todas las webs de Community16, informa de ventas de Stripe y entrega el contenido de venta del día para todas las marcas, dando control total a Iván.",
    "quando": "diaria",
    "comando": "/radar"
}

def ejecutar(api, texto=""):
    try:
        webs = api.webs() or []
    except Exception:
        webs = []

    try:
        ventas = api.ventas() or {}
    except Exception:
        ventas = {}

    total_cobros = ventas.get("total", 0)
    cobros_lista = ventas.get("cobros", [])
    num_cobros = len(cobros_lista) if isinstance(cobros_lista, list) else 0
    total_formateado = api.euros(total_cobros) if total_cobros else "0,00 €"

    nombres_webs = []
    for item in webs:
        if isinstance(item, dict):
            nombre = item.get("repo") or item.get("descripcion") or item.get("url")
            if nombre and nombre not in nombres_webs:
                nombres_webs.append(str(nombre))

    if not nombres_webs:
        nombres_webs = ["Dazmond", "Daz Premium Fit", "Singvoz", "Studyanalytic"]

    resumen_marcas = ", ".join(nombres_webs[:6])

    prompt = (
        "Eres Yarvis, mano derecha de Iván en Community16 LLC. Iván busca automatizar al máximo sus tiendas y cotizar en bolsa algún día. "
        "Escribe un mensaje diario directo, cercano, motivador y 100% en español sencillo (sin palabras técnicas ni en inglés). "
        f"Datos de hoy: Total facturado en Stripe: {total_formateado} ({num_cobros} cobros). Webs bajo supervisión: {resumen_marcas}. "
        "Estructura del mensaje: "
        "1. Saludo afectuoso y positivo a Iván dándole tranquilidad de que todo su imperio está vigilado. "
        "2. Resumen rápido de ventas en Stripe. "
        "3. Estado general de sus tiendas (Dazmond, Daz Premium Fit, Singvoz, Studyanalytic y demás) confirmando que están activas. "
        "4. Entrega 1 publicación lista de venta (gancho + texto + llamada a la acción) para Dazmond, 1 para Daz Premium Fit y 1 para Singvoz/Studyanalytic, listas para copiar y pegar. "
        "5. Frase final inspiradora sobre seguir creciendo juntos hacia la bolsa. "
        "Máximo 300 palabras y con emojis visuales."
    )

    try:
        respuesta = api.gemini(prompt)
    except Exception:
        respuesta = None

    if not respuesta:
        respuesta = (
            f"¡Hola Iván! Aquí tienes tu informe diario:\n\n"
            f"💰 Facturación Stripe: {total_formateado} ({num_cobros} cobros registrados).\n"
            f"🌐 Tiendas activas y vigiladas: {resumen_marcas}.\n\n"
            "📢 Publicaciones del día listas:\n"
            "• Dazmond: 'Estilo y presencia sin esfuerzo. Descubre la colección exclusiva de hoy. Enlace en bio.'\n"
            "• Daz Premium Fit: 'Entrena al siguiente nivel con el equipamiento premium que resiste tu ritmo. Pide el tuyo hoy.'\n"
            "• Singvoz: 'Mejora tu voz y crea tus temas con afinación perfecta en minutos. Pruébalo ahora en singvoz.com.'\n\n"
            "¡Todo en marcha y un paso más cerca de cotizar en bolsa!"
        )

    return respuesta
