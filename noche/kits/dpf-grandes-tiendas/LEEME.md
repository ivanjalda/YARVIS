# DAZ Premium Fit · Amazon, Walmart y Target Plus (punto 18)

Preparado el 07/12/2026. Solo catálogo de DAZ Premium Fit, sin mezclar con DAZMOND. Nada se ha solicitado, firmado ni pagado.

Los requisitos de cada tienda, con sus fuentes oficiales, están en `noche/grandes-tiendas.md`.

## Archivos

- **`amazon_fichas.csv`, `walmart_fichas.csv` y `target_fichas.csv`**
  - Contienen 24 piezas (155 tallas), separadas por «;».
  - Las columnas «INTERNO» son solo para ti y se borran antes de subir.
- **`suplementos_pendientes.csv`**
  - Contiene 4 suplementos: creatina, electrolitos y 2 proteínas whey.
  - Van aparte porque Amazon pide el certificado cGMP y el registro del fabricante en la FDA.
  - Hay que confirmar los dos con wish4/Productifi antes de subirlos.
- **`fuera.csv`**: lista las piezas que se han quedado fuera y el motivo de cada una.
- **`hacer_fichas.py`**: rehace todo con el catálogo del día (`python3 hacer_fichas.py ruta/dazpremiumfit-store`).

## Reglas que se han aplicado

- Solo entran las piezas a la venta hoy en dazpremiumfit.com, que son 76.
- Cada pieza necesita al menos 3 fotos. Por esta regla se quedan fuera 33.
- Cada pieza tiene que dar beneficio con la comisión más alta:
  - Amazon cobra en ropa un 17 % por encima de 20 $.
  - Walmart cobra un 15 %.
  - El cálculo es: precio − comisión − coste del taller − envío en el peor caso.
  - Por esta regla se quedan fuera 15.
- Ninguna marca de otras empresas en el nombre.
- Beneficio medio: unos 3,45 $ por venta con los precios actuales.
  - En Amazon no incluye la cuota del plan Profesional.
  - Con el plan Individual se pagan 0,99 $ por venta.

## Qué cumple ya DAZ Premium Fit

- ✅ Empresa en EE. UU.: Community16 LLC, en Nuevo México, con dirección postal en Albuquerque.
- ✅ Marca registrada en EE. UU. Sirve para Brand Registry y para pedir la exención de GTIN en Amazon y Walmart.
- ✅ Web propia con políticas de envío y devolución, y catálogo ya aprobado por Google, Pinterest y Bing.

## Qué falta

- ❓ Confirmar que Community16 LLC tiene EIN (número fiscal). Walmart no acepta el SSN.
- ❌ Códigos de barras GS1 para Target. Son de pago, así que van en autorizaciones.
- ❌ Plazos:
  - Walmart pide enviar en 1 día, o en 5 días con exención.
  - Target pide enviar en 24 horas.
  - La confección bajo pedido tarda de 2 a 7 días, así que hoy solo encaja Amazon.
- ❌ Muestras reales con etiqueta DPF para hacer fotos propias. Hay que comprarlas, así que van en autorizaciones.

## Orden recomendado

1. Amazon con el plan Individual, sin cuota mensual. Primero la ropa y, cuando el fabricante confirme cGMP y FDA, los suplementos.
2. Walmart Marketplace, cuando haya primeras ventas para mostrar historial.
3. Target Plus solo con invitación y con envío en 24 horas.
4. Whole Foods solo para suplementos con fabricante certificado.

Las altas, cuotas y compras de códigos están en `noche/autorizaciones.md`, en la sección de DAZ Premium Fit.

## eBay, TikTok Shop, Google Shopping, Pinterest y Meta Shops (punto 32)

Revisado el 08/12/2026 en las páginas oficiales. Nada se ha solicitado, firmado ni pagado. Estas fichas ya no se hacen a mano: las rehace cada día el motor `scripts/fichas_plataformas.py` de dazpremiumfit-store y las deja en `feeds/plataformas/` (amazon, walmart, target, ebay, tiktok_shop; sin costes, porque el repositorio es público). Este kit queda como la versión interna con costes.

Piezas con la foto de hoy (97 a la venta, 4 suplementos aparte, 59 sin las 3 fotos):

