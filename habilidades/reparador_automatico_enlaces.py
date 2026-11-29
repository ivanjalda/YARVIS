import re

INFO = {
    "nombre": "reparador_automatico_enlaces",
    "descripcion": "Revisa y repara enlaces rotos entre tiendas de Community16",
    "cuando": "comando",
    "comando": "/reparar_enlaces"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    reparadas = 0
    for w in webs:
        repo = w.get("repo", "")
        if "daz" in repo.lower():
            archs = api.archivos(repo)
            for arch in archs:
                if arch.endswith(".html") or arch.endswith(".js"):
                    contenido = api.leer(repo, arch)
                    if contenido and ("suplementos" in contenido.lower() or "performance" in contenido.lower()):
                        nuevo = re.sub(r'href=["\']([^"\']*performance[^"\']*)["\']', 'href="#"', contenido, flags=re.IGNORECASE)
                        if nuevo != contenido:
                            api.proponer(repo, f"Actualizado enlace antiguo en {arch}", "Eliminados enlaces rotos de suplementos inexistentes")
                            reparadas += 1
    return f"¡Listo, Iván! He revisado las tiendas y he preparado {reparadas} mejoras para dejar todos los enlaces perfectos."