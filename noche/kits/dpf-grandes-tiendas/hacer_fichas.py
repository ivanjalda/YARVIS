"""Fichas de DAZ Premium Fit para Amazon, Walmart y Target Plus (punto 18).

Lee SOLO el catálogo de DPF (dazpremiumfit-store/data/products.json) y solo las piezas a la venta
hoy (con página en dazpremiumfit.com). Reglas: al menos 3 fotos, beneficio > 0 con la comisión más
alta de las tres tiendas, nombre sin marcas de otras empresas. Suplementos aparte (Amazon pide
cGMP + registro FDA del fabricante): van a suplementos_pendientes.csv, no a las fichas.
Uso: python3 hacer_fichas.py /ruta/dazpremiumfit-store
"""
import csv, json, os, re, sys

REPO = sys.argv[1] if len(sys.argv) > 1 else "../../../../dazpremiumfit-store"
OUT = os.path.dirname(os.path.abspath(__file__))
BRAND, MAKER, SITE = "DAZ Premium Fit", "Community16 LLC", "https://dazpremiumfit.com"
OTRAS_MARCAS = re.compile(r"\b(nike|adidas|gymshark|under armour|puma|reebok|lululemon|champion|gildan|bella|canvas|comfort colors|next level|hanes|aop|printful|printify)\b", re.I)
SUPLEMENTOS = re.compile(r"creatine|whey|protein|electrolyte|pre-?workout|bcaa|collagen|gummies|capsule", re.I)


def L(v):
    if isinstance(v, list): return v
    try: return json.loads(v.replace("'", '"'))
    except Exception: return []


def F(v):
    try: return float(v)
    except Exception: return 0.0


def comision(price, tienda):
    if tienda == "amazon":  # ropa: 5 % hasta 15 $, 10 % de 15 a 20 $, 17 % por encima (mín. 0,30 $)
        pct = 0.05 if price <= 15 else 0.10 if price <= 20 else 0.17
    else:  # Walmart ropa 15 %; Target Plus (referencia sector) 15 %
        pct = 0.15
    return max(round(price * pct, 2), 0.30)


