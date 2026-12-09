"""Motor 16: noche/kits/ — qué negocio tiene kit y qué plataformas prepara."""
from yarvis_motores import comun

NUMERO = 16
NOMBRE = "kits"
FUNCION = "Dice qué negocios tienen kit de empresa en noche/kits y qué plataformas prepara cada uno"
PLATAFORMAS = ["Instagram", "Facebook", "TikTok", "YouTube", "Pinterest", "X", "LinkedIn", "Telegram", "Reddit", "Quora",
               "Threads", "Amazon", "Walmart", "Target", "eBay", "Etsy", "Bing", "Search Console", "Hotmart", "Udemy",
               "Gumroad", "Payhip", "Product Hunt", "Medium", "Substack", "Merchant"]


def run(ctx):
    archivos = [a for a in ctx.listar("noche/kits") if a.endswith(".md")]
    if not archivos:
        return {"ok": False, "metrica": 0, "resumen": "No encontré noche/kits", "datos": {}, "avisos": []}
    por_neg = {n: {"archivos": [], "plataformas": set()} for n in comun.NOMBRES}
    for a in archivos:
        t = ctx.local(a) or ""
        base = a.split("/")[-1].replace(".md", "")
        dueños = comun.reconocer(base + " " + a.split("/")[2]) or comun.reconocer(t[:80])
        plats = {p for p in PLATAFORMAS if p.lower() in t.lower()}
        for n in dueños:
            por_neg[n]["archivos"].append(a.replace("noche/kits/", ""))
            por_neg[n]["plataformas"] |= plats
    sin_kit = [n for n, v in por_neg.items() if not v["archivos"]]
    out = {n: {"archivos": v["archivos"], "plataformas": sorted(v["plataformas"])} for n, v in por_neg.items()}
    poco = [n for n, v in out.items() if v["archivos"] and len(v["plataformas"]) < 4]
    return {"ok": True, "metrica": len(sin_kit),
            "resumen": f"{16 - len(sin_kit)} de 16 negocios con kit; {len(sin_kit)} sin kit; {len(poco)} con menos de 4 plataformas preparadas",
            "datos": {"por_negocio": out, "sin_kit": sin_kit, "pocas_plataformas": poco},
            "avisos": [], "riesgo": {n: 2 for n in sin_kit}, "aprendido": {}}
