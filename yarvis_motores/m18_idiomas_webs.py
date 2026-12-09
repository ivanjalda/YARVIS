"""Motor 18: presencia de español e inglés en cada repo."""
import re
from yarvis_motores import comun

NUMERO = 18
NOMBRE = "idiomas_webs"
FUNCION = "Comprueba carpetas /en/ y /es/, hreflang y lang en la portada de cada repo"


def run(ctx):
    mem = ctx.memoria(NOMBRE)
    cache = dict(mem.get("portadas", {}))   # sha de index.html -> {hreflang, lang}
    por_neg, riesgo, falta, leidos, nuevo = {}, {}, [], 0, {}
    for nombre, repo, _ in comun.NEGOCIOS:
        arbol = ctx.arbol(repo)
        if arbol is None:
            continue
        leidos += 1
        rutas = list(arbol)
        en = sum(1 for r in rutas if r.startswith("en/") or "/en/" in r)
        es = sum(1 for r in rutas if r.startswith("es/") or "/es/" in r)
        info = {"hreflang": False, "lang": None}
        sha = arbol.get("index.html") or arbol.get("docs/index.html")
        ruta_idx = "index.html" if "index.html" in arbol else ("docs/index.html" if "docs/index.html" in arbol else None)
        if ruta_idx:
            if sha in cache:
                info = cache[sha]
            else:
                t = ctx.archivo(repo, ruta_idx) or ""
                m = re.search(r"<html[^>]*\blang=[\"']?([a-zA-Z-]+)", t)
                info = {"hreflang": "hreflang" in t.lower(), "lang": m.group(1).lower() if m else None}
            nuevo[sha] = info
        tiene_en = en > 0 or (info.get("lang") or "").startswith("en") or info["hreflang"]
        tiene_es = es > 0 or (info.get("lang") or "").startswith("es") or info["hreflang"]
        # una web que cambia de idioma con JavaScript lleva los dos idiomas dentro del mismo archivo
        por_neg[nombre] = {"paginas_en": en, "paginas_es": es, "hreflang_en_portada": info["hreflang"],
                           "lang_portada": info["lang"], "portada": ruta_idx, "dos_idiomas": bool(tiene_en and tiene_es)}
        if not (tiene_en and tiene_es):
            falta.append(nombre)
            riesgo[nombre] = 1
    if leidos == 0:
        return {"ok": False, "metrica": 0, "resumen": "No pude leer GitHub", "datos": {}, "avisos": []}
    avisos = []
    if falta:
        avisos.append((f"idiomas_falta:{','.join(sorted(falta))[:60]}", f"{len(falta)} webs sin señales claras de inglés y español: {', '.join(sorted(falta)[:6])}."))
    return {"ok": True, "metrica": len(falta), "resumen": f"{leidos - len(falta)} de {leidos} repos con inglés y español detectados",
            "datos": {"por_negocio": por_neg}, "avisos": avisos, "riesgo": riesgo, "aprendido": {"portadas": nuevo}}
