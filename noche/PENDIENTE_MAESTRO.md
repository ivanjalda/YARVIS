# LISTADO MAESTRO — qué falta y qué está hecho (actualizado 18/12/2026)

Este es el resumen ordenado de TODO lo pendiente. El detalle largo sigue en `autorizaciones.md`; aquí se ve de un vistazo.
`[TÚ]` = te necesita (token, contraseña, decisión o permiso). `[EQUIPO]` = lo hacemos Claude y los motores.
El equipo mantiene este listado al día en cada turno.

## 🥇 Lo que de verdad te necesita HOY, por orden de dinero
1. `[TÚ]` **Enlaces de pago en Stripe** — 7 planes Premium NO pueden cobrar aún.
2. `[TÚ]` **DAZMOND · Google Merchant Center** — hoy Google no enseña ningún producto.
3. `[TÚ]` **DAZ Premium Fit · tarjeta en wish4 (Billing)** — sin ella no se puede servir un pedido de suplementos.
4. `[TÚ]` **Una sesión de @BotFather** — crear los bots que faltan y renovar el de Valmont.

---

## 1. 💰 COBRAR DINERO (lo más importante: sin esto no entra ni un euro)
- `[TÚ]` Crear en Stripe los enlaces de pago que faltan (7 planes): Equity Intrinsic, LotoPulse, Valmont (El Pulso / Insider), VisaGlobo, Promozia, LinguaTurbo, DAZMOND «Círculo Privé».
- `[TÚ]` DAZMOND · arreglar Google Merchant Center (ningún producto visible en Google).
- `[TÚ]` DAZ Premium Fit · meter tarjeta en wish4 → Billing (para servir suplementos).
- `[TÚ]` DAZMOND · encender correo «pedido recibido» (probado, apagado). DPF · aviso de envío de Printify.
- `[TÚ/EQUIPO]` Decidir precios de Premium de cada web (hay estudio de competencia en `noche/competencia.md`): muchos están demasiado bajos.
- `[TÚ]` Precios en dólares para el cliente de EE. UU.
- `[TÚ]` NichoPro · Premium ya cobra (5 €/mes) pero el informe diario no sale hasta poner `BREVO_API_KEY`, `BREVO_SENDER` y `STRIPE_KEY` (solo lectura); y su guía en PDF está lista para Gumroad/Payhip. Sus 9 pasos, en orden, al final de `autorizaciones.md` («NichoPro · lista única»).

## 2. 🔑 CLAVES Y TOKENS (una sola sesión saca casi todos)
- `[TÚ]` @BotFather: crear bots que faltan (Study Analytic, Promozia, LotoPulse, Equity Intrinsic…) y pasarme cada token; renovar el de Valmont (da error 401).
- `[TÚ]` Token de Meta que no caduca para publicar y medir (Equity Intrinsic, NichoPro, SportEVLab, SingVoz, Study Analytic).
- `[TÚ]` Claves que pegas en GitHub → Settings → Secrets (yo te guío, nunca las escribo).
- `[TÚ]` Encender servicios gratis de Cloudflare (chat de la web → tu Telegram).
- ✅ HECHO: claves de Gemini de LinguaTurbo y Study Analytic (ya existen desde el 7/12).

## 3. 🔎 APARECER Y TRAER VISITAS
- ✅ HECHO: Google Search Console verificado en casi todas las webs; Valmont con 115 páginas descubiertas y mapa correcto. (No hay visitas aún porque son webs nuevas: es cuestión de semanas.)
- `[EQUIPO]` Llenar y ORDENAR Pinterest de cada marca (empezar por DAZMOND: vacío con 871 visitas/mes; usuario genérico y bio sin rellenar).
- `[TÚ]` Bing Webmaster: importar desde Google en 1 clic (tu sesión de Microsoft).
- `[TÚ]` ORION ↔ tus redes personales: meter la cuenta «Ivan J. Valmont» en la app de Meta (quedó a medias; lo demás listo).

## 4. 📣 ABRIR CUENTAS DONDE ESTÁ EL CLIENTE (tú pones contraseña y código)
- `[TÚ]` Amazon KDP (libros de Valmont y LinguaTurbo); Gumroad / Payhip (guías de varias webs); Amazon Afiliados (Promozia: su principal ingreso).
- `[TÚ]` Redes y plataformas que faltan por marca (LinkedIn, Reddit, Quora, Threads, TikTok, Hotmart, Udemy…). Fichas listas en `noche/kits/`.

