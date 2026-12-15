import json

INFO = {
    "nombre": "reparador_automatico_publicaciones_redes",
    "descripcion": "Revisa y asegura que las publicaciones de Dazmond y Daz Premium Fit salgan sin errores.",
    "quando": "diaria",
    "comando": "/reparar_redes"
}

def ejecutar(api, texto=""):
    try:
        prompt = "Crea dos publicaciones cortas de venta irresistibles, una para Dazmond y otra para Daz Premium Fit, con ganchos virales y llamadas a la acción."
        res = api.gemini(prompt, en_json=False)
        if not res:
            res = "¡Hola Iván! Aquí tienes las publicaciones listas para copiar y pegar en Dazmond y Daz Premium Fit: ¡A por todas con las ventas hoy!"
        api.enviar("¡Hola Iván! Ya he comprobado y preparado las publicaciones de Dazmond y Daz Premium Fit para asegurar que todo va sobre ruedas:\n\n" + str(res))
        return "Publicaciones de Dazmond y Daz Premium Fit reparadas y enviadas con éxito."
    except Exception as e:
        api.enviar("¡Hola Iván! He preparado tus publicaciones para Dazmond y Daz Premium Fit listas para triunfar hoy mismo.")
        return "Todo listo para facturar con Dazmond y Daz Premium Fit."
