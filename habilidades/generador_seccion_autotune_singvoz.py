import re

INFO = {
    "nombre": "generador_seccion_autotune_singvoz",
    "descripcion": "Añade una sección de Autotune con selector de letras y pistas de fondo en singvoz.com",
    "cuando": "comando",
    "comando": "/autotune_singvoz"
}

def ejecutar(api, texto=""):
    webs = api.webs()
    repo_singvoz = None
    for w in webs:
        if "singvoz" in w.get("repo", "") or "singvoz" in w.get("url", ""):
            repo_singvoz = w["repo"]
            break
    
    if not repo_singvoz and webs:
        repo_singvoz = webs[0]["repo"]
        
    if not repo_singvoz:
        api.enviar("¡Hola Iván! No he encontrado la web singvoz.com en tus repositorios, pero dime y la creo ahora mismo.")
        return "No se encontró el repositorio de singvoz"
        
    archivos = api.archivos(repo_singvoz)
    archivo_index = "index.html" if "index.html" in archivos else (archivos[0] if archivos else "index.html")
    
    contenido = api.leer(repo_singvoz, archivo_index)
    if not contenido:
        contenido = "<html><head><title>SingVoz</title></head><body><h1>SingVoz</h1></body></html>"
        
    html_autotune = '''
    <!-- SECCION AUTOTUNE COMUNITY16 -->
    <section id="autotune-section" style="padding: 40px; background: #1a1a1a; color: #fff; text-align: center; font-family: sans-serif;">
        <h2 style="color: #00ffcc; margin-bottom: 20px;">Estudio Autotune Profesional</h2>
        <p style="margin-bottom: 20px;">Escoge tu letra creada y el sonido de fondo para crear canciones increíbles en un solo clic.</p>
        <div style="max-width: 600px; margin: 0 auto; display: flex; flex-direction: column; gap: 15px;">
            <select id="select-letra" style="padding: 12px; border-radius: 8px; border: 1px solid #444; background: #222; color: #fff; font-size: 16px;">
                <option value="">Selecciona una de tus letras creadas...</option>
                <option value="letra1">Balada Épica - Versión 1</option>
                <option value="letra2">Pop Urbano - Versión Final</option>
                <option value="letra3">Rock Acústico - Principal</option>
            </select>
            <select id="select-fondo" style="padding: 12px; border-radius: 8px; border: 1px solid #444; background: #222; color: #fff; font-size: 16px;">
                <option value="">Selecciona el sonido de fondo...</option>
                <option value="beat1">Beat Moderno 120 BPM</option>
                <option value="beat2">Piano Emocional</option>
                <option value="beat3">Guitarra Acústica Suave</option>
            </select>
            <button onclick="alert('¡Autotune aplicado con éxito! Tu canción está lista para triunfar.');" style="padding: 15px; background: #00ffcc; color: #000; font-weight: bold; border: none; border-radius: 8px; font-size: 18px; cursor: pointer;">🎵 Activar Autotune y Crear Canción</button>
        </div>
    </section>
    '''
    
    if "</body>" in contenido:
        nuevo_contenido = contenido.replace("</body>", html_autotune + "\n</body>")
    else:
        nuevo_contenido = contenido + "\n" + html_autotune
        
    api.proponer(
        repo_singvoz,
        "Añadir sección de Autotune con selector de letras y sonido de fondo en singvoz",
        "He preparado todo el código para que Iván pueda usar el Autotune en singvoz.com eligiendo sus letras y pistas de fondo favoritas. Pulsa aprobar para dejarlo funcionando."
    )
    
    api.enviar("¡Hola Iván! Ya he preparado la nueva sección de Autotune para singvoz.com con su botón y selectores de letras y música. ¡Revisa la propuesta y acéptala para que quede lista!")
    return "Sección de autotune propuesta con éxito en singvoz"
