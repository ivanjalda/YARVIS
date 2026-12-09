"""Motor: colas de publicación en redes de cada negocio."""
import datetime as _dt

from motores import comun, util_negocio as u

NOMBRE = "publicaciones_redes"
FUNCION = "Mira las colas de publicación de cada repo: salidas en 24 h, vetadas y en espera; avisa si una cola lleva 3 días sin publicar"
METRICA = "publicaciones salidas en 24 h"
CADA_HORAS = 6

PATRONES = ["data/cola_redes.json", "data/cola*.json", "data/publicaciones*.json", "kit/*cola*.json"]
HECHAS = ("publicado", "publicada", "published", "posted", "enviado", "enviada", "sent", "done")
VETADAS = ("vetado", "vetada", "vetoed", "no_publicar", "cancelado", "cancelada", "blocked", "rechazado", "rechazada")
CAMPOS_FECHA = ("publicado_en", "published_at", "fecha_publicacion", "posted_at", "fecha", "ts")
DIAS_SIN_PUBLICAR = 3


def clasificar(item):
    if not isinstance(item, dict):
        return "espera", None
    est = str(item.get("estado", item.get("status", ""))).strip().lower()
    fecha = None
    for k in CAMPOS_FECHA:
        fecha = u.parse_fecha(item.get(k))
        if fecha:
            break
    if item.get("vetado") is True or est in VETADAS:
        return "vetada", fecha
    if item.get("publicado") is True or est in HECHAS:
        return "hecha", fecha
    return "espera", fecha


def run(ctx):
    previo = u.memoria(NOMBRE)
    antes = dict((previo or {}).get("repos", {}))
    ahora = comun.ahora()
    limite = ahora - _dt.timedelta(hours=24)
    nuevo, avisos, errores, repos_ok = {}, [], [], 0
    h24 = vet = esp = 0
    for n in u.repos():
        repo = n["repo"]
        rutas = u.arbol(repo)
        if rutas is None:
            errores.append(u.corto(repo))
            if repo in antes:
                nuevo[repo] = antes[repo]
            continue
        repos_ok += 1
        total, ultima = 0, None
        r24 = rv = re = 0
        for ruta in u.filtrar(rutas, PATRONES):
            items = u.lista_de(u.json_repo(repo, ruta))
            for it in items:
                total += 1
                cl, f = clasificar(it)
                if cl == "hecha":
                    if f and (ultima is None or f > ultima):
                        ultima = f
                    if f and f >= limite:
                        r24 += 1
                elif cl == "vetada":
                    rv += 1
                else:
                    re += 1
        if total == 0:
            continue  # sin cola en este negocio
        h24, vet, esp = h24 + r24, vet + rv, esp + re
        ant = antes.get(repo, {})
        ult_iso = comun.iso(ultima) if ultima else ant.get("ultima_pub", "")
        ult_prev = u.parse_fecha(ant.get("ultima_pub", ""))
        if ultima is None and ult_prev:
            ultima = ult_prev
        visto = ant.get("primera_vista") or comun.iso(ahora)
        ref = ultima or u.parse_fecha(visto)
        parado = (ahora - ref) >= _dt.timedelta(days=DIAS_SIN_PUBLICAR)
        if parado and not ant.get("avisado"):
            avisos.append(f"{u.corto(repo)}: la cola de publicaciones lleva {DIAS_SIN_PUBLICAR} días o más sin publicar (esperando {re})")
        nuevo[repo] = {"ultima_pub": ult_iso, "primera_vista": visto, "avisado": parado,
                       "h24": r24, "vetadas": rv, "espera": re}
    fallo = u.sin_red(repos_ok)
    if fallo:
        return fallo
    u.guardar(NOMBRE, {"repos": nuevo}, ctx)
    det = f"{h24} publicadas en 24 h, {vet} vetadas, {esp} en espera, en {len(nuevo)} negocios con cola"
    if errores:
        det += f"; sin acceso a {len(errores)} repos"
    return {"ok": True, "metrica": h24, "detalle": det, "avisos": avisos[:8]}
