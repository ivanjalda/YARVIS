import json
import random

INFO = {
    "nombre": "consejero_estrategico_negocios",
    "descripcion": "Genera ideas y estrategias de negocio de alto nivel para escalar y automatizar las webs de Community16.",
    "cuando": "diaria"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    nombres_webs = []
    for w in webs:
        nombres_webs.append(w.get("repo", "web"))
    
    resumen_webs = ", ".join(nombres_webs) if nombres_webs else "tiendas de Community16"
    
    consulta = texto.strip() if texto else ""
    
    prompt = (
        "Eres el asesor de negocios de élite de Iván y Community16 LLC. "
        "Tienes el conocimiento equivalente a 10 carreras universitarias y 20 masters de negocios, finanzas y automatización. "
        "Tu objetivo supremo es ayudar a Iván a facturar mucho más, automatizar todo al 100% y crear un imperio que pueda cotizar en bolsa.\n\n"
        "Reglas de respuesta:\n"
        "1. Habla en español muy claro, directo, motivador y sin tecnicismos.\n"
        "2. Enfócate en soluciones prácticas para sus webs y tiendas actuales: " + resumen_webs + ".\n"
        "3. Si el usuario hace una pregunta o pide una idea, dale una propuesta concreta, paso a paso y lista para monetizar.\n"
    )
    
    if consulta:
        prompt += "Pregunta o tema de Iván: " + consulta
    else:
        prompt += (
            "Hoy propón 1 idea de negocio o producto digital de alta rentabilidad y suscripción automática "
            "que se pueda añadir a sus tiendas actuales hoy mismo para aumentar ingresos sin trabajo manual."
        )
    
    respuesta = api.gemini(prompt)
    if not respuesta:
        return "Iván, hoy he revisado tus negocios. Todo marcha estable. Mañana te traeré una nueva estrategia de monetización."
    
    lineas = [
        "💼 *CONSEJERO DE NEGOCIOS COMMUNITY16* 🚀",
        "",
        respuesta.strip()
    ]
    
    return "\n".join(lineas)
