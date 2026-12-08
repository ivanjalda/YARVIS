"""Mide tiempo de respuesta y peso de la portada de cada web y guarda 30 días de serie."""
from motores import comun, webs

NOMBRE = "velocidad"
FUNCION = "Mide cuánto tarda y pesa la portada de cada web; avisa si una se pone al menos el doble de lenta que su media"
METRICA = "webs lentas (más de 3 segundos)"
CADA_HORAS = 6
LENTA = 3.0
MIN_PUNTOS = 4      # pasadas previas necesarias para tener una media fiable
SUELO = 1.0         # por debajo de 1 s nunca se avisa de empeoramiento


def run(ctx):
    negocios = webs.negocios()
    nombres = {n["dominio"]: n["nombre"] for n in negocios}
    pags = webs.paralelo(lambda n: webs.fetch(webs.portada(n)), negocios, hilos=4)
    mem = webs.memoria(NOMBRE)
    serie = mem.get("serie", {})
    limite = comun.ahora().timestamp() - 30 * 86400
    no_cargadas, lentas, empeoran = [], [], {}
    for n, r in zip(negocios, pags):
        dom = n["dominio"]
        if "_error" in r or not webs.cargada(r):
            no_cargadas.append(dom)
            continue
        seg = round(r["seg"], 2)
        puntos = [p for p in serie.get(dom, [])
                  if (comun.desde_iso(p.get("t", "")) or comun.ahora()).timestamp() >= limite]
        previos = [p["s"] for p in puntos if isinstance(p.get("s"), (int, float))]
        if seg > LENTA:
            lentas.append(dom)
        if len(previos) >= MIN_PUNTOS:
            media = sum(previos) / len(previos)
            if seg > SUELO and seg > 2 * media:
                empeoran[f"{dom}|empeora"] = (f"La portada tarda {seg:.1f} s y suele tardar {media:.1f} s "
                                              f"(más del doble).")
        puntos.append({"t": comun.iso(), "s": seg, "kb": round(r["bytes"] / 1024)})
        serie[dom] = puntos
    mem["serie"] = serie
    # memoria de problemas activos: se guarda junto a la serie
    previos_act = set(mem.get("activos", []))
    conservar = {k for k in previos_act if k.split("|")[0] in set(no_cargadas)}
    mem["activos"] = sorted(set(empeoran) | conservar)
    nuevas = sorted(set(empeoran) - previos_act)
    webs.guardar(NOMBRE, mem, ctx.get("seco", False))
    detalle = f"{len(negocios) - len(no_cargadas)} portadas medidas, {len(lentas)} lentas"
    if no_cargadas:
        detalle += f"; sin cargar: {len(no_cargadas)}"
    return {"ok": len(no_cargadas) < len(negocios), "metrica": len(lentas), "detalle": detalle,
            "avisos": webs.avisos_por_web(nuevas, empeoran, nombres)}
