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


if __name__ == "__main__":
    for nombre, fn in list(globals().items()):
        if nombre.startswith("prueba_"):
            fn()
            print("OK", nombre)
    print("Todas las pruebas OK")
