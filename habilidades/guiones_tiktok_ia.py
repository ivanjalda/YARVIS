INFO = {
    "nombre": "guiones_tiktok_ia",
    "descripcion": "Crea guiones virales para TikTok y prompts para generar vídeos e imágenes de venta con IA",
    "cuando": "comando",
    "comando": "/tiktok",
}

def ejecutar(api, texto=""):
    tema = texto.strip() if texto else ""
    tiendas = []
    webs = api.webs()
    if webs:
        for w in webs:
            desc = w.get("descripcion", "")
            repo = w.get("repo", "")
            if desc:
                tiendas.append(desc)
            elif repo:
                tiendas.append(repo)

    contexto_tiendas = ", ".join(tiendas[:3]) if tiendas else "marcas de fitness y moda de Community16"

    if not tema:
        tema = "los productos estrella de nuestras tiendas para conseguir compras hoy"

    prompt = (
        "Eres el director de contenido viral de Community16 LLC para Ivan. "
        "Genera un contenido viral listo para publicar en TikTok/Reels enfocado en vender rapido. "
        "Tiendas de Ivan: " + contexto_tiendas + ". "
        "Tema pedido: " + tema + ".\n\n"
        "Responde en espanol sencillo y estructurado asi:\n"
        "1. GANCHO (primeros 3 segundos para atrapar a la gente)\n"
        "2. GUION (texto exacto de voz en off, 20-30 segundos, venta directa)\n"
        "3. PROMPT DE VIDEO/IMAGEN IA (descripcion visual lista para copiar en Midjourney o generadores de video)\n"
        "4. TEXTO DEL POST Y HASHTAGS (para publicar directo con enlace a la tienda)"
    )

    resultado = api.gemini(prompt)
    if not resultado:
        return "No se pudo generar el guion ahora mismo. Prueba de nuevo escribiendo /tiktok."

    return (
        "¡Listo, Ivan! Aqui tienes tu contenido viral y prompt de IA para TikTok:\n\n" + str(resultado)
    )
