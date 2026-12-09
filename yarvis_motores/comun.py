"""Herramientas comunes de yarvis_motores (solo librería estándar).

Cada motor es un archivo mNN_nombre.py con:
    NOMBRE, FUNCION, NUMERO
    def run(ctx) -> {"ok": bool, "metrica": numero, "resumen": "texto corto",
                     "datos": {...}, "avisos": [(clave, texto)], "riesgo": {negocio: puntos},
                     "aprendido": {...}}   # lo que el motor quiere recordar para la próxima vez
Reglas: el repositorio es PÚBLICO (nada personal ni de clientes), solo lectura en otros repos,
sin Telegram (los avisos van a estado/avisos.json y el coordinador los envía), sin pagos.
"""
import base64
import datetime as dt
import json
import os
import re
import threading
import time
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA = os.path.join(RAIZ, "yarvis_motores")
UA = "yarvis-motores-control"
DUENO = "ivanjalda"

# 16 negocios de Community16 LLC: nombre, repositorio, alias para reconocerlos en textos.
NEGOCIOS = [
    ("DAZMOND", "dazmond-store", ["dazmond"]),
    ("DAZ Premium Fit", "dazpremiumfit-store", ["daz premium fit", "dazpremiumfit", "dpf"]),
    ("DAZ Performance", "DAZ-Premium-Fit-Performance", ["daz performance", "dazperformance"]),
    ("Valmont", "Vamont-Academy", ["valmont", "vamont"]),
    ("Nexus Terminal", "nexus-terminal", ["nexus terminal", "nexus-terminal", "nexus-market-scanner", "nexus"]),
    ("Equity Intrinsic", "equity-intelligence", ["equity intrinsic", "equity-intelligence", "equity"]),
    ("RealTribu", "Quedarpara.com", ["realtribu", "quedarpara"]),
    ("SportEVLab", "sports-edge", ["sportevlab", "sports-edge", "sports edge"]),
    ("SingVoz", "Talento-Vocal", ["singvoz", "talento-vocal", "talento vocal"]),
    ("Study Analytic", "EXAM-ANALITICS", ["study analytic", "exam-analitics", "studyanalytic"]),
    ("Promozia", "Rastreador-de-Precios", ["promozia", "rastreador-de-precios"]),
    ("NichoPro", "Negocios-An-lisis-y-Predicci-n", ["nichopro", "negocios-an-lisis"]),
    ("LinguaTurbo", "Aprende-Idiomas", ["linguaturbo", "aprende-idiomas"]),
    ("VisaGlobo", "Visados", ["visaglobo", "visados"]),
    ("LotoPulse", "LotoLab", ["lotopulse", "lotolab"]),
    ("Aurora Alma", "Psicologo-NO-TE-QUITES-LA-VIDA", ["aurora alma", "psicologo-no-te-quites"]),
]
NOMBRES = [n[0] for n in NEGOCIOS]


def repo_de(nombre):
    for n, r, _ in NEGOCIOS:
        if n == nombre:
            return r
    return None


def negocio_de_repo(repo):
    for n, r, _ in NEGOCIOS:
        if r.lower() == repo.lower():
            return n
    return repo


def reconocer(texto, ancho=None):
    """Lista de negocios nombrados en un texto (por alias)."""
    t = (texto if ancho is None else texto[:ancho]).lower()
    res = []
    for n, r, alias in NEGOCIOS:
        if any(a in t for a in alias):
            res.append(n)
    return res


def ahora():
    return dt.datetime.now(dt.timezone.utc)


def iso(d=None):
    return (d or ahora()).strftime("%Y-%m-%dT%H:%M:%SZ")


def desde_iso(t):
    if not t or not isinstance(t, str):
        return None
    t = t.strip().replace("+00:00", "Z")
    for f in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%S"):
        try:
            return dt.datetime.strptime(t, f).replace(tzinfo=dt.timezone.utc)
        except ValueError:
            pass
    return None


def horas_desde(t, ref=None):
    d = desde_iso(t) if isinstance(t, str) else t
    if not d:
        return None
    return ((ref or ahora()) - d).total_seconds() / 3600.0


def leer_json(ruta, defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def guardar_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1, sort_keys=True)
    os.replace(tmp, ruta)


