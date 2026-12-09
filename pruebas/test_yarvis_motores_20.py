"""Pruebas sin red de los 20 motores de yarvis_motores (GitHub simulado, archivos en una carpeta temporal)."""
import base64
import datetime as dt
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from yarvis_motores import comun, ejecutar  # noqa: E402

FALLOS = 0


def comprobar(cond, texto):
    global FALLOS
    print(("ok   " if cond else "FALLA"), texto)
    if not cond:
        FALLOS += 1


def hace(h):
    return (comun.ahora() - dt.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_(wid, name, concl, h, dur=60, branch="main", event="schedule"):
    ini = comun.ahora() - dt.timedelta(hours=h)
    fin = ini + dt.timedelta(seconds=dur)
    f = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"workflow_id": wid, "name": name, "conclusion": concl, "status": "completed", "head_branch": branch,
            "event": event, "created_at": f(ini), "run_started_at": f(ini), "updated_at": f(fin), "html_url": "http://x"}


def b64(obj):
    t = obj if isinstance(obj, str) else json.dumps(obj)
    return {"content": base64.b64encode(t.encode()).decode()}


def falso_gh(ruta):
    repo = ruta.split("/")[3] if ruta.startswith("/repos/") else ""
    if "/actions/runs" in ruta:
        if repo == "dazmond-store":
            runs = [run_(1, "Tienda", "failure", i + 1) for i in range(4)] + [run_(1, "Tienda", "success", 9)]
            runs += [run_(2, "Lento", "success", 1, dur=600), run_(2, "Lento", "success", 2, dur=600), run_(2, "Lento", "success", 3, dur=600)]
            runs += [run_(2, "Lento", "success", 4 + i, dur=60) for i in range(6)]
        else:
            runs = [run_(1, "Motor", "success", 1), run_(1, "Motor", "failure", 2)]
        runs.append(run_(9, "PR", "failure", 1, branch="rama", event="pull_request"))
        return 200, {"workflow_runs": runs}
    if "/pulls" in ruta:
        return 200, [{"number": 3, "title": "PR vieja", "created_at": hace(100), "draft": False}] if repo == "dazmond-store" else []
    if "/issues" in ruta:
        return 200, [{"number": 5, "title": "Issue", "created_at": hace(5), "labels": []},
                     {"number": 6, "title": "Es una PR", "pull_request": {}, "created_at": hace(5), "labels": []}] if repo == "LotoLab" else []
    if "/commits" in ruta:
        return 200, [] if repo == "Visados" else [{"commit": {"author": {"date": hace(3), "name": "yarvis-bot"}}, "author": {"login": "x[bot]"}}]
    if "/git/trees/" in ruta:
        return 200, {"tree": [{"path": "index.html", "type": "blob", "sha": "aaa"}, {"path": "en/a.html", "type": "blob", "sha": "b"},
                              {"path": ".github/workflows/m.yml", "type": "blob", "sha": "w1"}]}
    if "yarvis/estado.json" in ruta:
        return 200, b64({"actualizado": hace(100 if repo == "dazmond-store" else 2), "avisos": ["Mismo aviso 5", "Mismo aviso 6", "Mismo aviso 7"]})
    if "yarvis/negocio.json" in ruta:
        return 200, b64({"x": {"publicar_redes": "pedir_permiso" if repo == "LotoLab" else "auto_con_veto"}})
    if "yarvis/ordenes.json" in ruta:
        return 200, b64({"ordenes": [{"id": "a", "estado": "pendiente"}, {"id": "b", "estado": "hecha"}]}) if repo == "dazmond-store" else (404, {})
    if "yarvis/resultados.json" in ruta:
        return 404, {}
    if ".github/workflows/m.yml" in ruta:
        return 200, b64("env:\n  A: ${{ secrets.TELEGRAM_BOT_TOKEN }}\n  B: ${{ secrets.GITHUB_TOKEN }}\n  C: ${{ secrets.OTRA_CLAVE }}")
    if "index.html" in ruta:
        return 200, b64('<html lang="es"><link rel="alternate" hreflang="en" href="x">')
    return 404, {}


def preparar(raiz):
    os.makedirs(os.path.join(raiz, "noche/kits"))
    os.makedirs(os.path.join(raiz, "noche/propuestas/2026-12-07"))
    os.makedirs(os.path.join(raiz, "respaldo"))
    plan = ("## Cola\n| # | Negocio | Repositorio | Estado |\n|---|---|---|---|\n"
            "| 1 | DAZMOND | dazmond-store | hecho |\n| 2 | LotoPulse | LotoLab | en curso (turno) |\n"
            "| 3 | Todo | varios | pendiente |\n\n## Registro de la noche\n"
            "- 06:35 (09/12) · DAZMOND · algo\n- 05:10 · LotoPulse · otra\n- 09/12 07:30 · Study Analytic · otra\n")
    open(os.path.join(raiz, "noche/plan.md"), "w", encoding="utf-8").write(plan)
    open(os.path.join(raiz, "noche/autorizaciones.md"), "w", encoding="utf-8").write(
        "# A\n## 1. Cobrar\n1. **DAZMOND** · poner TELEGRAM_BOT_TOKEN\n2. **Valmont** · algo\n- También Promozia algo\n")
    open(os.path.join(raiz, "noche/kits/dazmond.md"), "w", encoding="utf-8").write("Instagram TikTok Pinterest Reddit Amazon")
    open(os.path.join(raiz, "noche/propuestas/2026-12-07/0515-lotopulse-revision.md"), "w").write("x")
    json.dump({"pendientes": [{"fecha": "2026-12-07", "ruta": "noche/propuestas/2026-12-07/0515-lotopulse-revision.md"}]},
              open(os.path.join(raiz, "respaldo/pendiente_revision.json"), "w"))


