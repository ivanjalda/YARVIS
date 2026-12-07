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
