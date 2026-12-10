"""Motor: avisa de las PR abiertas que tienen conflictos con la rama principal."""
from motores import comun, util_t6a

NOMBRE = "pr_con_conflicto"
FUNCION = "Revisa (20 por pasada, rotando) las PR abiertas de los repos y avisa de las que tienen conflictos (dirty)"
METRICA = "PR abiertas con conflictos"
CADA_HORAS = 12


def revisar(repo, pr):
    num = pr.get("number")
    c, d = comun.gh(f"/repos/{repo}/pulls/{num}")
    if c != 200 or not isinstance(d, dict):
        return None
    estado = d.get("mergeable_state")
    if estado == "dirty":
        return ("mal", f"La PR #{num} «{str(d.get('title') or pr.get('title') or '')[:50]}» tiene conflictos con la rama principal; conviene ponerla al día.")
    if estado in (None, "unknown"):  # GitHub todavía lo está calculando: ante la duda no se marca ni se da por arreglado
        return None
    return ("bien", "")


def run(ctx):
    return util_t6a.correr_prs(NOMBRE, ctx, revisar, "con conflicto")
