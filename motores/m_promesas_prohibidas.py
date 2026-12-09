"""Motor: busca promesas de resultado («garantizado», «sin riesgo», «cura»…) en portadas de inversión, apuestas y salud."""
import hashlib
import re

from motores import util_t3, webs

NOMBRE = "promesas_prohibidas"
FUNCION = "Busca promesas como «garantizado», «sin riesgo», «ganancias seguras» o «cura» en portadas de inversión, apuestas y salud"
METRICA = "webs con promesas prohibidas en la portada"
CADA_HORAS = 24

GRUPOS = {
    "inversión": ("valmontco.com", "nexusterminalalerts.com", "equityintrinsic.com", "nichopro.com"),
    "apuestas": ("sportevlab.com", "lotopulse.com"),
    "salud": ("auroraalma.com", "dazpremiumfit.com", "dazperformance.com"),
}
COMUN = [r"garantizad[oa]s?", r"guarantee[ds]?", r"sin riesgo", r"risk[- ]free", r"100\s?%\s?(?:seguro|safe|sure)",
         r"ganancias?\s+(?:seguras?|aseguradas?)", r"(?:sure|certain)\s+(?:profits?|wins?|returns?|gains?)",
         r"dinero f[áa]cil", r"easy money", r"hazte rico", r"get rich", r"no (?:puedes|puede) perder", r"can'?t lose"]
EXTRA = {
    "inversión": [r"rentabilidad\s+(?:segura|asegurada)", r"duplica(?:r|mos)? tu dinero", r"double your money",
                  r"retornos?\s+seguros?", r"hazte millonario", r"become a millionaire"],
    "apuestas": [r"apuestas?\s+seguras?", r"sure bets?", r"siempre (?:ganas|gana)", r"win every", r"partidos? (?:fijos?|amañados?)",
                 r"fixed matches", r"infalibles?", r"infallible"],
    "salud": [r"\bcura(?:r|rte|rá|mos)?\b", r"\bcures?\b", r"\bcured\b", r"\bcuring\b", r"milagro", r"miracle",
              r"sin efectos secundarios", r"no side effects"],
}
NEGACION = re.compile(r"(?i)\b(?:no|not|nunca|never|sin|without|nothing|nada|ni|nadie|nobody|ning[uú]n[ao]?|cannot|can't|jam[aá]s|tampoco)\b|n't\b")
OTRO_SENTIDO = re.compile(r"(?i)devoluci|refund|money-back|reembols|satisfacci|satisfaction|entrega|delivery|env[ií]o|shipping|garant[ií]a de|cancel|prueba gratuita|free trial|pago seguro|secure payment|cifrad|encrypt")


def grupo_de(dominio):
    for g, doms in GRUPOS.items():
        if dominio in doms:
            return g
    return None


def analizar(n, html):
    g = grupo_de(n["dominio"])
    if not g:
        return {}
    p = webs.Pagina(html)
    texto = " ".join([p.title, p.metas.get("description", ""), p.texto_visible(con_pie=True)])
    patrones = re.compile("|".join(f"(?:{x})" for x in COMUN + EXTRA[g]), re.I)
    prob = {}
    for m in patrones.finditer(texto):
        antes = texto[max(0, m.start() - 45):m.start()]
        alrededor = texto[max(0, m.start() - 50):m.end() + 50]
        if NEGACION.search(antes) or OTRO_SENTIDO.search(alrededor):
            continue
        frase = " ".join(texto[max(0, m.start() - 25):m.end() + 25].split())
        cod = "promesa_" + hashlib.sha1(m.group(0).lower().encode("utf-8")).hexdigest()[:6]
        prob.setdefault(cod, f"La portada dice «…{frase}…» ({g}): mejor evitar promesas de resultado.")
        if len(prob) >= 4:
            break
    return prob


def run(ctx):
    return util_t3.correr_portada(NOMBRE, analizar, ctx)
