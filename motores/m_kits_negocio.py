"""Motor: kits de cada negocio en noche/kits/ de YARVIS y cuánto llevan sin actualizarse."""
import os
import re
import unicodedata

from motores import comun, negocios, util_negocio as u

NOMBRE = "kits_negocio"
FUNCION = "Comprueba que existe noche/kits/<negocio>.md de cada negocio y cuántos días lleva sin actualizarse"
METRICA = "kits con más de 14 días sin actualizar"
CADA_HORAS = 24

DIAS_MAX = 14
REPO_YARVIS = "ivanjalda/YARVIS"


def _slug(t, sep="-"):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", sep, t.lower()).strip(sep)


def candidatos(n):
    nombres = {_slug(n["nombre"]), _slug(n["nombre"], "_"), _slug(n["nombre"], ""), _slug(n["repo"].split("/")[-1]).lower()}
    if n.get("dominio"):
        nombres.add(n["dominio"].split(".")[0].lower())
    return sorted(nombres)


def run(ctx):
    carpeta = os.path.join(comun.RAIZ, "noche", "kits")
    previo = u.memoria(NOMBRE)
    antes = set((previo or {}).get("pendientes", []))
    faltan, viejos, sin_fecha, frescos = [], {}, 0, 0
    for n in negocios.NEGOCIOS:
        archivo = next((c + ".md" for c in candidatos(n) if os.path.isfile(os.path.join(carpeta, c + ".md"))), None)
        if not archivo:
            faltan.append(n["nombre"])
            continue
        try:
            c, d = comun.gh(f"/repos/{REPO_YARVIS}/commits?path=noche/kits/{archivo}&per_page=1")
        except Exception:
            c, d = 0, None
        fecha = None
        if c == 200 and isinstance(d, list) and d and isinstance(d[0], dict):
            com = d[0].get("commit") or {}
            fecha = u.parse_fecha(((com.get("committer") or {}).get("date")) or ((com.get("author") or {}).get("date")))
        if not fecha:
            sin_fecha += 1
            continue
        dias = (comun.ahora() - fecha).total_seconds() / 86400
        if dias > DIAS_MAX:
            viejos[n["nombre"]] = int(dias)
        else:
            frescos += 1
    existentes = len(negocios.NEGOCIOS) - len(faltan)
    if existentes and sin_fecha == existentes:
        return {"ok": False, "metrica": None, "detalle": "No pude leer la fecha de los kits en GitHub", "avisos": []}
    pendientes = set(viejos) | {"falta:" + f for f in faltan}
    avisos = []
    nuevos_viejos = sorted(k for k in viejos if k not in antes)
    nuevos_faltan = sorted(f for f in faltan if "falta:" + f not in antes)
    if nuevos_viejos:
        avisos.append(f"Kits sin actualizar hace más de {DIAS_MAX} días: " + ", ".join(f"{k} ({viejos[k]} d)" for k in nuevos_viejos[:8]))
    if nuevos_faltan:
        avisos.append("Negocios sin kit en noche/kits: " + ", ".join(nuevos_faltan[:10]))
    u.guardar(NOMBRE, {"pendientes": sorted(pendientes)}, ctx)
    det = f"{len(viejos)} kits con más de {DIAS_MAX} días, {frescos} al día, {len(faltan)} negocios sin kit"
    return {"ok": True, "metrica": len(viejos), "detalle": det, "avisos": avisos}
