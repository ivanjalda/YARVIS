"""Lista común de negocios de Community16 LLC (repo, dominio). La usan varios motores.

dominio None = sin web propia. privado True = repositorio privado (hace falta GH_TOKEN).
"""
_O = "ivanjalda/"


def _n(nombre, repo, dominio=None, privado=False):
    return {"nombre": nombre, "repo": _O + repo, "dominio": dominio, "privado": privado}


NEGOCIOS = [
    _n("DAZMOND", "dazmond-store", "dazmond.com"),
    _n("DAZ Premium Fit", "dazpremiumfit-store", "dazpremiumfit.com"),
    _n("DAZ Performance", "DAZ-Premium-Fit-Performance", "dazperformance.com"),
    _n("Valmont", "Vamont-Academy", "valmontco.com"),
    _n("Nexus Terminal", "nexus-terminal", "nexusterminalalerts.com"),
    _n("Nexus Market Scanner", "nexus-market-scanner", None),
    _n("Equity Intrinsic", "equity-intelligence", "equityintrinsic.com"),
    _n("RealTribu", "Quedarpara.com", "realtribu.com"),
    _n("SportEVLab", "sports-edge", "sportevlab.com"),
    _n("SingVoz", "Talento-Vocal", "singvoz.com"),
    _n("Study Analytic", "EXAM-ANALITICS", "studyanalytic.com"),
    _n("Promozia", "Rastreador-de-Precios", "promozia.com"),
    _n("NichoPro", "Negocios-An-lisis-y-Predicci-n", "nichopro.com"),
    _n("LinguaTurbo", "Aprende-Idiomas", "linguaturbo.com"),
    _n("VisaGlobo", "Visados", "visaglobo.com"),
    _n("LotoPulse", "LotoLab", "lotopulse.com"),
    _n("Aurora Alma", "Psicologo-NO-TE-QUITES-LA-VIDA", "auroraalma.com"),
    _n("Agente-Tiendas", "agente-tiendas", None, True),
    _n("CEO", "CEO-Community16", None, True),
]