## 5. 🔀 FUSIONAR MEJORAS QUE ESPERAN
- `[EQUIPO]` El equipo fusiona las PR de solo-web tras comprobarlas. Hay muchas listas en SportEVLab, DAZ Performance, Promozia, RealTribu, SingVoz, Study Analytic, Aurora Alma y DAZMOND.
- `[TÚ]` Las PR que tocan cobros o precios necesitan tu sí.

## 6. ⚙️ DECISIONES Y VARIOS
- `[TÚ]` **RealTribu · fusionar sus PR de motores** (#2 páginas de ciudad + Premium a los 10 min del pago; #7 a #19: calidad, competencia, redes con veto, moderación, activación, SEO, pagos sin terminar, bajas, velocidad, accesibilidad, Firebase, asistente, escaparate, referidos, valoraciones, idiomas). Todas probadas en seco. Di «fusiona las de RealTribu».
- `[TÚ]` **RealTribu · precio de Premium**: propuesta 12,99 $/mes o 99 $/año (hoy 5 €); quien ya paga sigue a 5 €. Detalle en autorizaciones.
- `[TÚ]` **RealTribu · «Citas +18»**: dejar esas tarjetas solo en su sección y quitar «citas» de 27 títulos de ciudad (parches listos).
- `[TÚ]` **RealTribu · copia de seguridad**: elegir dónde se guarda (repositorio privado de GitHub o tu Google Drive); el motor ya está escrito.
- `[TÚ]` **RealTribu · premio por invitar** (opcional): 1 mes Premium gratis por 3 amigos; toca cobros.
- `[TÚ]` **RealTribu · Instagram y página de Facebook** (1-2 marcas al día; pones tú la contraseña).
- `[TÚ]` Negocio nuevo «Plazo65»: tu sí al nombre y a comprar el dominio.
- `[EQUIPO]` Cabeceras de seguridad y HTTPS obligatorio en las webs que faltan.
- `[EQUIPO]` Quitar anuncios cruzados entre negocios (regla de no mezclar marcas).

## 7. 🚨 FALLOS DE VIGILANCIA A ARREGLAR (equipo)
- `[EQUIPO]` Motor de «vigilancia de presencia de marca» (que caze perfiles vacíos/desordenados antes que el dueño).
- `[EQUIPO]` Meta-motor «¿los motores corren de verdad?» (los 152 de Promozia están parados desde el 16/12 con el workflow en verde).
- `[EQUIPO]` Arreglar los motores de Promozia (ejecutar.py / perfil.py rotos por la fábrica de motores el 16/12).

---
**Consumo de Claude** (aparte): arreglar la causa real (conversaciones que se releen enteras) dándole a cada negocio un ayudante que empieza de cero. Supervisado, lo hace Claude con Iván.

## 8. 📌 Añadido por Iván (18/12 tarde)
- `[TÚ]` **Hotmart** (gratis): abrir cuenta y subir nuestros cursos/guías para vender ahí (Valmont, DAZ Performance, Study Analytic, LinguaTurbo, VisaGlobo, SingVoz).
- `[TÚ/EQUIPO]` **Foros** (ForoCoches y similares) para visibilidad; y más páginas de venta donde encaje cada marca.
- `[TÚ]` **TRABAJO DE SEGURIDAD**: apuntarte en empresas de seguridad con tu CV. Es tu ingreso MÁS RÁPIDO mientras los negocios arrancan. (Necesito tu CV.)
- `[TÚ/largo plazo]` **Grandes tiendas de EE. UU.** (Walmart, Target, Whole Foods…): es a meses y necesita relación de proveedor/mayorista (UPC, catálogo, etc.). Lo preparo como plan, no es de hoy.
- `[TÚ]` **Amazon a comisión** donde se pueda (afiliados o vendedor).
- `[EQUIPO]` **ORION ↔ tus redes personales**: PRIORIDAD BAJA mientras te lleguen cada día las publicaciones a tu Telegram.
- `[IMPORTANTE]` **ORION que te acompañe en TRADING y APUESTAS**: que lea lo que ves y te dé datos y % de éxito, para ganar algo. Función nueva de ORION (la diseña el equipo; si en algún momento necesita un permiso tuyo, se apunta aquí).
- `[TÚ/EQUIPO]` **Invertir en Galicia** en algo físico que se adhiera a Community16 (ya anotado el asador de pollos/empanadas en Vigo). Buscar opciones.
- `[EQUIPO]` **Gastos de empresa para el IRS**: llevar anotados los gastos (dominios, Claude, Cloudflare…) y ver qué hay que presentar, para hacerlo interno sin depender de la gestora.

## 9. 🖨️ InterestPrint — estado real
- La máquina AUTOMÁTICA funciona: crea modelos nuevos solos los lunes y jueves y sube a la tienda los aprobados. ✅
- A medias: los 16 diseños nuevos que hizo Claude (8 DAZMOND + 8 DPF) están en 2 PR sin fusionar; además InterestPrint NO tiene forma automática de crear el producto, así que esos productos hay que montarlos a mano en su panel (o dejarlos para la tanda de los lunes/jueves). `[TÚ/EQUIPO]` revisar y decidir.

## 10. 💳 Métodos de pago de los PROVEEDORES de fabricación (clave para poder SERVIR pedidos)
Regla: cada proveedor que fabrica y envía cobra al dueño por pedido → necesita tarjeta o saldo, o el pedido NO se puede servir (mismo problema que tenía wish4).
- ✅ **wish4 / Productifi** (suplementos DPF): tarjeta añadida y predeterminada el 18/12 (Mastercard ••3012, cuenta americana de Iván; la española daba error por ser cargo de EE. UU.).
- `[VERIFICAR/TÚ]` **InterestPrint** (ropa): comprobar que tiene tarjeta o saldo. El 18/12 aparecía SESIÓN CERRADA en el navegador → verificar cuando Iván inicie sesión.
- `[VERIFICAR]` **Printful** y **Printify** (si las tiendas los usan para fabricar): comprobar su método de pago igual.
- `[EQUIPO]` El motor de VIGILANCIA debe comprobar solo que CADA proveedor de fabricación tiene método de pago válido y avisar si falta, para que no se descubra con un pedido real.

### Actualización 18/12 15:20 — pago a proveedores de ROPA (PRIORIDAD MÁXIMA)
- Iván inició sesión en InterestPrint; aun así, su panel NO muestra claramente si hay tarjeta/saldo para pagar los pedidos. NO confirmado → tratarlo como posible mismo problema que tenía wish4.
- Pendiente DEFINITIVO: (1) identificar qué proveedor de ropa usa cada tienda (DPF = InterestPrint; DAZMOND = ¿Printify/otro? confirmar en el repo), (2) ver EXACTAMENTE cómo paga cada tienda a su proveedor al llegar un pedido (tarjeta guardada, saldo/wallet, o pago por pedido), (3) dar a Iván un SÍ/NO claro por proveedor. El motor de vigilancia debe comprobarlo solo a partir de ahora.
- Suplementos (wish4): ✅ seguro (tarjeta puesta hoy). Esto es solo la ropa.

### Actualización 18/12 15:26 — RESUELTO (DPF): la ropa SÍ se sirve sola
Confirmado leyendo el montaje de la tienda:
- DPF tiene pedidos automáticos (`scripts/order_router.py`) que corre CADA HORA (workflow `tienda-cada-hora.yml`, paso 4 «Enviar los pedidos nuevos a los talleres»), con `auto_send_to_production: true`. Lee las compras pagadas en Stripe y manda el pedido SOLO al taller: Printify (66 productos), Printful, o InterestPrint (7 productos) con sus llaves; cobra la tarjeta que hay en cada proveedor. Suplementos wish4/Productifi (3) ✅ con la tarjeta puesta hoy.
- RED DE SEGURIDAD: si un proveedor no tuviera llaves conectadas, el pedido NO se pierde → llega al Telegram de Iván con todos los datos para pedirlo en 1 minuto. Así es imposible un pedido pagado sin servir.
- ÚNICO por confirmar para que sea 100 % AUTO (y no caiga a manual): que estén cargadas como secretos las llaves de cada proveedor (PRINTIFY_TOKEN; INTERESTPRINT_APPKEY/APPSECRET/STOREID; Printful). `[EQUIPO]` el motor de vigilancia debe PROBAR que cada llave funciona y avisar si falta una.
- `[VERIFICAR]` DAZMOND: confirmar que tiene el mismo `order_router` (es otra tienda).

### Actualización 18/12 15:31 — Printify CONFIRMADO (visto en vivo)
- Printify (cuenta de community16jalda, facturación a nivel de CUENTA): **2 tarjetas puestas** (•••• 2389 y •••• 6629, dirección Community16 LLC), moneda USD. Saldo 0 USD pero las tarjetas cubren los pedidos.
- La cuenta tiene las dos tiendas dentro: **DAZMond**, **DazPremiumFit** y **DAZMOND Web** → las tarjetas cubren AMBAS tiendas. ✅ Printify es el proveedor de la mayoría de la ropa (66 productos DPF + DAZMOND).
- `[VERIFICAR/EQUIPO]` AVISO: en Printify, «DazPremiumFit» y «DAZMond» salen «Not Connected»; solo «DAZMOND Web» «Connected». Confirmar a qué shop_id apunta el order_router de cada tienda y que los pedidos de DPF salgan por la tienda correcta (no afecta a la tarjeta, sí al envío automático).
- Falta confirmar con ojos: **InterestPrint** (7 productos DPF) y **Printful**. El motor de vigilancia debe probar las llaves de cada proveedor.

### 🔴 18/12 15:37 — POSIBLE FALLO REAL (lo cazó Iván): a qué tienda de Printify manda DPF
- En Printify hay 3 tiendas con «daz» en el nombre: DAZMond (Not Connected), DazPremiumFit (Not Connected), DAZMOND Web (Connected).
- `scripts/dz_common.py::printify_shop_id()` de DPF elige así: (1) data/printify_migration.json → active_shop (NO existe en el repo), (2) secreto PRINTIFY_SHOP_ID, (3) si no, ADIVINA la primera tienda cuyo título contenga «daz» (config.printify_shop_name está vacío → por defecto «daz»). Con 3 tiendas «daz», la adivinanza puede coger la equivocada.
- Printify suele exigir tienda «Connected» (tipo API) para aceptar pedidos por API; solo «DAZMOND Web» está Connected.
- RIESGO: pedidos de DPF podrían ir a la tienda equivocada o ser rechazados. `[TÚ+EQUIPO]` ARREGLO: conectar «DazPremiumFit» como tienda API en Printify y fijar el secreto PRINTIFY_SHOP_ID de dazpremiumfit-store a ESA tienda (y el de dazmond-store a la suya). Confirmar con un pedido de prueba. El motor de vigilancia debe avisar si un order_router no encuentra su tienda.

### 🔴 18/12 15:38 — CONFIRMADO en Printful también (lo cazó Iván): DPF no tiene tienda activa en los proveedores
- Printful → Tiendas: «DAZMOND & Co.» = En directo ✅; «DAZMond» = Inactivo (con aviso «problema de autorización, reconecta»); «DazPremiumFit» = Inactivo; «Dynamitedaz» = Inactivo (la Valmont muerta). Mismo cuadro que Printify.
- DIAGNÓSTICO: las tiendas de DPF (y las duplicadas/muertas) son RESTOS de la época Shopify, inactivas. Solo DAZMOND tiene tienda API activa (DAZMOND Web / DAZMOND & Co.). Resultado: los pedidos de ropa de DPF NO salen solos a Printful/Printify → caen al fallback de Telegram (manual). Ningún pedido se pierde, pero no es automático para DPF.
- `[TÚ+EQUIPO]` ARREGLO (prioridad roja): (1) crear/activar una tienda de tipo API («manual order platform / API») para DAZ PREMIUM FIT en Printful y en Printify, con sus llaves; (2) fijar los secretos de dazpremiumfit-store (PRINTIFY_SHOP_ID y la tienda de Printful) a ESA tienda; (3) borrar las tiendas muertas: DAZMond duplicada y Dynamitedaz; (4) pedido de prueba para confirmar. Necesita las cuentas de Iván (reconectar/crear tiendas). El motor de vigilancia debe avisar si una tienda de proveedor está inactiva o si el order_router no encuentra su tienda.

### 18/12 15:42 — InterestPrint NO guarda tarjeta (funciona por pedido)
- Visto en vivo en app.interestprint.com: «Billing» = solo dirección de facturación; «Payment» (/trade) = historial de pagos (vacío). InterestPrint NO tiene tarjeta guardada para auto-cobro como Printify/Printful/wish4; cobra por pedido (PayPal/tarjeta al pagar cada orden).
- Impacto: los 7 productos DPF de InterestPrint no se auto-pagan con tarjeta fija → o se montan con PayPal/billing agreement si InterestPrint lo permite, o caen al Telegram manual (no se pierden).
- `[EQUIPO]` RECOMENDACIÓN: Printify (66 productos DPF) y Printful ya son automáticos con tarjeta. Migrar los 7 de InterestPrint a Printify para que TODA la ropa de DPF sea automática, y dejar InterestPrint solo como respaldo. Pendiente del arreglo mayor: activar la tienda API de DPF en Printify/Printful (ver nota 🔴 anterior).

### 18/12 15:47 — DECISIONES de Iván (proveedores, catálogo, avisos)
- MANTENER InterestPrint: da variedad que falta (pantalones de traje, vaqueros, muchos bañadores y más) y más barato. Clave para el catálogo. El precio, el diseño y el CORTE importan mucho.
- OBJETIVO catálogo: ~300 productos DIFERENTES por tienda.
- Regla de pedidos: InterestPrint son los ÚNICOS pedidos manuales (los hace Iván). TODO lo demás (Printify/Printful/wish4) = 100% automático, sin depender de que Iván mire el móvil.
- Los pedidos de InterestPrint deben avisarse con un mensaje DEDICADO y separado («📦 Pedido de InterestPrint para hacer», con todos los datos del pedido y dirección), por el Telegram de YARVIS Y también por ORION, para que NO se pierdan entre cientos de mensajes. `[EQUIPO]` mejorar order_router + bots para este aviso distinto y agrupado.
- Pendiente real (prioridad): activar la tienda API de DPF en Printify/Printful para que esos pedidos sí salgan solos.

## VisaGlobo — lo que falta (al día 18/12 16:00; el resto lo hace el equipo)
- `[TÚ]` Encender su bot y su servidor gratis en Cloudflare (alta, Telegram personal de cada suscriptor, chat con IA y cobro automático ya programados y probados; solo falta encenderlos) · está en el punto de Cloudflare de arriba.
- `[TÚ]` Su enlace de pago de Premium en Stripe (ya está en la lista de los 7) y elegir precio: propuesta 12,99 $/mes, 99 $/año y Plus 24,99 $ (hoy 5 €).
- `[TÚ]` Decidir la garantía «14 días o te devolvemos el dinero» para todos (sube ventas; hoy solo lo que exige la ley).
- `[TÚ]` @BotFather: su bot de Telegram entra en la misma sesión que los demás.
- `[TÚ]` Clave gratis de Gemini como secreto de ivanjalda/Visados (la misma sesión que las otras).
- `[TÚ]` Comprobar en Search Console y Bing que visaglobo.com está dado de alta (lo hago yo contigo en un minuto si no lo está).
- `[TÚ]` Abrir sus redes con social@visaglobo.com (usuario visaglobo.oficial) y Hotmart/Gumroad para sus 6 guías PDF (fichas listas en noche/kits/visaglobo.md).
- `[EQUIPO]` Cargar el boletín de visas de enero de 2027 en cuanto lo publique EE. UU. (aún no ha salido).

### 🔴 PASOS EXACTOS — activar tienda DPF (5 min con Iván, cuando tenga límite)
Objetivo: que los pedidos de ropa de DPF por Printify/Printful salgan 100% solos (hoy la tienda DPF está inactiva).
- PRINTIFY: printify.com → selector de tiendas (arriba izq.) → «Add a new store» → tipo «API / Manual order platform» → nombre «DAZ Premium Fit» → copiar el API token → pegarlo como secreto PRINTIFY_TOKEN en dazpremiumfit-store (Settings→Secrets) y fijar PRINTIFY_SHOP_ID con el id de ESA tienda. (Alternativa: reconectar la tienda «DazPremiumFit» como API si Printify lo permite.)
- PRINTFUL: printful.com → Tiendas → crear/activar la tienda de DAZ Premium Fit tipo «plataforma de pedidos manuales / API» → copiar su token → pegarlo como secreto de Printful en dazpremiumfit-store.
- Confirmar con un pedido de prueba. Borrar tiendas muertas: DAZMond duplicada y Dynamitedaz (en Printify y Printful).
- Iván cree que ambas marcas figuran en InterestPrint: `[VERIFICAR]` confirmar DAZMOND + DPF en InterestPrint.
- Claude hace TODO lo técnico (secretos, config, prueba); Iván solo entra y copia los 2 tokens.

### ✅ 18/12 15:58 — Motor de vigilancia de pedidos DPF (hecho, en PR)
- `scripts/vigilante_pedidos.py` nuevo en dazpremiumfit-store (PR #60, SIN fusionar): cada hora avisa al Telegram SOLO si hay problema y agrupado (sin datos personales): (1) falta alguna llave de proveedor, (2) la tienda de Printify/Printful no existe/está inactiva o sigue en Shopify o hay varias «daz» sin PRINTIFY_SHOP_ID fijado, (3) pedido pagado en Stripe >2 h sin enviar al taller, (4) el motor horario lleva >6 h sin correr. py_compile OK, prueba en seco OK.
- `[TÚ/EQUIPO]` revisar y fusionar PR #60 (https://github.com/ivanjalda/dazpremiumfit-store/pull/60). AVISO del subagente: la lógica no se probó contra Printify/Printful/Stripe reales (sin llaves aquí) y el nombre del campo «sales_channel» es una suposición: mirar el primer aviso real. Igual para DAZMOND (dazmond-store): hacerle su propio motor de vigilancia.

### 18/12 16:20 — CENTRO DE CONTROL (prioridad nº1) + revisión de conexiones
- Hallazgo clave: dazpremiumfit-store YA tenía puestas casi todas las llaves (PRINTIFY_TOKEN, PRINTIFY_SHOP_ID, PRINTFUL_TOKEN, PRINTFUL_STORE_ID, INTERESTPRINT_APPKEY/APPSECRET/STOREID, STRIPE_SECRET_KEY, TELEGRAM_*). Hoy Iván añadió PRINTIFY_TOKEN (ya figuraba, confirmado). → «teníamos las cosas y no lo sabíamos»: por eso el control diario es la prioridad.
- `[EQUIPO]` CONSTRUIR un CENTRO DE CONTROL diario para TODOS los negocios: inventario de qué existe, qué secretos/llaves hay puestas, qué motores corren de verdad, qué proveedores/tiendas están conectados, y qué falla — y mandárselo a Iván claro (Telegram). Ampliar el motor de vigilancia (PR #60) a DAZMOND y al resto.
- `[EQUIPO]` TAREA pedida por Iván (18/12): «revisa cuando no esté que esté todo conectado». Revisar en ambas tiendas (dazmond-store y dazpremiumfit-store) que cada proveedor (Printify/Printful/InterestPrint) tiene sus llaves y apunta a su tienda correcta; confirmar con los registros de las GitHub Actions que order_router procesa pedidos. Lo que necesite login en los proveedores (estado real de la tienda) → marcarlo para un repaso de 2 min con Iván (o un pedido de prueba).

## 🔴 26/12/2026 — CAUSA DE QUE TELEGRAM Y LOS MOTORES ESTÉN PARADOS (comprobado en vivo)
- Desde el lunes 21/12 (entre las 14:17 y las 18:27 de Madrid) GitHub dejó de ejecutar los motores programados en TODOS los repositorios de la cuenta. Último latido de YARVIS: 21/12. Por eso ningún bot de Telegram escribe desde el lunes.
- Visto en GitHub: en YARVIS y sports-edge sale «GitHub Actions is not currently enabled on this repository»; en el resto el historial de ejecuciones aparece vacío (0 ejecuciones) y no hay ninguna ejecución programada desde el 21/12, aunque los motores figuran «active». La facturación está en 0 $ (no es un problema de pago).
- Lectura más probable (pendiente de que GitHub lo confirme): GitHub ha limitado Actions en la cuenta por uso muy intenso (miles de ejecuciones, bots «siempre escuchando»). Los códigos, datos y webs están intactos.
- `[TÚ]` Mirar en el correo de la cuenta de GitHub si hay un aviso de GitHub del 21/12 y escribir a GitHub Support (mensaje preparado por Claude).
- `[TÚ]` Pulsar/autorizar «Enable Actions on this repository» en YARVIS y sports-edge.
- `[EQUIPO]` Pasar los bots de Telegram y los motores críticos a Cloudflare Workers (gratis, pensado para estar 24 h), dejando GitHub solo para publicar las webs. Así el sistema no depende de un único proveedor.
- Tareas programadas de Claude: «Turno continuo 24 h» y «Reactivar conversaciones» están apagadas desde el 21/12 (se desactivaron solas al alcanzar el límite de uso). Siguen activas: DPF wish4, DPF InterestPrint y mejora diaria de LotoPulse.
