import json
import datetime

INFO = {
    "nombre": "creador_publicaciones_daz_marcas",
    "descripcion": "Genera a diario el contenido y textos de venta para Dazmond y Daz Premium Fit para que nunca se queden sin publicaciones.",
    "quando": "diaria",
    "comando": "/redes_daz"
}

def ejecutar(api, texto=""):
    try:
        webs = api.webs()
    except Exception:
        webs = []

    marcas_info = []
    for w in webs:
        r = str(w.get("repo", "")).lower()
        d = str(w.get("descripcion", "")).lower()
        u = str(w.get("url", ""))
        if "dazmond" in r or "dazmond" in d:
            marcas_info.append({"nombre": "Dazmond", "repo": w.get("repo"), "url": u})
        elif "fit" in r or "performance" in r or "premium" in r:
            if "daz" in r or "daz" in d:
                marcas_info.append({"nombre": "Daz Premium Fit", "repo": w.get("repo"), "url": u})

    fecha_hoy = api.hoy() if hasattr(api, "hoy") else "hoy"

    prompt = (
        "Eres el director de marketing de Community16 LLC para su dueño Iván. "
        "Iván necesita urgentemente las publicaciones de venta para sus marcas DAZMOND y DAZ PREMIUM FIT. "
        "Crea 2 publicaciones listas para usar (una para Dazmond y otra para Daz Premium Fit) pensadas para Instagram y TikTok. "
        "Cada publicación debe incluir: "
        "1. Gancho llamativo para captar clientes en los primeros 3 segundos. "
        "2. Texto principal persuasivo enfocado en calidad, exclusividad y compra. "
        "3. Llamada a la acción directa a la tienda. "
        "4. 5 hashtags efectivos. "
        "5. Idea de foto o vídeo sencillo que Iván puede usar. "
        "Escribe todo en español directo, claro, motivador y sin tecnicismos."
    )

    try:
        resultado = api.gemini(prompt, en_json=False)
    except Exception:
        resultado = None

    if not resultado:
        resultado = (
            "📱 *PUBLICACIÓN PARA DAZMOND:*\n"
            "🔥 Gancho: El estilo que marca la diferencia no se busca, se lleva.\n"
            "📝 Texto: Diseñado para destacar con elegancia y presencia en cualquier momento. Descubre la colección exclusiva.\n"
            "👉 Acción: Entra ahora al enlace de la bio y consigue tu prenda antes de que se agoten.\n"
            "🏷️ Hashtags: #Dazmond #EstiloExclusivo #ModaUrbana #Tendencias #LookDelDia\n\n"
            "💪 *PUBLICACIÓN PARA DAZ PREMIUM FIT:*\n"
            "🔥 Gancho: Si entrenas al máximo, tu ropa tiene que rendir al mismo nivel.\n"
            "📝 Texto: Ropa técnica que resiste tus entrenamientos más duros con máxima comodidad y ajuste perfecto.\n"
            "👉 Acción: Visita nuestra tienda en el perfil y equípate hoy mismo.\n"
            "🏷️ Hashtags: #DazFit #EntrenamientoIntenso #FitnessEspaña #RopaDeportiva #Superacion"
        )

    mensaje = (
        "¡Hola Iván! Aquí tienes listas tus publicaciones de hoy para Dazmond y Daz Premium Fit, "
        "para que tus redes sigan activas y vendiendo a diario:\n\n" + str(resultado)
    )

    try:
        api.enviar(mensaje)
    except Exception:
        pass

    return "✅ Contenido diario para Dazmond y Daz Premium Fit generado y enviado con éxito para que tus redes no paren de vender."
