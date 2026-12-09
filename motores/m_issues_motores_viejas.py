"""Motor: avisa de las issues abiertas por motores que llevan más de 7 días sin cerrarse."""
from motores import comun, util_negocio, util_t4

NOMBRE = "issues_motores_viejas"
FUNCION = "Busca issues abiertas por motores (bots) con más de 7 días y avisa de las nuevas"
METRICA = "issues de motores con más de 7 días"
CADA_HORAS = 24
DIAS = 7


def _de_motor(i):
    us = i.get("user") or {}
    return us.get("type") == "Bot" or str(us.get("login", "")).endswith("[bot]")


def run(ctx):
    ahora = comun.ahora()

    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/issues?state=open&per_page=100")
        if c != 200 or not isinstance(d, list):
            return {"cargo": False}
        problemas = {}
        for i in d:
            if not isinstance(i, dict) or i.get("pull_request") or not _de_motor(i):
                continue
            f = util_negocio.parse_fecha(i.get("created_at"))
            if f is None:
                continue
            dias = (ahora - f).days
            if dias > DIAS:
                problemas[f"issue#{i.get('number')}"] = f"La issue #{i.get('number')} «{str(i.get('title', ''))[:50]}» lleva {dias} días abierta."
        return {"cargo": True, "problemas": problemas}

    return util_t4.correr_repos(NOMBRE, comprobar, ctx, util_t4.lista_repos(ctx, True), que="repos")