def mediana(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2.0


def sin_acentos(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def _http(url, cab, espera=25):
    h = {"User-Agent": UA}
    h.update(cab or {})
    req = urllib.request.Request(url, headers=h)
    for intento in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=espera) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode("utf-8", "replace") if e.fp else ""
            if e.code >= 500 and intento == 1:
                time.sleep(1.5)
                continue
            return e.code, cuerpo
        except Exception as e:  # red caída, tiempo agotado
            if intento == 1:
                time.sleep(1.5)
                continue
            return 0, str(e)
    return 0, ""


def gh_real(ruta):
    """GET a la API de GitHub (solo lectura). Devuelve (codigo, json)."""
    cab = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    tok = os.environ.get("GH_TOKEN", "").strip() or os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        cab["Authorization"] = "Bearer " + tok
    c, t = _http("https://api.github.com" + ruta, cab)
    try:
        return c, json.loads(t)
    except Exception:
        return c, t


class Contexto:
    """Lo que ven todos los motores: lecturas con caché (una consulta a GitHub una sola vez por vuelta)."""

    def __init__(self, raiz=None, gh=None, seco=True):
        self.raiz = raiz or RAIZ
        self.carpeta = os.path.join(self.raiz, "yarvis_motores")
        self._gh = gh or gh_real
        self.seco = seco
        self.cache = {}
        self.llamadas = 0
        self.errores_gh = 0
        self.resultados = {}  # nombre_motor -> resultado de esta vuelta
        self.previo = {}      # nombre_motor -> memoria cargada
        self._cerrojo = threading.Lock()

    # ---------- GitHub ----------
    def gh(self, ruta):
        with self._cerrojo:
            if ruta in self.cache:
                return self.cache[ruta]
        c, d = self._gh(ruta)
        with self._cerrojo:
            self.llamadas += 1
            if c != 200:
                self.errores_gh += 1
            self.cache[ruta] = (c, d)
        return c, d

    def _lista(self, ruta):
        c, d = self.gh(ruta)
        return d if c == 200 and isinstance(d, list) else None

    def runs(self, repo):
        c, d = self.gh(f"/repos/{DUENO}/{repo}/actions/runs?per_page=100")
        if c == 200 and isinstance(d, dict):
            return d.get("workflow_runs", [])
        return None

    def pulls(self, repo):
        return self._lista(f"/repos/{DUENO}/{repo}/pulls?state=open&per_page=100")

    def issues(self, repo):
        l = self._lista(f"/repos/{DUENO}/{repo}/issues?state=open&per_page=100")
        if l is None:
            return None
        return [i for i in l if "pull_request" not in i]

    def commits(self, repo, dias=7):
        desde = iso(ahora() - dt.timedelta(days=dias))
        return self._lista(f"/repos/{DUENO}/{repo}/commits?since={desde[:13]}:00:00Z&per_page=100")

    def arbol(self, repo):
        """Dict ruta -> sha de todos los archivos del repo (rama main) o None."""
        c, d = self.gh(f"/repos/{DUENO}/{repo}/git/trees/main?recursive=1")
        if c == 200 and isinstance(d, dict):
            return {t["path"]: t.get("sha", "") for t in d.get("tree", []) if t.get("type") == "blob"}
        return None

    def archivo(self, repo, ruta):
        """Texto de un archivo del repo (o None si no existe)."""
        c, d = self.gh(f"/repos/{DUENO}/{repo}/contents/{ruta}?ref=main")
        if c == 200 and isinstance(d, dict) and d.get("content") is not None:
            try:
                return base64.b64decode(d["content"]).decode("utf-8", "replace")
            except Exception:
                return None
        return None

    def json_archivo(self, repo, ruta):
        t = self.archivo(repo, ruta)
        if t is None:
            return None
        try:
            return json.loads(t)
        except Exception:
            return None

    def precargar(self, repos, hilos=6):
        """Pide en paralelo lo que casi todos los motores van a necesitar."""
        tareas = []
        for r in repos:
            tareas += [lambda r=r: self.runs(r), lambda r=r: self.pulls(r), lambda r=r: self.issues(r),
                       lambda r=r: self.commits(r), lambda r=r: self.arbol(r),
                       lambda r=r: self.archivo(r, "yarvis/estado.json"),
                       lambda r=r: self.archivo(r, "yarvis/negocio.json"),
                       lambda r=r: self.archivo(r, "yarvis/ordenes.json"),
                       lambda r=r: self.archivo(r, "yarvis/resultados.json")]
        with ThreadPoolExecutor(max_workers=hilos) as ex:
            list(ex.map(lambda f: f(), tareas))

    # ---------- archivos propios (esta copia del repo) ----------
    def local(self, ruta):
        try:
            with open(os.path.join(self.raiz, ruta), encoding="utf-8") as f:
                return f.read()
        except Exception:
            return None

    def local_json(self, ruta, defecto=None):
        t = self.local(ruta)
        if t is None:
            return defecto
        try:
            return json.loads(t)
        except Exception:
            return defecto

    def listar(self, carpeta):
        base = os.path.join(self.raiz, carpeta)
        res = []
        for dp, _dn, fn in os.walk(base):
            for f in fn:
                res.append(os.path.relpath(os.path.join(dp, f), self.raiz).replace(os.sep, "/"))
        return sorted(res)

    # ---------- memoria de cada motor ----------
    def memoria(self, nombre):
        return self.previo.get(nombre, {}).get("aprendido", {}) or {}

    def historial(self, nombre):
        return self.previo.get(nombre, {}).get("historial", []) or []


# ---------- parseo del plan (compartido por 4, 5, 8) ----------
FECHA_RE = re.compile(r"(\d{1,2})/(\d{1,2})")


def filas_cola(texto):
    """Filas de la tabla «Cola»: [{punto, negocio, repo, estado}]."""
    filas = []
    if not texto:
        return filas
    for linea in texto.splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split(" | ")]
        if len(celdas) < 4:
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) < 4 or not re.match(r"^\d+[a-z]?$", celdas[0]):
            continue
        filas.append({"punto": celdas[0], "negocio": celdas[1], "repo": celdas[2],
                      "estado": " | ".join(celdas[3:])})
    return filas


