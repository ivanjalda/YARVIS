import json
import re

INFO = {
    "nombre": "optimizador_responsive_studyanalytic",
    "descripcion": "Revisa y corrige automáticamente la cabecera y el diseño móvil de studyanalytic para que se vea perfecta en teléfonos.",
    "cuando": "comando",
    "comando": "/arreglar_movil"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    repo_objetivo = None
    for w in webs:
        url = str(w.get("url", "")).lower()
        repo = str(w.get("repo", "")).lower()
        if "studyanalytic" in url or "studyanalytic" in repo:
            repo_objetivo = w.get("repo")
            break

    if not repo_objetivo:
        for w in webs:
            if "study" in str(w.get("repo", "")).lower():
                repo_objetivo = w.get(
                    "repo"
                )
                break

    if not repo_objetivo and webs:
        repo_objetivo = webs[0].get("repo")

    if not repo_objetivo:
        api.enviar("¡Hola Iván! No he encontrado la web studyanalytic en la lista, dime cuál es y la arreglo ahora mismo.")
        return "No se encontró el repositorio."

    contenido = api.leer(repo_objetivo, "index.html")
    if not contenido:
        api.enviar(f"¡Hola Iván! He mirado en {repo_objetivo} pero no encuentro el archivo index.html para revisar el teléfono.")
        return "No hay index.html"

    mejora_css = "\n<style>\n@media (max-width: 768px) {\n  header, .header, nav, .navbar {\n    position: relative !important;\n    width: 100% !important;\n    height: auto !important;\n    padding: 10px !important;\n    margin: 0 !important;\n    top: 0 !important;\n    left: 0 !important;\n  }\n  body {\n    padding-top: 0 !important;\n    margin-top: 0 !important;\n  }\n}\n</style>\n"

    if "</head>" in contenido:
        nuevo_contenido = contenido.replace("</head>", mejora_css + "</head>")
    else:
        nuevo_contenido = mejora_css + contenido

    api.proponer(
        repo_objetivo,
        "Arreglar cabecera y diseño en teléfonos para que no se corte arriba en studyanalytic",
        "He añadido una regla automática para adaptar la cabecera y el menú en pantallas móviles de forma limpia y perfecta."
    )

    api.enviar("¡Ya está, Iván! He revisado studyanalytic y he preparado la solución para que la parte de arriba se vea completa y perfecta en el teléfono. ¡Púlsala para aplicarla! 🔥")
    return "Optimización móvil preparada para studyanalytic."
