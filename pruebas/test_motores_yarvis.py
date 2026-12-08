#!/usr/bin/env python3
"""Pruebas en seco de los motores de YARVIS: cargan, tienen sus campos y el ejecutor funciona."""
import os
import shutil
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from motores import comun, ejecutar  # noqa: E402


def prueba_ejecutor_con_motores_de_ejemplo():
    tmp = tempfile.mkdtemp()
    est_orig = comun.ESTADO
    comun.ESTADO = os.path.join(tmp, "estado")
    try:
        with open(os.path.join(tmp, "m_bien.py"), "w") as f:
            f.write('NOMBRE="bien"\nFUNCION="x"\nMETRICA="n"\nCADA_HORAS=1\n'
                    'def run(ctx):\n    return {"ok": True, "metrica": 3, "detalle": "ok"}\n')
        with open(os.path.join(tmp, "m_mal.py"), "w") as f:
            f.write('NOMBRE="mal"\nFUNCION="x"\nMETRICA="n"\nCADA_HORAS=1\n'
                    'def run(ctx):\n    raise ValueError("roto")\n')
        with open(os.path.join(tmp, "m_incompleto.py"), "w") as f:
            f.write('NOMBRE="inc"\n')
        assert ejecutar.main(["--seco", "--carpeta", tmp]) == 0
        r = comun.leer_json(os.path.join(comun.ESTADO, "resumen.json"))
        assert r["total"] == 2 and r["funcionando"] == 1 and r["fallan"] == ["mal"], r
        assert any("m_incompleto.py" in e for e in r["errores_carga"]), r
        # Segunda pasada: no toca (menos de 1 h) y no repite nada
        ejecutar.main(["--seco", "--carpeta", tmp])
        e = comun.leer_json(os.path.join(comun.ESTADO, "bien.json"))
        assert len(e["historial"]) == 1, e
    finally:
        comun.ESTADO = est_orig
        shutil.rmtree(tmp)


def prueba_aviso_no_se_repite():
    tmp = tempfile.mkdtemp()
    est_orig = comun.ESTADO
    comun.ESTADO = tmp
    try:
        assert comun._ya_avisado("hola") is False
        assert comun._ya_avisado("hola") is True
        assert comun._ya_avisado("otro") is False
    finally:
        comun.ESTADO = est_orig
        shutil.rmtree(tmp)


def prueba_motores_reales_cargan():
    motores, errores = ejecutar.cargar(os.path.join(RAIZ, "motores"))
    assert not errores, errores
    for m in motores:
        assert m.NOMBRE and m.FUNCION and m.METRICA, m
        assert float(m.CADA_HORAS) > 0, m.NOMBRE
    print(f"{len(motores)} motores reales cargan bien")


if __name__ == "__main__":
    for nombre, fn in list(globals().items()):
        if nombre.startswith("prueba_"):
            fn()
            print("OK", nombre)
    print("Todas las pruebas OK")
