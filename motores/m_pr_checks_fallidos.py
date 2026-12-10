"""Motor: avisa de las PR abiertas cuyo último cambio tiene comprobaciones automáticas fallidas."""
from motores import comun, util_t6a

NOMBRE = "pr_checks_fallidos"
FUNCION = "Revisa (20 por pasada, rotando) las comprobaciones (check-runs) del último cambio de cada PR abierta y avisa de las fallidas"
METRICA = "PR abiertas con comprobaciones fallidas"
CADA_HORAS = 12


def revisar(repo, pr):
    sha = (pr.get("head") or {}).get("sha")
    if not sha:
        return None
    c, d = comun.gh(f"/repos/{repo}/commits/{sha}/check-runs")
    if c != 200 or not isinstance(d, dict) or not isinstance(d.get("check_runs"), list):
        return None
    runs = [r for r in d["check_runs"] if isinstance(r, dict)]
    falladas = [str(r.get("name") or "comprobación") for r in runs if r.get("conclusion") == "failure"]
    if falladas:
        quien = ", ".join(dict.fromkeys(falladas[:3]))
        return ("mal", f"La PR #{pr.get('number')} «{str(pr.get('title') or '')[:50]}» tiene comprobaciones fallidas ({quien}); conviene mirarlas.")
    if any(r.get("status") not in (None, "completed") for r in runs):  # alguna sigue corriendo: aún no se sabe
        return None
    return ("bien", "")


def run(ctx):
    return util_t6a.correr_prs(NOMBRE, ctx, revisar, "con comprobaciones fallidas")