def main():
    with tempfile.TemporaryDirectory() as raiz:
        preparar(raiz)
        ctx = comun.Contexto(raiz=raiz, gh=falso_gh)
        ejecutar.cargar_memoria(ctx)
        ctx.precargar([r for _, r, _ in comun.NEGOCIOS])
        codigo = ejecutar.main([], ctx=ctx)
        r = ctx.resultados
        comprobar(codigo == 0 and len(r) == 20 and all(v["ok"] for v in r.values()), "los 20 motores terminan bien")
        comprobar(sorted(v["numero"] for v in r.values()) == list(range(1, 21)), "numerados del 1 al 20 sin repetir")
        comprobar(r["salud_negocios"]["metrica"] == 1, "salud: solo DAZMOND falla (los fallos de PR no cuentan)")
        comprobar(r["directores"]["metrica"] == 1, "directores: DAZMOND obsoleto")
        comprobar(r["ordenes"]["metrica"] == 1, "ordenes: 1 sin respuesta")
        comprobar(r["cola"]["datos"]["cuentas"].get("pendiente") == 1 and r["cola"]["datos"]["cuentas"].get("en_curso") == 1, "cola clasifica estados")
        comprobar("LotoPulse" in comun.reconocer("LotoPulse y otro") and r["cola_por_negocio"]["datos"]["por_negocio"]["LotoPulse"]["abiertos"] >= 1, "cola por negocio")
        comprobar(r["autorizaciones"]["metrica"] == 2, "autorizaciones numeradas")
        comprobar(r["propuestas_respaldo"]["metrica"] == 1, "propuestas pendientes")
        comprobar(r["registro_actividad"]["metrica"] == 3, "registro: 3 líneas")
        comprobar(r["fallos_repetidos"]["metrica"] == 1, "fallos repetidos: 4 seguidos en DAZMOND")
        comprobar(r["duracion_workflows"]["metrica"] == 1, "duración: «Lento» se alarga")
        comprobar(r["commits_negocio"]["datos"]["por_negocio"]["VisaGlobo"]["commits_7d"] == 0, "commits: VisaGlobo sin cambios")
        comprobar(r["pr_abiertas"]["metrica"] == 1, "PR abierta vieja")
        comprobar(r["issues"]["metrica"] == 1, "issues no cuenta pull requests")
        comprobar(r["telegram_ruido"]["metrica"] >= 1, "ruido: aviso repetido detectado")
        comprobar(r["secretos_faltantes"]["datos"]["por_negocio"]["DAZMOND"]["constan_como_pendientes"] == ["TELEGRAM_BOT_TOKEN"], "secretos: solo nombres y sin GITHUB_TOKEN")
        comprobar("OTRA_CLAVE" in r["secretos_faltantes"]["datos"]["por_negocio"]["DAZMOND"]["usados"], "secretos: lista los usados")
        comprobar(r["kits"]["datos"]["por_negocio"]["DAZMOND"]["plataformas"] != [] and "Valmont" in r["kits"]["datos"]["sin_kit"], "kits")
        comprobar(r["publicar_redes"]["metrica"] == 1, "publicar_redes: LotoPulse distinto")
        comprobar(r["idiomas_webs"]["metrica"] == 0, "idiomas: carpeta en/ y hreflang")
        comprobar(r["aprendizaje"]["datos"]["prioridades"][0]["negocio"] == "DAZMOND", "aprendizaje: DAZMOND primero")
        informe = open(os.path.join(raiz, "yarvis_motores/estado/INFORME.md"), encoding="utf-8").read()
        comprobar("DAZMOND" in informe and "Informe de YARVIS" in informe, "informe escrito")
        av = json.load(open(os.path.join(raiz, "yarvis_motores/estado/avisos.json"), encoding="utf-8"))
        comprobar(av["avisos"] and all(a["nuevo"] for a in av["avisos"]), "avisos nuevos la primera vez")
        # segunda vuelta: aprende y no repite avisos
        ctx2 = comun.Contexto(raiz=raiz, gh=falso_gh)
        ejecutar.cargar_memoria(ctx2)
        ctx2.precargar([r_ for _, r_, _ in comun.NEGOCIOS])
        ejecutar.main([], ctx=ctx2)
        av2 = json.load(open(os.path.join(raiz, "yarvis_motores/estado/avisos.json"), encoding="utf-8"))
        comprobar(av2["avisos"] and not any(a["nuevo"] for a in av2["avisos"]), "segunda vuelta: ningún aviso repetido como nuevo")
        mem = json.load(open(os.path.join(raiz, "yarvis_motores/memoria/cola.json"), encoding="utf-8"))
        comprobar(len(mem["historial"]) == 2, "memoria guarda el historial de vueltas")
        todo = json.dumps(av) + informe
        comprobar("@" not in todo and "gmail" not in todo.lower(), "sin datos personales en la salida")
    print("FALLOS:", FALLOS)
    return 1 if FALLOS else 0


if __name__ == "__main__":
    sys.exit(main())
