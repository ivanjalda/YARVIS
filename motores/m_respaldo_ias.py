"""Motor: mira el último turno de respaldo.yml y qué IA gratis respondió (y cuáles no)."""
import re

from motores import comun, util_negocio, util_t3

NOMBRE = "respaldo_ias"
FUNCION = "Mira el último turno de respaldo.yml: qué IA respondió y cuáles no (llave o modelo) en su cadena"
METRICA = "IAs de respaldo que no respondieron en el último turno"
CADA_HORAS = 6
HORAS_SIN_EXITO = 4
ORDEN = [("gemini", "Gemini"), ("cloudflare", "Cloudflare Workers AI"), ("groq", "Groq"),
         ("openrouter", "OpenRouter"), ("mistral", "Mistral")]
HECHA_POR = re.compile(r"Hecha por:\s*IA de respaldo\s*\*\*([^*]+)\*\*")
MOTIVO = re.compile(r" \([^)]*\)")
ANTES = re.compile(r"Antes no respondieron:\s*([^\n]+)")
CODIGOS = {"401": "llave no válida", "403": "llave sin permiso", "429": "cupo gratis agotado",
           "404": "modelo retirado", "400": "modelo retirado", "0": "sin conexión"}


def _ultima_propuesta(repo):
    """(ruta, texto) de la propuesta más reciente de noche/propuestas, o (None, None)."""
    c, dias = comun.gh(f"/repos/{repo}/contents/noche/propuestas")
    if c != 200 or not isinstance(dias, list):
        return None, None
    carpetas = sorted(d["name"] for d in dias if isinstance(d, dict) and d.get("type") == "dir")
    for carpeta in reversed(carpetas[-3:]):
        c, archivos = comun.gh(f"/repos/{repo}/contents/noche/propuestas/{carpeta}")
        if c != 200 or not isinstance(archivos, list):
            continue
        nombres = sorted(a["name"] for a in archivos if isinstance(a, dict) and a.get("name", "").endswith(".md"))
        if nombres:
            ruta = f"noche/propuestas/{carpeta}/{nombres[-1]}"
            return ruta, comun.raw(repo, ruta)
    return None, None


def run(ctx):
    repo = ctx.get("repo") or "ivanjalda/YARVIS"
    c, d = comun.gh(f"/repos/{repo}/actions/workflows/respaldo.yml/runs?per_page=5")
    runs = d.get("workflow_runs") if (c == 200 and isinstance(d, dict)) else None
    ruta, texto = _ultima_propuesta(repo)
    if runs is None and not texto:
        return {"ok": False, "metrica": 0, "detalle": "No pude leer ni el turno de respaldo ni sus propuestas (sin conexión); no cambio nada", "avisos": []}
    ahora = comun.ahora()
    problemas, partes = {}, []
    if runs:
        ultimo = runs[0]
        if ultimo.get("status") == "completed" and ultimo.get("conclusion") not in ("success", "skipped", "cancelled"):
            problemas["respaldo|turno"] = f"El último turno de respaldo terminó con «{ultimo.get('conclusion')}»."
        exitos = [util_negocio.parse_fecha(r.get("updated_at") or r.get("created_at")) for r in runs if r.get("conclusion") == "success"]
        exitos = [e for e in exitos if e]
        if not exitos:
            problemas["respaldo|sin_exito"] = "Ninguno de los últimos turnos de respaldo terminó bien."
        elif (ahora - max(exitos)).total_seconds() > HORAS_SIN_EXITO * 3600:
            problemas["respaldo|parado"] = f"Hace más de {HORAS_SIN_EXITO} h que ningún turno de respaldo termina bien."
        partes.append(f"último turno: {ultimo.get('conclusion') or ultimo.get('status')}")
    fallaron = []
    if texto:
        m = HECHA_POR.search(texto)
        if m:
            quien = m.group(1).strip()
            idx = next((i for i, (k, _) in enumerate(ORDEN) if k in quien.lower()), None)
            partes.append("respondió " + quien.split("/")[0].strip())
            antes = ANTES.search(texto)
            if antes:  # el turno apunta qué IA probó antes y con qué código: es lo exacto
                fallaron, motivos = [], {}
                for trozo in antes.group(1).split(";"):
                    k = next((k for k, _ in ORDEN if k in trozo.lower()), None)
                    if idx is not None and k == ORDEN[idx][0]:
                        continue  # la que al final respondió solo cambió de modelo: no es un fallo
                    cod = re.search(r":\s*(\d{1,3})\b", trozo)
                    if k and (k, dict(ORDEN)[k]) not in fallaron:
                        fallaron.append((k, dict(ORDEN)[k]))
                    if k and cod and k not in motivos:
                        motivos[k] = CODIGOS.get(cod.group(1), "error " + cod.group(1))
                for k, n in fallaron:
                    porque = f" ({motivos[k]})" if k in motivos else ""
                    problemas[f"respaldo|{k}"] = f"{n} no respondió en el último turno{porque}."
            else:
                if idx:
                    fallaron = ORDEN[:idx]
                for k, n in fallaron:
                    problemas[f"respaldo|{k}"] = f"{n} no respondió en el último turno (revisa su llave o el modelo)."
    if fallaron:
        partes.append("no respondieron: " + ", ".join(n + "".join(MOTIVO.findall(problemas.get(f"respaldo|{k}", ""))[:1]) for k, n in fallaron))
    nuevas, arregladas, prev = util_t3.cambios(NOMBRE, problemas, (), ctx.get("seco", False))
    avisos = []
    if nuevas:
        avisos.append("IAs de respaldo: " + " ".join(problemas[k] for k in nuevas))
    if arregladas:
        avisos.append("IAs de respaldo: arreglado, antes: " + " ".join((prev.get(k) or k.split("|", 1)[-1]) for k in arregladas))
    return {"ok": True, "metrica": len(fallaron), "detalle": "; ".join(partes) or "sin datos del turno", "avisos": avisos}
