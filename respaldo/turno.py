#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turno de respaldo de YARVIS: cada hora hace UNA tarea segura con IA gratis (ninguna es Claude)
y la guarda como PROPUESTA en noche/propuestas/<fecha>/. Nunca publica, nunca fusiona,
nunca toca precios, pagos, Stripe, credenciales ni datos de clientes.
El siguiente turno de Claude revisa, corrige y aplica lo bueno.

Uso:
  python3 respaldo/turno.py                 # tarea de esta hora
  python3 respaldo/turno.py --tarea revision --negocio DAZMOND
  python3 respaldo/turno.py --seco --salida /tmp/x   # prueba sin red ni IA
"""
import argparse
import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import enrutador  # noqa: E402

try:
    from zoneinfo import ZoneInfo
    MADRID = ZoneInfo("Europe/Madrid")
except Exception:
    MADRID = timezone(timedelta(hours=1))

SISTEMA = (
    "Eres un asistente de marketing y calidad web de Community16 LLC (empresa de EE. UU.). "
    "Reglas OBLIGATORIAS: 1) Usa SOLO la información del texto de la web que te doy; si falta un dato, "
    "escribe [FALTA DATO] en vez de inventarlo. 2) Nunca inventes cifras, opiniones de clientes, "
    "testimonios, premios ni resultados. 3) No propongas cambios de precios, pagos, Stripe, cuentas "
    "ni credenciales, y no uses datos personales de clientes. 4) Nada de promesas falsas ni garantías "
    "de resultados (dinero, salud, apuestas, visados). 5) Escribe claro y concreto."
)

TAREAS = {
    "revision": (
        "Revisa la portada de {nombre} ({dominio}) como si fueras un cliente de Miami que la ve por primera vez. "
        "Responde en ESPAÑOL sencillo con estas secciones en Markdown:\n"
        "## En 5 segundos\n¿Se entiende qué vende, para quién y cómo empezar? (sí/no y por qué)\n"
        "## 5 mejoras concretas para vender más\nCada una: qué cambiar, texto exacto propuesto en inglés y en español, "
        "y por qué ayuda a vender. Solo textos, diseño, SEO o confianza.\n"
        "## SEO\nTítulo y descripción propuestos (inglés y español, máx. 60 y 155 caracteres).\n"
        "## Dudas para Claude\nCosas que no se pueden saber solo con este texto.\n\n"
        "DATOS COMPROBADOS DE LA WEB:\n{hechos}\n\nTEXTO DE LA PORTADA:\n{texto}"
    ),
    "publicaciones": (
        "Escribe BORRADORES de 3 publicaciones para redes (Instagram/Facebook, TikTok, Pinterest) de {nombre} "
        "({dominio}) basadas SOLO en el texto de su web. Cada una en INGLÉS y en ESPAÑOL, con: gancho de la "
        "primera línea, texto (máx. 60 palabras), llamada a la acción que lleve a https://{dominio}/ y 5 "
        "etiquetas. Sin precios, sin testimonios, sin promesas de resultados. Formato Markdown con "
        "'## Publicación 1', etc.\n\nTEXTO DE LA WEB:\n{texto}"
    ),
}


def leer_web(dominio, espera=25):
    """Lee la portada real y devuelve (hechos, texto). Solo datos medidos, nada inventado."""
    hechos = {"dominio": dominio}
    texto = ""
    for ruta in ("/", "/robots.txt", "/sitemap.xml"):
        url = f"https://{dominio}{ruta}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (YARVIS-respaldo)"})
            with urllib.request.urlopen(req, timeout=espera) as r:
                estado, cuerpo = r.status, r.read(800000).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            estado, cuerpo = e.code, ""
        except Exception as e:
            estado, cuerpo = f"error ({type(e).__name__})", ""
        hechos[f"estado {ruta}"] = estado
        if ruta == "/" and cuerpo:
            m = re.search(r"<title[^>]*>(.*?)</title>", cuerpo, re.S | re.I)
            hechos["título"] = html.unescape(m.group(1).strip()) if m else "(sin título)"
            m = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)', cuerpo, re.I)
            hechos["descripción"] = html.unescape(m.group(1)) if m else "(sin descripción)"
            m = re.search(r"<html[^>]+lang=[\"']([^\"']+)", cuerpo, re.I)
            hechos["idioma"] = m.group(1) if m else "(sin lang)"
            hechos["h1"] = len(re.findall(r"<h1[\s>]", cuerpo, re.I))
            hechos["datos para Google (ld+json)"] = "sí" if "application/ld+json" in cuerpo else "no"
            hechos["viewport móvil"] = "sí" if re.search(r'name=["\']viewport', cuerpo, re.I) else "no"
            limpio = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", cuerpo, flags=re.S | re.I)
            limpio = re.sub(r"<[^>]+>", " ", limpio)
            texto = re.sub(r"\s+", " ", html.unescape(limpio)).strip()[:7000]
    return hechos, texto


SECRETOS = re.compile(r"(sk_(live|test)_\w+|rk_live_\w+|whsec_\w+|AIza[\w-]{30,}|gsk_\w{20,}|"
                      r"sk-or-[\w-]{20,}|ghp_\w{20,}|github_pat_\w+|\d{8,10}:[\w-]{30,})")
DELICADO = re.compile(r"(\$\s?\d|\d\s?(€|\$|usd\b|eur\b)|precio|price|stripe|pago|payment|descuento|discount)", re.I)


def limpiar(texto):
    """Quita cualquier cosa con forma de llave y marca las líneas que hablan de dinero."""
    texto = SECRETOS.sub("[OCULTO]", texto)
    lineas = []
    for l in texto.splitlines():
        lineas.append(("⚠️ REVISAR (habla de precio/pago): " + l) if DELICADO.search(l) else l)
    return "\n".join(lineas)


def elegir(ahora_utc, negocios):
    """Una tarea por hora, rotando: horas pares revisión, impares publicaciones; negocio en rueda."""
    n = ahora_utc.timetuple().tm_yday * 24 + ahora_utc.hour
    tarea = "revision" if n % 2 == 0 else "publicaciones"
    return tarea, negocios[(n // 2) % len(negocios)]


def trabajar(tarea, negocio, salida, seco=False, ahora_utc=None):
    ahora_utc = ahora_utc or datetime.now(timezone.utc)
    if seco:
        hechos = {"dominio": negocio["dominio"], "estado /": 200, "título": "Prueba"}
        texto = "Texto de prueba de la web. Plan Premium 9 $/mes. Clave sk_live_ABCDEF123456 filtrada."
        falso = lambda p, m: ((429, "agotado") if p == "Gemini" else
                              (200, {"choices": [{"message": {"content":
                               "## Prueba\nRespuesta de prueba.\nPremium por 9 $ al mes.\nLlave sk_live_ABCDEF123456"}}]}))
    else:
        hechos, texto = leer_web(negocio["dominio"])
        falso = None
    if not texto and not seco:
        respuesta, quien = None, "la web no devolvió texto"
    else:
        pedido = TAREAS[tarea].format(nombre=negocio["nombre"], dominio=negocio["dominio"],
                                      hechos=json.dumps(hechos, ensure_ascii=False, indent=1), texto=texto)
        respuesta, quien = enrutador.preguntar(pedido, SISTEMA, falso=falso, tarea=tarea)
    local = ahora_utc.astimezone(MADRID)
    carpeta = os.path.join(salida, local.strftime("%Y-%m-%d"))
    os.makedirs(carpeta, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", negocio["nombre"].lower()).strip("-")
    ruta = os.path.join(carpeta, f"{local.strftime('%H%M')}-{slug}-{tarea}.md")
    tabla = "\n".join(f"| {k} | {v} |" for k, v in hechos.items())
    if respuesta:
        cuerpo = (f"# Propuesta · {negocio['nombre']} · {tarea}\n\n"
                  f"- Hecha por: IA de respaldo **{quien}** (no es Claude) · {local.strftime('%d/%m/%Y %H:%M')} (Madrid)\n"
                  f"- Antes no respondieron: {'; '.join(getattr(enrutador, 'ULTIMOS_FALLOS', None) or []) or 'ninguna'}\n"
                  f"- Estado: **SIN REVISAR** — Claude la revisa, corrige y decide en el siguiente turno. No publicar tal cual.\n"
                  f"- Repositorio del negocio: {negocio['repo']}\n\n"
                  f"## Datos medidos de la web (reales)\n| Dato | Valor |\n|---|---|\n{tabla}\n\n"
                  f"## Propuesta de la IA\n\n{limpiar(respuesta)}\n")
    else:
        cuerpo = (f"# Sin propuesta · {negocio['nombre']} · {tarea}\n\n"
                  f"Ninguna IA gratis respondió a las {local.strftime('%H:%M')} (Madrid). Motivo: {limpiar(quien)}\n\n"
                  f"## Datos medidos de la web (reales)\n| Dato | Valor |\n|---|---|\n{tabla}\n")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(cuerpo)
    print(("OK " if respuesta else "SIN IA ") + ruta + " · " + quien[:200])
    return ruta, bool(respuesta)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarea", choices=list(TAREAS))
    ap.add_argument("--negocio")
    ap.add_argument("--seco", action="store_true")
    ap.add_argument("--salida", default=os.path.join(RAIZ, "noche", "propuestas"))
    a = ap.parse_args()
    with open(os.path.join(AQUI, "negocios.json"), encoding="utf-8") as f:
        negocios = json.load(f)["negocios"]
    ahora = datetime.now(timezone.utc)
    tarea, negocio = elegir(ahora, negocios)
    if a.tarea:
        tarea = a.tarea
    if a.negocio:
        negocio = next(n for n in negocios if n["nombre"].lower() == a.negocio.lower())
    print("IA con llave:", ", ".join(enrutador.disponibles()) or "ninguna")
    n_turnos = turnos_perdidos(a.salida, ahora)  # se mide ANTES de escribir la propuesta de ahora
    trabajar(tarea, negocio, a.salida, seco=a.seco)
    # GitHub se salta muchos horarios: si hace horas que no hay propuesta, recupera los turnos perdidos (máx. 3 por vuelta).
    if not (a.tarea or a.negocio or a.seco):
        for k in range(1, n_turnos):
            t2, n2 = elegir(ahora - timedelta(hours=k), negocios)
            trabajar(t2, n2, a.salida, ahora_utc=ahora + timedelta(minutes=k))
    return 0  # nunca rompe el workflow: si ninguna IA responde, queda anotado


def turnos_perdidos(salida, ahora_utc, maximo=3):
    """Cuántos turnos hacer en esta vuelta (1 = solo el de ahora): uno por cada 2 h sin propuesta, hasta `maximo`.
    Mira la propuesta más reciente de las carpetas por día (nombre AAAA-MM-DD/HHMM-...) en hora de Madrid."""
    ultima = None
    try:
        for dia in sorted(os.listdir(salida), reverse=True)[:2]:
            for f in os.listdir(os.path.join(salida, dia)):
                m = re.match(r"(\d{2})(\d{2})-", f)
                if m and re.match(r"\d{4}-\d{2}-\d{2}$", dia):
                    t = datetime.strptime(dia + f" {m.group(1)}:{m.group(2)}", "%Y-%m-%d %H:%M").replace(tzinfo=MADRID)
                    if ultima is None or t > ultima:
                        ultima = t
    except OSError:
        pass
    if ultima is None:
        return 1
    horas = (ahora_utc - ultima).total_seconds() / 3600
    return max(1, min(maximo, 1 + int(horas // 2)))


if __name__ == "__main__":
    sys.exit(main())
