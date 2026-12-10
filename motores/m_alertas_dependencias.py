"""Motor: cuenta las alertas de seguridad altas o críticas abiertas en las librerías de cada repo (Dependabot)."""
from motores import comun, util_t6b

NOMBRE = "alertas_dependencias"
FUNCION = "Mira las alertas de seguridad de librerías (Dependabot) de cada repo y avisa de las altas o críticas abiertas"
METRICA = "alertas altas o críticas abiertas"
CADA_HORAS = 24


def _severidad(a):
    sa = a.get("security_advisory") if isinstance(a.get("security_advisory"), dict) else {}
    sv = a.get("security_vulnerability") if isinstance(a.get("security_vulnerability"), dict) else {}
    return str(sa.get("severity") or sv.get("severity") or "").lower()


def run(ctx):
    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/dependabot/alerts?state=open")
        if c in (403, 404):
            return {"sin_permiso": True}  # sin permiso o alertas desactivadas: no es un fallo
        if c != 200 or not isinstance(d, list):
            return {"cargo": False}
        altas = sum(1 for a in d if isinstance(a, dict) and _severidad(a) in ("high", "critical"))
        if not altas:
            return {"cargo": True, "problemas": {}, "cuenta": 0}
        return {"cargo": True, "cuenta": altas, "problemas": {
            "altas": f"Tiene {altas} alertas de seguridad altas o críticas abiertas en sus librerías; conviene actualizarlas."}}

    return util_t6b.correr(NOMBRE, comprobar, ctx, que="repos", suma=True)
