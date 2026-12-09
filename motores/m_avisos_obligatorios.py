"""Motor: comprueba los avisos que cada tipo de web debe mostrar (+18, no es asesoramiento, teléfonos de crisis)."""
import re

from motores import util_t3, webs, webs2

NOMBRE = "avisos_obligatorios"
FUNCION = "Comprueba los avisos obligatorios: +18 y juego responsable, «no es asesoramiento financiero/legal» y teléfonos de crisis"
METRICA = "webs a las que les falta un aviso obligatorio"
CADA_HORAS = 24

ASESORAMIENTO_FIN = (r"no (?:es|constituye|son)\s+(?:un\s+)?(?:asesoramiento|asesor[ií]a|consejo|recomendaci[oó]n)[^.]{0,30}(?:financier|inversi)"
                     r"|no (?:es|constituye)\s+asesoramiento|not (?:financial|investment)\s+advice|not a recommendation"
                     r"|does not (?:constitute|provide)[^.]{0,30}(?:financial|investment)|fines (?:educativos|informativos)|educational (?:and informational )?purposes|informational purposes"
                     r"|\bno\s+(?:es\s+)?(?:un\s+)?asesoramiento\s+(?:financier|de\s+inversi)")
ASESORIA_LEGAL = (r"no (?:es|constituye)\s+(?:un\s+)?(?:asesoramiento|asesor[ií]a|consejo)\s+(?:legal|jur[ií]dic)|no (?:somos|es) (?:un )?(?:bufete|despacho|abogado)"
                  r"|not legal advice|not a law firm|does not (?:constitute|provide)[^.]{0,30}legal|no sustituye[^.]{0,30}abogado")
REGLAS = [
    (("sportevlab.com",), "mas18", r"\+\s?18|18\s?\+|mayores de 18|solo adultos|over 18|18 years|\+\s?21|21\s?\+",
     "Falta el aviso +18 (solo mayores de edad).", True),
    (("sportevlab.com",), "juego", r"juego responsable|ju(?:eg|g)\w*\s+con\s+responsabilidad|juega responsable|play(?:ing)? responsibly|responsible (?:gambl|gaming)|gamble responsibly|ludopat|gambling problem",
     "Falta el aviso de juego responsable.", True),
    (("equityintrinsic.com", "nexusterminalalerts.com", "valmontco.com"), "no_asesoramiento", ASESORAMIENTO_FIN,
     "Falta el aviso «no es asesoramiento financiero».", False),
    (("visaglobo.com",), "no_legal", ASESORIA_LEGAL, "Falta el aviso «no es asesoría legal».", False),
    (("auroraalma.com",), "crisis", r"\b988\b|\b024\b|\b741741\b|1[- .]?800[- .]?273|717\s?003\s?717|\b911\b|l[ií]nea de (?:crisis|ayuda|prevenci)|crisis (?:line|text)|suicide (?:and crisis )?lifeline",
     "Faltan los teléfonos de crisis a la vista (por ejemplo 988 en EE. UU. o 024 en España).", True),
]
LEGAL = re.compile(r"(?i)legal|disclaimer|aviso|terms|t[eé]rminos|riesgo|risk|descargo")


def _texto(html):
    return webs2.quitar_etiquetas(html) + " " + " ".join(re.findall(r'(?i)(?:href|aria-label|title|alt)\s*=\s*"([^"]*)"', html or ""))


def analizar(n, html):
    reglas = [r for r in REGLAS if n["dominio"] in r[0]]
    if not reglas:
        return {}
    texto = _texto(html)
    legales = None
    prob = {}
    for _, cod, rx, msg, solo_portada in reglas:
        if re.search(rx, texto, re.I):
            continue
        if not solo_portada:
            if legales is None:
                legales, base = "", webs.portada(n)
                vistos = []
                for href, t, _ in webs2.enlaces(html):
                    u = webs2.absoluta(base, href)
                    if u and webs2.del_sitio(u, n["dominio"]) and LEGAL.search(u.split(n["dominio"], 1)[-1] + " " + t) and u not in vistos:
                        vistos.append(u)
                for u in vistos[:3]:
                    r = webs.fetch(u)
                    if webs.cargada(r):
                        legales += " " + _texto(r["texto"])
            if re.search(rx, legales, re.I):
                continue
        prob[cod] = msg
    return prob


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
