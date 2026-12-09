"""Ayudas de la tanda 5a de motores de control (solo librería estándar, solo lectura).

No es un motor (no empieza por m_). Todo pasa por comun.gh / comun.http_json.
"""
import base64
import re

from motores import comun


def contenido(repo, ruta, ref=None):
    """Texto de un archivo del repo vía API de contenidos (None si no se pudo leer)."""
    q = f"/repos/{repo}/contents/{ruta}" + (f"?ref={ref}" if ref else "")
    try:
        c, d = comun.gh(q)
    except Exception:  # noqa: BLE001
        return None
    if c != 200 or not isinstance(d, dict) or not d.get("content"):
        return None
    try:
        return base64.b64decode(d["content"]).decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return None


def workflows(repo):
    """(codigo, lista de workflows) con id, name, path, state."""
    try:
        c, d = comun.gh(f"/repos/{repo}/actions/workflows?per_page=100")
    except Exception:  # noqa: BLE001
        return 0, []
    if c != 200 or not isinstance(d, dict) or not isinstance(d.get("workflows"), list):
        return c, []
    return c, [w for w in d["workflows"] if isinstance(w, dict)]


_CRON = re.compile(r"""^\s*-?\s*cron:\s*['"]?([^'"#\n]+?)['"]?\s*(?:#.*)?$""")


def crons(texto):
    res = []
    for linea in (texto or "").splitlines():
        if linea.lstrip().startswith("#"):
            continue
        m = _CRON.match(linea)
        if m:
            res.append(m.group(1).strip())
    return res


def _num_dias(campo):
    n = 0
    for parte in campo.split(","):
        base = parte.split("/")[0]
        if "-" in base:
            try:
                a, b = base.split("-", 1)
                n += max(int(b) - int(a) + 1, 1)
            except ValueError:
                n += 1
        else:
            n += 1
    return max(n, 1)


def intervalo_cron(expr):
    """Horas aproximadas entre ejecuciones de un cron de 5 campos (None si no se entiende)."""
    f = expr.split()
    if len(f) < 5:
        return None
    _, h, dom, _, dow = f[:5]
    try:
        if h == "*":
            iv = 1.0
        elif "/" in h:
            iv = float(h.split("/")[1])
        elif "," in h:
            iv = 24.0 / len(h.split(","))
        elif "-" in h:
            iv = 1.0
        else:
            int(h)
            iv = 24.0
        if dow not in ("*", "?"):
            iv = max(iv, 168.0 / _num_dias(dow))
        elif dom not in ("*", "?"):
            iv = max(iv, 720.0 / _num_dias(dom))
    except (ValueError, ZeroDivisionError):
        return None
    return max(iv, 1.0)


def intervalo_workflow(texto):
    """Intervalo más frecuente (horas) de los cron del texto, o None."""
    vals = [v for v in (intervalo_cron(c) for c in crons(texto)) if v]
    return min(vals) if vals else None


def describir(horas):
    if horas <= 1:
        return "cada hora"
    if horas < 24:
        return f"cada {int(round(horas))} horas"
    if horas == 24:
        return "una vez al día"
    return f"cada {int(round(horas / 24))} días"


def sin_timeout(texto):
    """Nombres de jobs sin timeout-minutes (lectura de texto simple, no YAML completo)."""
    lineas = (texto or "").splitlines()
    i, n = 0, len(lineas)
    while i < n and not re.match(r"^jobs:\s*(#.*)?$", lineas[i]):
        i += 1
    i += 1
    jobs, actual, ind_job = [], None, None

    def sangria(s):
        return len(s) - len(s.lstrip(" "))
    while i < n:
        s = lineas[i]
        i += 1
        if not s.strip() or s.lstrip().startswith("#"):
            continue
        ind = sangria(s)
        if ind == 0:
            break
        if ind_job is None:
            ind_job = ind
        if ind == ind_job:
            m = re.match(r"^\s*([\w\-\.]+):\s*(#.*)?$", s)
            actual = {"nombre": m.group(1), "lineas": []} if m else None
            if actual:
                jobs.append(actual)
        elif actual is not None and ind > ind_job:
            actual["lineas"].append(s)
    falta = []
    for j in jobs:
        if not j["lineas"]:
            continue
        ci = min(len(x) - len(x.lstrip(" ")) for x in j["lineas"])
        tiene = any(len(x) - len(x.lstrip(" ")) == ci and x.strip().startswith("timeout-minutes:") for x in j["lineas"])
        reutiliza = any(len(x) - len(x.lstrip(" ")) == ci and x.strip().startswith("uses:") for x in j["lineas"])
        if not tiene and not reutiliza:
            falta.append(j["nombre"])
    return falta