def main():
    prods = json.load(open(os.path.join(REPO, "data", "products.json"), encoding="utf-8"))["products"]
    venta = [p for p in prods if str(p.get("page")) == "True" and str(p.get("hidden")) != "True"]
    fichas, sups, fuera = [], [], []
    for p in venta:
        name = p.get("name_en") or ""
        imgs = [u for u in (L(p.get("display_images")) or L(p.get("images_original"))) if u.startswith("http")]
        price, cost, ship = F(p.get("price_usd")), F(p.get("cost_usd")), F(p.get("shipping_worst_usd") or p.get("shipping_usd"))
        if SUPLEMENTOS.search(name) or p.get("supplier") == "Productifi":
            sups.append(p); continue
        peor = max(comision(price, "amazon"), comision(price, "walmart"))
        benef = round(price - peor - cost - ship, 2)
        motivo = ("menos de 3 fotos" if len(imgs) < 3 else "beneficio ≤ 0 con la comisión más alta" if benef <= 0
                  else "nombre con marca de otra empresa" if OTRAS_MARCAS.search(name) else "")
        if motivo:
            fuera.append((p["id"], name, motivo)); continue
        fichas.append((p, name, imgs[:6], price, cost, ship))
    tallas = lambda p: [s for s in L(p.get("sizes")) if s] or ["One Size"]
    vmap = lambda p: (L(p.get("variant_map")) if isinstance(p.get("variant_map"), (list,)) else _dict(p.get("variant_map")))
    gen = lambda p: "Women" if any(c.startswith("mujer") for c in L(p.get("categories"))) else "Men" if any(c.startswith("hombre") for c in L(p.get("categories"))) else "Unisex"
    nota_gtin_a = "Sin GTIN: pedir exención GTIN de Amazon (marca propia DAZ Premium Fit) o Brand Registry"
    feats = ["Made to order for you: produced after purchase in 2-7 business days, then shipped",
             "Free shipping on dazpremiumfit.com; check the size chart before ordering",
             "Original DAZ Premium Fit design (Immortal Warrior men's line / Tough Bitch women's line)"]
    w = lambda fn, head, rows: _csv(os.path.join(OUT, fn), head, rows)
    A, W, T = [], [], []
    for p, name, imgs, price, cost, ship in fichas:
        title = f"{BRAND} {name.replace(' · ', ', ')}"
        desc = p.get("desc_en") or ""
        url = f"{SITE}/p/{p['id']}/"
        intern = [url, p["id"], p.get("supplier"), cost, ship]
        im = imgs + [""] * (6 - len(imgs))
        for s in tallas(p):
            sku = f"{p['id']}-{re.sub(r'[^A-Za-z0-9]+', '', s)}"
            ref = _dict(p.get("variant_map")).get(s, "")
            ca, cw = comision(price, "amazon"), comision(price, "walmart")
            A.append([sku, p["id"], "child", title + f", {s}", BRAND, MAKER, desc, *feats, p.get("color", ""), s, gen(p), f"{price:.2f}", "USD", 10, 7, "New", "GTIN exempt", "", *im, nota_gtin_a, *intern, ref, ca, round(price - ca - cost - ship, 2)])
            W.append([sku, title + f", {s}", BRAND, "GTIN", "", "Sin GTIN: pedir exención GTIN en Seller Center", f"{price:.2f}", "USD", desc, *feats, *im, p.get("color", ""), s, gen(p), "Adult", p["id"], "clothingSize", MAKER, 5, "Walmart pide 1 día; 5 solo con exención", *intern, ref, cw, round(price - cw - cost - ship, 2)])
            T.append([sku, p["id"], title + f", {s}", BRAND, desc, *feats, p.get("color", ""), s, gen(p), "Adult", f"{price:.2f}", *im, "", "Target exige códigos GS1 (de pago)", *intern, ref, cw, round(price - cw - cost - ship, 2)])
    IN = ["INTERNO url dpf", "INTERNO id", "INTERNO proveedor", "INTERNO coste usd", "INTERNO envio peor usd", "INTERNO ref proveedor talla", "INTERNO comision usd", "INTERNO beneficio usd"]
    IMG = ["main_image_url"] + [f"other_image_url{i}" for i in range(1, 6)]
    w("amazon_fichas.csv", ["item_sku", "parent_sku", "parent_child", "item_name", "brand_name", "manufacturer", "product_description", "bullet_point1", "bullet_point2", "bullet_point3", "color_name", "size_name", "target_gender", "standard_price", "currency", "quantity", "fulfillment_latency", "condition_type", "external_product_id_type", "external_product_id", *IMG, "NOTA_gtin", *IN], A)
    w("walmart_fichas.csv", ["SKU", "Product Name", "Brand Name", "Product ID Type", "Product ID", "NOTA GTIN", "Selling Price", "Currency", "Site Description", "Key Features 1", "Key Features 2", "Key Features 3", "Main Image URL"] + [f"Additional Image URL {i}" for i in range(1, 6)] + ["Color", "Clothing Size", "Gender", "Age Group", "Variant Group ID", "Variant Attribute Names", "Manufacturer", "Fulfillment Lag Time", "NOTA plazo", *IN], W)
    w("target_fichas.csv", ["Partner SKU", "Variation Group", "Title", "Brand", "Description", "Highlight 1", "Highlight 2", "Highlight 3", "Color", "Size", "Gender", "Age Group", "Price (USD)", "Primary Image URL"] + [f"Alternate Image URL {i}" for i in range(1, 6)] + ["Barcode (GTIN/UPC)", "NOTA barcode", *IN], T)
    w("suplementos_pendientes.csv", ["id", "nombre", "proveedor", "precio usd", "url dpf", "por qué aparte"], [[p["id"], p.get("name_en"), p.get("supplier"), p.get("price_usd"), f"{SITE}/p/{p['id']}/", "Amazon/Walmart piden certificado cGMP y registro FDA del fabricante (wish4/Productifi): confirmar antes"] for p in sups])
    w("fuera.csv", ["id", "nombre", "motivo"], fuera)
    print(f"a la venta {len(venta)} · fichas {len(fichas)} piezas ({len(A)} tallas) · suplementos aparte {len(sups)} · fuera {len(fuera)}")


def _dict(v):
    if isinstance(v, dict): return v
    try: return json.loads(str(v).replace("'", '"'))
    except Exception: return {}


def _csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        c = csv.writer(f, delimiter=";"); c.writerow(head); c.writerows(rows)


if __name__ == "__main__":
    main()
