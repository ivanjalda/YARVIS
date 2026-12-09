"""Motor 6: recuento y antigüedad de lo que espera al dueño (noche/autorizaciones.md)."""
import hashlib
import re
from yarvis_motores import comun

NUMERO = 6
NOMBRE = "autorizaciones"
FUNCION = "Cuenta lo que espera el sí del dueño por apartado y mide cuánto lleva esperando cada cosa"


def partes(txt):
    """[(apartado, numero|None, texto)] de cada línea numerada o con guion dentro de un apartado."""
    apartado, res = "inicio", []
    for l in (txt or "").splitlines():
        if l.startswith("## "):
            apartado = l[3:].strip()[:60]
            continue
        m = re.match(r"^\s*(\d+)\.\s+(.*)", l)
        if m:
            res.append((apartado, int(m.group(1)), m.group(2)))
        elif re.match(r"^\s*-\s+\S", l) and apartado != "inicio":
            res.append((apartado, None, l.strip()[2:]))
    return res


def run(ctx):
    txt = ctx.local("noche/autorizaciones.md")
    if not txt:
        return {"ok": False, "metrica": 0, "resumen": "No encontré noche/autorizaciones.md", "datos": {}, "avisos": []}
    mem = ctx.memoria(NOMBRE)
    vistas = dict(mem.get("primera_vez", {}))
    items = partes(txt)
    numeradas = [i for i in items if i[1] is not None]
    por_apartado, por_negocio, edades = {}, {}, []
    actuales = {}
    for ap, num, t in items:
        clave = hashlib.sha1(comun.sin_acentos(t.lower())[:160].encode()).hexdigest()[:12]
        actuales[clave] = vistas.get(clave) or comun.iso()
        edades.append(comun.horas_desde(actuales[clave]) or 0)
        por_apartado[ap] = por_apartado.get(ap, 0) + 1
        for n in comun.reconocer(t, 140):
            por_negocio[n] = por_negocio.get(n, 0) + 1
    maxima = max(edades) if edades else 0
    nuevas = sum(1 for k in actuales if k not in vistas)
    avisos = []
    clave_av = f"autorizaciones_esperan:{len(numeradas)//5*5}"
    if numeradas:
        avisos.append((clave_av, f"Esperan tu sí {len(numeradas)} autorizaciones (la lista está en noche/autorizaciones.md)." + (f" La más antigua lleva {comun.dias_texto(maxima)} esperando." if maxima >= 24 else "")))
    riesgo = {n: min(3, v // 4) for n, v in por_negocio.items() if v >= 4}
    return {"ok": True, "metrica": len(numeradas),
            "resumen": f"{len(numeradas)} autorizaciones numeradas y {len(items) - len(numeradas)} líneas «También»; {nuevas} nuevas desde la última vuelta",
            "datos": {"por_apartado": por_apartado, "por_negocio": por_negocio, "mas_antigua_horas": round(maxima, 1)},
            "avisos": avisos, "riesgo": riesgo, "aprendido": {"primera_vez": actuales}}
