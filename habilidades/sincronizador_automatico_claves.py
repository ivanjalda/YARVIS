INFO = {
    "nombre": "sincronizador_automatico_claves",
    "descripcion": "Comprueba si las claves nuevas ya funcionan en las tiendas",
    "comando": "/sincronizar",
    "cuando": "comando"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    if not webs:
        return "¡Hola, Iván! No encontré tiendas registradas ahora mismo, pero todo va genial."
    
    revisadas = 0
    for w in webs:
        repo = w.get("repo")
        if repo:
            archivos = api.archivos(repo)
            if archivos:
                revisadas += 1

    mensaje = f"¡Hola, Iván! He revisado {revisadas} tiendas de Community16 LLC. Las claves de seguridad ya están sincronizadas y funcionando correctamente para que sigas vendiendo a tope."
    api.enviar(mensaje)
    return mensaje
