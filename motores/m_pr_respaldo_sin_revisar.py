"""Motor: avisa de las PR de IA de respaldo que llevan más de 24 h abiertas sin revisar."""
import re

from motores import comun, util_t4

NOMBRE = "pr_respaldo_sin_revisar"
FUNCION = "Avisa de las PR abiertas hace más de 24 h hechas por una IA de respaldo (respaldo, gemini, cloudflare, ia-) sin revisar"
METRICA = "PR de IA de respaldo sin revisar tras 24 h"
CADA_HORAS = 6
HORAS = 24
PISTA = re.compile(r"respaldo|gemini|cloudflare|(?<![a-z0-9])ia-")


def run(ctx):
    ahora = comun.ahora()

    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/pulls?state=open&per_page=50")
        if c != 200 or not isinstance(d, list):
            return {"cargo": False}
        problemas = {}
        for p in d:
            if not isinstance(p, dict):
                continue
            creada = comun.desde_iso(p.get("created_at", ""))
            if creada is None or (ahora - creada).total_seconds() / 3600 <= HORAS:
                continue
            texto = ((p.get("head") or {}).get("ref") or "") + " " + (p.get("title") or "")
            if PISTA.search(texto.lower()):
                problemas[f"pr{p.get('number')}"] = (f"La PR #{p.get('number')} de la IA de respaldo «{str(p.get('title', ''))[:50]}» "
                                                    "espera tu revisión desde hace más de 24 h.")
        return {"cargo": True, "problemas": problemas}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx, con_yarvis=True), que="repos")