| Archivo | Piezas | Filas |
| --- | --- | --- |
| amazon.csv | 21 | 158 |
| walmart.csv | 23 | 148 |
| target.csv | 23 | 148 |
| ebay.csv | 23 | 167 |
| tiktok_shop.csv | 34 | 198 |

Cada plataforma usa su propia comisión más alta, así que no salen las mismas piezas en todas. eBay: 13,6 % más 0,40 $ por pedido (0,30 $ si el pedido es de 10 $ o menos). TikTok Shop: se calcula con el 8 %.

### eBay

- Se sube con Seller Hub Reports (antes File Exchange), en CSV o Excel. Solo hace falta una cuenta con acceso a Seller Hub: las cuentas de empresa lo tienen automático y las privadas lo obtienen tras su primera venta. Fuente: https://export.ebay.com/en/services-tools/seller-hub/uploading-your-listings-in-bulk-using-reports-tab/
- Las columnas salen de la guía oficial de eBay (Action, Custom label, Category ID, Title, Condition ID, Format, Duration, Start price, Quantity, Item photo URL, Max dispatch time, Returns accepted option, Relationship y Relationship details para las tallas). Fuente: https://ir.ebaystatic.com/cr/v/c1/rsc/feeds/v1/guide-inventory-onboarding.pdf
- Valores que usa `ebay.csv`:
  - Plazo máximo de manipulación: 10 días (eBay admite 1, 2, 3, 4, 5, 10, 15, 20 y 30).
  - Anuncio a precio fijo con duración GTC.
  - Devoluciones: «ReturnsNotAccepted», igual que la web (solo se repone o reembolsa la pieza dañada o equivocada).
  - Condición 1000.