def lineas_registro(texto):
    """Líneas de «Registro de la noche»: lista de textos que empiezan por «- »."""
    if not texto or "## Registro de la noche" not in texto:
        return []
    cola = texto.split("## Registro de la noche", 1)[1]
    res = []
    for l in cola.splitlines():
        if l.startswith("## "):
            break
        if l.startswith("- "):
            res.append(l[2:])
    return res


def fecha_linea(l, anio=None):
    """Fecha (date) escrita en la línea del registro, o None. Admite «(09/12)» y «09/12 07:30»."""
    anio = anio or ahora().year
    m = re.match(r"^\s*(?:\d{1,2}:\d{2}\s*)?\(?(\d{1,2})/(\d{1,2})\)?", l)
    if not m:
        m = re.match(r"^\s*(\d{1,2})/(\d{1,2})\b", l)
    if not m:
        return None
    try:
        return dt.date(anio, int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


MALOS = ("failure", "timed_out", "startup_failure")


def runs_principales(runs):
    """Ejecuciones terminadas en la rama principal, sin pull requests ni la publicación automática de páginas."""
    res = []
    for r in runs or []:
        if r.get("status") != "completed":
            continue
        if r.get("event") in ("pull_request", "pull_request_target"):
            continue
        if r.get("head_branch") not in (None, "main", "master"):
            continue
        res.append(r)
    return res


def por_workflow(runs):
    """{(workflow_id, nombre): [runs de más nuevo a más viejo]}"""
    d = {}
    for r in sorted(runs, key=lambda x: x.get("created_at", ""), reverse=True):
        d.setdefault((r.get("workflow_id"), r.get("name", "?")), []).append(r)
    return d


def duracion_s(r):
    a, b = desde_iso(r.get("run_started_at") or r.get("created_at")), desde_iso(r.get("updated_at"))
    if not a or not b:
        return None
    return max(0.0, (b - a).total_seconds())


def dias_texto(h):
    if h is None:
        return "sin dato"
    if h < 1:
        return "menos de 1 h"
    if h < 48:
        return f"{int(h)} h"
    return f"{int(h // 24)} días"
