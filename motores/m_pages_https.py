"""Motor: avisa de las webs de GitHub Pages con dominio propio que no obligan a usar HTTPS."""
from motores import comun, util_t6b

NOMBRE = "pages_https"
FUNCION = "Mira las webs de GitHub Pages con dominio propio y avisa si no obligan a usar HTTPS (autorización 88)"
METRICA = "webs con dominio propio sin HTTPS obligatorio"
CADA_HORAS = 24


def run(ctx):
    def comprobar(n):
        c, d = comun.gh(f"/repos/{n['repo']}/pages")
        if c == 404:
            ok, _ = util_t6b.repo_ok(n["repo"])
            return {"cargo": True, "problemas": {}} if ok else {"sin_permiso": True}  # 404 = sin Pages
        if c == 403:
            return {"sin_permiso": True}
        if c != 200 or not isinstance(d, dict):
            return {"cargo": False}
        dominio = d.get("cname")
        if not isinstance(dominio, str) or not dominio.strip() or d.get("https_enforced") is not False:
            return {"cargo": True, "problemas": {}}
        cert = d.get("https_certificate")
        estado = str(cert.get("state", "")).lower() if isinstance(cert, dict) else ""
        if estado and estado != "approved":
            return {"cargo": True, "problemas": {}}  # el certificado aún se está preparando: no se marca
        return {"cargo": True, "problemas": {
            "https": f"La web {dominio.strip()} aún no obliga a usar HTTPS; activarlo en Pages es la autorización 88 y necesita tu sí."}}

    return util_t6b.correr(NOMBRE, comprobar, ctx)
