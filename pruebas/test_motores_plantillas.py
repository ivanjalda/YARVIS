"""Pruebas: los trozos de código sin rellenar no cuentan como direcciones, y el plan de 0 no es un precio."""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import webs2  # noqa: E402
from motores import m_precios_coherentes as pc  # noqa: E402

B = "https://equityintrinsic.com/"


def prueba_plantillas_no_son_direcciones():
    for h in ("${esc(x.i)}", "images/${a}-${i}.jpg", "{{img}}", "'+u+'", '" + url + "', "<%= foto %>"):
        assert webs2.absoluta(B, h) is None, h
    assert webs2.absoluta(B, "/img/a.jpg") == B + "img/a.jpg"
    assert webs2.absoluta(B, "https://x.com/a+b.jpg") == "https://x.com/a+b.jpg"


def prueba_precio_cero_es_plan_gratis():
    assert 0 in pc.precios("Plan gratis $0 al mes", solo_con_clave=True)


def prueba_resumen_problemas():
    assert webs2.resumen_problemas({}) == ""
    r = webs2.resumen_problemas({"a.com|x": "t", "a.com|y": "t", "b.com|z": "t"})
    assert r == " · a.com: x, y; b.com: z", r
    assert len(webs2.resumen_problemas({f"a.com|{'c' * 50}{i}": "t" for i in range(20)})) <= 383



def prueba_aviso_no_asesoramiento_corto():
    import re
    from motores import m_avisos_obligatorios as av
    assert re.search(av.ASESORAMIENTO_FIN, "Información, no asesoramiento financiero.", re.I)
    assert not re.search(av.ASESORAMIENTO_FIN, "Te damos asesoramiento financiero personal.", re.I)



def prueba_legal_pintado_con_javascript():
    from motores import m_paginas_legales as pl
    html = '<a href="#" onclick="showLegal()">Aviso legal</a> <a href="#">Política de privacidad</a><script>var t="Community16 LLC"</script>'
    assert pl.en_la_propia_portada(html, "legal") and pl.en_la_propia_portada(html, "privacidad")
    assert not pl.en_la_propia_portada('<a href="#">Aviso legal</a>', "legal")



def prueba_legal_con_boton():
    from motores import m_paginas_legales as pl
    assert pl.abre_con_boton('<a href="#" onclick="showLegal(\'legal\');return false">Aviso legal</a>', "legal")
    assert pl.abre_con_boton('<button onclick="abrir()">Política de privacidad</button>', "privacidad")
    assert not pl.abre_con_boton('<a href="#">Aviso legal</a>', "legal")


if __name__ == "__main__":
    for nombre, fn in list(globals().items()):
        if nombre.startswith("prueba_"):
            fn()
            print("OK", nombre)
    print("Todas las pruebas OK")
