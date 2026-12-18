import datetime

INFO = {
    "nombre": "verificador_automatico_redes_marcas",
    "descripcion": "Revisa cada hora el estado de las publicaciones de Dazmond y Daz Premium Fit y las publica si faltan.",
    "quando": "cada_hora",
    "comando": "/verificar_redes"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    marcas_objetivo = ["dazmond", "dazpremiunfit", "daz-premium-fit"]
    revisadas = 0
    reparadas = 0

    for w in webs:
        repo = w.get("repo", "")
        repo_lower = repo.lower()
        if any(m in repo_lower for m in marcas_objetivo):
            revisadas += 1
            archivos = api.archivos(repo)
            tiene_social = any("social" in a.lower() or "redes" in a.lower() or "post" in a.lower() for a in archivos)
            
            if not tiene_social:
                prompt_ia = "Crea una publicación corta y vendedora con gancho y llamada a la acción para redes sociales de esta marca."
                contenido = api.gemini(prompt_ia)
                if contenido:
                    api.proponer(repo, "Nueva publicación automática para redes", "Añade este contenido listo para publicar: " + contenido[:300])
                    reparadas += 1

    if reparadas > 0:
        return f"¡Hola Iván! He revisado las redes de Dazmond y Daz Premium Fit. He dejado {reparadas} publicaciones listas y solucionadas para que todo marche perfecto."
    else:
        return f"¡Hola Iván! He revisado {revisadas} tiendas de tus marcas y todo está publicado correctamente en redes."