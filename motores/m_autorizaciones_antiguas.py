"""Motor: avisa de los puntos de noche/autorizaciones.md que llevan más de 3 días sin resolver."""
import hashlib
import os
import re

from motores import comun, util_negocio

NOMBRE = "autorizaciones_antiguas"
FUNCION = "Avisa de los puntos de autorizaciones.md con más de 3 días sin resolver (resumen solo si cambia)"
METRICA = "puntos de autorización con más de 3 días"
CADA_HORAS = 24
DIAS_VIEJO = 3
PUNTO = re.compile(r"^\s*(\d+)\.\s+(?:\*\*)?(.+?)(?:\*\*)?(?:\s·.*)?$")


def _leer(ctx):
    try:
        with open(os.path.join(comun.RAIZ, "noche", "autorizaciones.md"), encoding="utf-8") as f:
            return f.read()
    except Exception:  # noqa: BLE001
        pass
    try:
        return comun.raw(ctx.get("repo", "ivanjalda/YARVIS"), "noche/autorizaciones.md")
    except Exception:  # noqa: BLE001
        return None


def _fecha_de_linea(linea, ahora):
    m = re.search(r"(20\d{2})-(\d{2})-(\d{2})", linea)
    try:
        if m:
            return util_negocio.parse_fecha(f"{m.group(1)}-{m.group(2)}-{m.group(3)}")
        m = re.search(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", linea)
        if m:
            anio = int(m.group(3)) if m.group(3) else ahora.year
            anio += 2000 if anio < 100 else 0
            f = util_negocio.parse_fecha(f"{anio:04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}")
            if f and f > ahora:
                f = f.replace(year=f.year - 1) if not m.group(3) else None
            return f
    except Exception:  # noqa: BLE001
        return None
    return None


def run(ctx):
    texto = _leer(ctx)
    if not texto:
        return {"ok": False, "metrica": None, "detalle": "no pude leer noche/autorizaciones.md", "avisos": []}
    ahora = comun.ahora()
    puntos, en_hecho = {}, False
    for l in texto.splitlines():
        if l.startswith("## "):
            en_hecho = l.startswith("## Hecho")
            continue
        if en_hecho:
            continue
        m = PUNTO.match(l)
        if m:
            titulo = re.sub(r"\*+", "", m.group(2)).strip()[:70]
            puntos[m.group(1)] = (titulo, _fecha_de_linea(l, ahora))
    mem = util_negocio.memoria(NOMBRE) or {}
    vistos = mem.get("vistos", {})
    nuevos_vistos, viejos = {}, []
    for n, (titulo, f) in puntos.items():
        previo = vistos.get(n)
        if previo and previo.get("titulo") == titulo:
            desde = comun.desde_iso(previo.get("desde", "")) or ahora
        else:
            desde = f or ahora
        nuevos_vistos[n] = {"titulo": titulo, "desde": comun.iso(desde)}
        dias = (ahora - desde).total_seconds() / 86400
        if dias > DIAS_VIEJO:
            viejos.append((int(n), titulo, int(dias)))
    viejos.sort()
    firma = hashlib.sha1(",".join(f"{n}:{t}" for n, t, _ in viejos).encode("utf-8")).hexdigest()[:12] if viejos else ""
    avisos = []
    if firma != mem.get("firma", ""):
        if viejos:
            lista = "; ".join(f"{n}: {t} ({d} días)" for n, t, d in viejos[:5])
            avisos.append(f"Hay {len(viejos)} punto(s) esperando tu sí desde hace más de {DIAS_VIEJO} días: {lista}"
                          + (f" (y {len(viejos) - 5} más)" if len(viejos) > 5 else "") + ".")
        elif mem.get("firma"):
            avisos.append(f"Ya no queda ningún punto con más de {DIAS_VIEJO} días sin resolver.")
    util_negocio.guardar(NOMBRE, {"vistos": nuevos_vistos, "firma": firma}, ctx)
    return {"ok": True, "metrica": len(viejos),
            "detalle": f"{len(viejos)} de {len(puntos)} puntos llevan más de {DIAS_VIEJO} días", "avisos": avisos}
