"""Motor: avisa de los secretos que usan los procesos automáticos y no están guardados en el repo (solo nombres)."""
import re

from motores import comun, util_t4, util_t6b

NOMBRE = "secretos_faltantes"
FUNCION = "Compara los secretos que usan los procesos de cada repo con los guardados en GitHub (solo nombres, nunca valores)"
METRICA = "secretos usados que no están guardados"
CADA_HORAS = 24


def _no_aplica(texto):
    """Procesos reutilizables o con entornos: sus secretos pueden vivir en otro sitio; no se opina."""
    t = util_t6b.sin_comentarios(texto)
    return bool(re.search(r"\bworkflow_call\b|(?m:^\s*environment\s*:)", t))


def run(ctx):
    def comprobar(n):
        repo = n["repo"]
        cargo, wfs = util_t6b.workflows(repo)
        if not cargo:
            return {"cargo": False}
        usados = {}
        for arch, texto in wfs.items():
            if _no_aplica(texto):
                continue
            for nom in util_t6b.secretos_usados(texto):
                usados.setdefault(nom, []).append(arch)
        if not usados:
            return {"cargo": True, "problemas": {}}
        c, d = comun.gh(f"/repos/{repo}/actions/secrets")
        if c in (403, 404):
            return {"sin_permiso": True}
        if c != 200 or not isinstance(d, dict) or not isinstance(d.get("secrets"), list):
            return {"cargo": False}
        if int(d.get("total_count") or 0) > len(d["secrets"]):
            return {"cargo": False}  # lista incompleta: mejor no opinar
        existen = {str(s.get("name", "")).upper() for s in d["secrets"] if isinstance(s, dict)}
        problemas = {}
        for nom in sorted(set(usados) - existen):
            problemas["falta:" + nom] = (f"Falta guardar el secreto {nom} (lo usa {usados[nom][0]}); "
                                         "hasta entonces ese proceso puede fallar.")
        return {"cargo": True, "problemas": problemas}

    return util_t6b.correr(NOMBRE, comprobar, ctx)