- Tarifas: sin cuota por anunciar, 13,6 % de comisión en la mayoría de categorías (15 % en bolsos) más 0,40 $ por pedido. Fuente: https://www.ebay.com/sellercenter/selling/start-selling-on-ebay/seller-fees y https://www.ebay.com/help/selling/fees-credits-invoices/selling-fees?id=4822
- **Falta o hay que comprobar:**
  - Abrir la cuenta de vendedor de eBay (va en autorizaciones). No se ha abierto.
  - Los números de categoría salen de la lista oficial de eBay para ropa (https://pages.ebay.com/categorychanges/clothing.html), que es de 2018, y eBay reorganizó categorías en 2021. Hay que contrastarlos con la plantilla que se baja de Seller Hub, que trae las categorías válidas. En las botellas y la esterilla la categoría va vacía a propósito.
  - En ropa, la condición 1000 puede significar «nuevo con etiquetas» y la 1500 «nuevo sin etiquetas». Se ve en la pestaña de condiciones de la plantilla.
  - Si la cuenta usa «Business Policies» de eBay, se rellenan las columnas de nombre de política de envío, devolución y pago en lugar de las de plazo, devolución y envío. La plantilla de eBay lo indica.
  - Las fotos van separadas por «|» en una sola columna: comprobar con una pieza de prueba.
  - Los códigos de barras (UPC) van como «Does not apply»: comprobar que la categoría lo acepta.

### TikTok Shop (EE. UU.)

- Registro como empresa (Corporation): dirección principal de la empresa en EE. UU., número fiscal (EIN), pasaporte, carné de conducir o ID estatal de cada dueño o representante, y datos de la cuenta bancaria de la empresa. Si TikTok lo pide, un documento de la agencia tributaria (IRS) que pruebe el nombre, la dirección y el EIN. Fuentes: https://ads.tiktok.com/resources/help/article/requirements-to-register-as-a-seller-on-tiktok-shop?lang=en y https://seller-us.tiktok.com/university/essay?knowledge_id=258395901675310&lang=en
- La carga masiva solo se hace desde un ordenador. Desde junio de 2025 cada plantilla vale para UNA categoría final, y cada fila es una variante. Fuente: https://seller-us.tiktok.com/university/essay?knowledge_id=428445525411626&lang=en
- Comisión: 6 % en casi todas las categorías según la tabla oficial (https://seller-us.tiktok.com/university/essay?knowledge_id=5988482086864682&lang=en). Una guía externa cita el 8 % en moda (https://www.tapstitch.com/blog/post/tiktok-shop-fees) y por eso los cálculos usan el 8 %.
- Nombre del producto de 25 a 80 caracteres, descripción de al menos 30 palabras, peso y medidas del paquete en gramos y centímetros, e imágenes de al menos 800 × 800 píxeles. Fuente: https://refyndata.ai/blog/tiktok-shop-bulk-upload-template (guía externa que cita las páginas de TikTok; no se pudo abrir la página oficial de esos campos, así que van como «comprobar»).
- **Falta o hay que comprobar:**
  - Abrir la cuenta de vendedor de TikTok Shop (autorizaciones). No se ha abierto. Community16 LLC tiene la dirección en Albuquerque; sigue pendiente confirmar el EIN (ya anotado arriba como «Qué falta»), la cuenta bancaria de la empresa y el documento del IRS si lo exigen.
  - **Peso y medidas del paquete**: TikTok los pide y no están en el catálogo. Las columnas van vacías y hay que pedirlos al taller o medir una muestra.
  - La hoja exacta de la categoría se elige al bajar la plantilla: el archivo trae solo el nivel superior.
  - Las fotos de 800 × 800 píxeles hay que comprobarlas con las fotos de los talleres.

### Google Shopping

- Usa el catálogo `https://dazpremiumfit.com/feeds/catalogo-en.xml`, que ya lee Google Merchant. En ropa de EE. UU. Google pide: id (máximo 50 caracteres), título, descripción, enlace, imagen, precio, disponibilidad, marca, género, grupo de edad, color, talla e item_group_id. Fuente: https://support.google.com/merchants/answer/7052112
- Revisado hoy: todo está en el catálogo, **salvo el color** en 5 prendas de ropa. Se ha añadido en `scripts/feeds_and_pages.py` que el color salga de la ficha, de la IA o del propio nombre (por ejemplo «· Gold») sin inventar nada. Queda una prenda sin color («Tough Bitch Elegance Leggings»): hay que decirle su color a YARVIS o a la ficha. La revisión diaria del catálogo avisa por Telegram mientras falte.
- **Falta:** nada más del lado del catálogo, que Google Merchant ya lee. No se ha podido comprobar desde aquí el estado de la cuenta de Merchant Center.

### Pinterest

- Campos obligatorios del catálogo: id, title, description, link, image_link, price, availability e item_group_id cuando hay variantes. Si falta alguno o está mal formato, falla todo el catálogo. Pinterest lee la dirección del catálogo cada día. Fuente: https://help.pinterest.com/en/business/article/before-you-get-started-with-catalogs
- Revisado hoy: el catálogo cumple todos. También lleva los campos recomendados (color, género, edad, talla, condición, categoría de Google).
- **Falta:** nada del lado del catálogo; Pinterest ya lo lee.

### Meta Shops (Facebook e Instagram, Commerce Manager)

- Campos obligatorios: id (máximo 100 caracteres y distinto del item_group_id), title, description (distinta del título), availability, condition, price (número, espacio y moneda, por ejemplo «24.99 USD»), link, image_link (JPEG o PNG, mínimo 500 × 500) y brand. En Shops, la talla también es obligatoria en ropa y calzado. Fuente: https://www.facebook.com/business/help/120325381656392
- Revisado hoy: el catálogo cumple todos, incluida la talla en la ropa. No hay ids iguales a grupos ni descripciones iguales al título (la revisión diaria lo vigila desde ahora).
- **Comprobar:** Meta indica la disponibilidad como «in stock» (con espacio) y el catálogo usa «in_stock» porque Google lo exige así. En el primer envío a Commerce Manager hay que mirar si lo acepta; si no, hay que hacer una versión aparte solo para Meta. Tampoco se ha comprobado qué pide Meta para abrir la tienda (cuenta de Commerce, página de Facebook): hay que verlo en Commerce Manager.

### Orden recomendado

1. Meta Shops, Google Shopping y Pinterest: ya se alimentan del catálogo; solo falta conectar cada cuenta y dar color a la prenda que falta.
2. eBay: cuenta de vendedor, comprobar categorías con la plantilla de Seller Hub y subir `ebay.csv`.
3. TikTok Shop: cuenta de vendedor y medidas del paquete antes de subir `tiktok_shop.csv`.
