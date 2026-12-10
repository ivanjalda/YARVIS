"""Motor: avisa de los avisos de Telegram que salen 3 o más días distintos (sin red)."""
import datetime as _dt
import os

from motores import comun, util_negocio, util_t6e

NOMBRE = "avisos_repetidos"
FUNCION = "Mira el registro de avisos de Telegram y señala los que se han enviado 3 o más días distintos, para agruparlos o arreglar su causa"
METRICA = "avisos enviados 3 o más días distintos"
CADA_HORAS = 24
DIAS_MIN = 3
VENTANA = 14


def _dia(valor):
    f = util_negocio.parse_fecha(valor) if isinstance(valor, str) else None
    return f.strftime("%Y-%m-%d") if f else None


def _fechas(valor):
    """(días 'AAAA-MM-DD' que se saben, texto si el registro lo guarda) de una entrada de _avisos.json."""
    dias, texto = set(), None
    if isinstance(valor, str):
        dias.add(_dia(valor))
    elif isinstance(valor, list):
        for v in valor:
            dias.add(_dia(v if isinstance(v, str) else (v.get("t") or v.get("fecha")) if isinstance(v, dict) else None))
    elif isinstance(valor, dict):
        texto = valor.get("texto") if isinstance(valor.get("texto"), str) else None
        for k in ("fechas", "dias", "enviados", "historial"):
            if isinstance(valor.get(k), list):
                dias |= _fechas(valor[k])[0]
        for k in ("t", "ultima", "fecha"):
            dias.add(_dia(valor.get(k)))
    dias.discard(None)
    return dias, texto


def run(ctx):
    ruta = os.path.join(comun.ESTADO, "_avisos.json")
    if not os.path.exists(ruta):
        return {"ok": True, "metrica": 0, "detalle": "Todavía no se ha enviado ningún aviso", "avisos": []}
    reg = comun.leer_json(ruta, None)
    if not isinstance(reg, dict):
        return {"ok": False, "metrica": 0, "detalle": "No pude leer el registro de avisos (_avisos.json); no cambio nada", "avisos": []}
    mem = util_negocio.memoria(NOMBRE) or {}
    limite = (comun.ahora() - _dt.timedelta(days=VENTANA)).strftime("%Y-%m-%d")
    dias = {k: set(v) for k, v in (mem.get("dias") or {}).items() if isinstance(v, list)}
    textos = {}
    for clave, valor in reg.items():
        d, t = _fechas(valor)
        dias.setdefault(str(clave), set()).update(d)
        if t:
            textos[str(clave)] = t
    dias = {k: {x for x in v if x >= limite} for k, v in dias.items()}
    dias = {k: v for k, v in dias.items() if v}
    repetidos = {k: len(v) for k, v in dias.items() if len(v) >= DIAS_MIN}
    problemas = {}
    for k, n in repetidos.items():
        nombre = ("«" + textos[k][:60] + "»") if k in textos else "con clave " + k[:8]
        problemas[f"avisos|{k[:12]}"] = (f"El aviso {nombre} ha salido {n} días distintos; conviene agruparlo "
                                         "o arreglar su causa para que Telegram hable solo cuando aporta.")
    det = f"{len(repetidos)} de {len(dias)} avisos se han enviado {DIAS_MIN} o más días distintos"
    if repetidos:
        det += ": " + ", ".join(f"{(textos.get(k) or k[:8])[:40]} ({n} días)" for k, n in sorted(repetidos.items(), key=lambda x: -x[1])[:5])
    return util_t6e.resultado_juntos(NOMBRE, problemas, {"avisos"}, ctx, det, len(repetidos), "Avisos repetidos:",
                                     extra={"dias": {k: sorted(v) for k, v in dias.items()}})
