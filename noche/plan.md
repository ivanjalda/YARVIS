# Turno de noche Community16 — plan y estado

Objetivo principal: **vender y cobrar**. Cada mejora de esta noche debe acercar a un negocio a su primera venta o suscripción cobrada.
Dueño: no programador, habla español. Todo lo que se le escriba, en español sencillo y positivo.

## Reglas fijas
- Un negocio = su repositorio. No mezclar productos, imágenes, logos, textos, precios ni automatizaciones entre negocios.
- PROHIBIDO sin autorización: precios, Stripe (crear/cambiar productos o enlaces de pago), pagos, credenciales, borrar datos o repositorios, comprar o contratar algo, abrir cuentas, publicar en nombre del dueño fuera de las automatizaciones ya aprobadas. Esto se apunta en `noche/autorizaciones.md` y se sigue con lo demás.
- Se puede integrar directamente (fusionar a la rama principal) un cambio que solo toque la web pública (textos, diseño, SEO, accesibilidad, velocidad, páginas nuevas sin cobro), después de comprobar que el código compila, que no se rompe ningún enlace interno y que la web se ve a todo lo ancho, en inglés y en español.
- Cambios en motores, automatizaciones o publicación: rama + PR, pruebas en seco, y fusionar solo si las pruebas pasan y no toca nada prohibido.
- Nunca inventar datos, opiniones de clientes, cifras ni precios.
- Aurora Alma (salud mental): solo revisión de seguridad (teléfonos de crisis visibles, derivación a ayuda humana, sin diagnósticos). Nada de recoger datos sin consentimiento. El asistente no se abre al público.
- VisaGlobo: solo vías legales. Nada de matrimonios por papeles ni trucos para saltarse la ley.

## Órdenes del dueño (06/12/2026, 22:11)
El dueño quiere que todo funcione solo. Para esta noche:
- **Atención al cliente:** chat en cada web que vende, en inglés y español, que responde dudas, tallas, envíos, plazos y estado del pedido. Lo que no sepa resolver se pasa a Telegram. Reembolsos y devoluciones: solo se preparan y se apuntan en autorizaciones.md; no se ejecutan.
- **Pedidos:** revisar y probar EN SECO (sin pedidos reales ni pagos) el camino pago → proveedor → envío → correo al cliente → aviso a Telegram en DAZMOND y DAZ Premium Fit, y arreglar el código que falle. Activar envíos reales a proveedores o cambiar cómo se paga a un proveedor queda en autorizaciones.md.
- **Precios:** el dueño quiere precios bajos y competitivos. Calcular para cada tienda una propuesta con suelo (coste + envío + comisión de Stripe + 5 % devoluciones + al menos 10 % de beneficio) y dejarla en autorizaciones.md, lista para aplicar con un sí. No cambiar precios ni Stripe esta noche.
- **Limpieza:** ocultar o archivar de forma reversible lo que no sirve y desactivar automatizaciones duplicadas o rotas. Nunca borrar datos de clientes, pedidos, productos o cobros.

## Órdenes del dueño (06/12/2026, 22:49)
- País principal: EE. UU. La empresa es americana y el objetivo es facturar lo suficiente para que el dueño vuelva a vivir en Miami en enero. Prioridad: vender en EE. UU. y entrar en las grandes tiendas (Walmart, Target, Whole Foods, Amazon y más): punto 18 de la cola.

## Órdenes del dueño (06/12/2026, 22:18)
- **No inventar: leer antes de tocar.** Antes de cambiar un negocio, leer lo que ya existe en su repositorio (README, GUIA, LEEME, MEJORAS, yarvis/negocio.json, yarvis/estado.json, docs y scripts) y en memoria-yarvis. Usar esos datos; nada de inventar nombres, precios, cuentas ni funciones.
- **Correo:** el principal es community16jalda@gmail.com. Las redes y correos que cada negocio YA tiene (ver los secretos y archivos de su repositorio) se mantienen tal cual; los social@ nuevos son solo para las redes que falten. Todos los correos de marca reenvían ahí (reenvío de Cloudflare). Ya activos:
  dazmond.com: support@, social@, orders@, info@, contact@ · dazperformance.com: social@ · dazpremiumfit.com: info@, social@ · equityintrinsic.com: redes@, contacto@ · lotopulse.com: redes@ · nexusterminalalerts.com: contacto@, social@ · realtribu.com: hola@, social@ · singvoz.com: hola@, social@ · sportevlab.com: pronosticos@, contacto@ · studyanalytic.com: redes@, contacto@ · valmontco.com: info@, social@ · promozia.com, nichopro.com, linguaturbo.com, visaglobo.com, auroraalma.com: info@, social@.
  Para abrir redes y plataformas de cada marca se usa su social@ (o redes@). En avisos legales y contacto de cada web, su info@/contacto@.
- **Suscripción en todas las webs:** cada web tiene su sección de suscripción con parte GRATIS (registro con correo, contenido o alertas básicas) y parte DE PAGO (Premium). El botón de pago usa solo enlaces de Stripe que ya existan en ese repositorio; si no hay, se deja la sección lista con «Próximamente» y se apunta en autorizaciones.md el producto y precio propuestos.
- **Telegram personal por usuario** (no solo canal colectivo) en los negocios que lo necesitan: SportEVLab, Nexus Terminal, Equity Intrinsic, LotoPulse, Study Analytic, LinguaTurbo, VisaGlobo, NichoPro, Promozia, DAZ Performance y Aurora Alma (este último solo tras la revisión de seguridad). Cada suscriptor abre el bot de su marca con un enlace personal (t.me/<bot>?start=<código>) y recibe sus avisos en privado según su plan gratis o de pago. Los datos de los usuarios (correo, chat de Telegram, plan) NUNCA se guardan en un repositorio público: van en almacenamiento privado (Firebase o Cloudflare, donde el negocio ya lo use). Si un negocio no tiene bot propio, apuntar en autorizaciones.md que hay que crearlo con @BotFather.

## Conversaciones de Claude por negocio
El dueño puede pegar en la conversación de cada negocio un mensaje para que trabaje en paralelo con el turno continuo. Para no pisarse: quien empiece un negocio lo marca en la cola como «en curso (turno)» o «en curso (conversación)», y nadie toca un negocio que otro tiene «en curso». Al acabar, se marca «hecho» y se anota en el registro.

## Panel maestro e informe final
- Al terminar cada turno, actualizar el Panel maestro (hoja de Claude: https://claude.ai/artifact/Mi1sS9Tj2cuD2DA23ZKCis, pestañas «Negocios» y «Repositorios») con el estado real comprobado de cada negocio: dominio, cobro, suscripción gratis y de pago, Telegram personal, redes, Bing, Amazon, conexión con YARVIS, revisiones/reparaciones/crecimiento automático y siguiente acción. Si la herramienta de hojas no está disponible, dejar el mismo cuadro en `noche/panel.md`.
- El dueño NO quiere informes parciales: solo un informe final cuando todo esté activo, comprobado y funcionando. Cuando la cola entera esté «hecho» y comprobada, escribir `noche/INFORME-FINAL.md` en español sencillo: qué se hizo, qué está activo, qué se comprobó y la lista única de autorizaciones que quedan.

## Lista de comprobación por negocio (orientada a ventas)
1. La web carga en su dominio, con candado, a todo lo ancho, en móvil y ordenador, en inglés y español.
2. Arriba del todo se entiende en 5 segundos qué vende, para quién y cuánto cuesta.
3. Botón de compra/suscripción visible usando SOLO enlaces de Stripe que ya existan. Si no hay cobro, apuntar en autorizaciones qué producto y precio proponer.
4. Confianza: aviso legal, privacidad, contacto, empresa Community16 LLC, sin promesas falsas.
5. SEO: título, descripción, datos para Google, mapa del sitio, sin enlaces rotos.
6. Captación: textos y plan de publicaciones para sus redes (Meta, TikTok, YouTube, Pinterest) y plataformas externas (Bing, Pinterest, Amazon si aplica); las cuentas que falten van a autorizaciones.
7. **La mejor web del mundo en su sector:** compararla con las 3 mejores webs de la competencia en EE. UU. y España (diseño, velocidad, claridad de la oferta, confianza, facilidad de compra) y copiar lo que hacen mejor, mejorándolo. Diseño premium a todo lo ancho, rápido en móvil, fotos y textos impecables, y un llamado a la acción claro en cada pantalla.
8. **Kit de empresa completa** (dejarlo preparado en `noche/kits/<negocio>.md`, sin abrir cuentas):
   - Correo de marca propuesto (p. ej. hola@dominio), para crear gratis con el reenvío de correo de Cloudflare hacia el Gmail del dueño. Va a autorizaciones.md.
   - Nombre de usuario comprobado y libre (si se puede ver) para Instagram, Facebook, TikTok, YouTube, Pinterest y X; biografía en inglés y español; foto de perfil y portada con el logo.
   - Alta en buscadores y plataformas: Google Search Console, Bing Webmaster Tools, Bing Places o Google Business si aplica, Pinterest, y Amazon o marketplaces si el negocio vende productos o libros.
   - Foros y comunidades donde está su cliente (Reddit, Quora, foros del sector), con un plan para aportar valor sin hacer spam.
   - Todo lo que requiera abrir una cuenta a su nombre va a autorizaciones.md, agrupado por negocio.
9. Anotar aquí el resultado en una línea y la siguiente acción.

## Cola (en este orden; 2 negocios por turno; cada negocio se repite en vueltas sucesivas hasta ser el mejor de su sector)
| # | Negocio | Repositorio | Estado |
|---|---|---|---|
| 0 | Revisar y fusionar las 5 PR «publicacion-automatica-veto» (DAZMOND, DAZ Premium Fit, DAZ Performance, Valmont, Promozia). Valmont = PR #2 y DAZ Performance = PR #2 ya terminadas. OJO en DAZ Performance: el cambio hace que meta_publisher.py envíe a un chat de Telegram escrito en el código en vez de usar el secreto TELEGRAM_CHAT_ID; devolverlo al secreto antes de fusionar. Promozia = PR #2 terminada; tras fusionarla, rehacer también assets/og.png (imagen al compartir la web) con la marca Promozia. DAZ Premium Fit = PR #2 terminada. DAZMOND = PR #4 terminada (no confundir con la PR #1 antigua, que sigue sin integrar). Tras fusionar las 5, en el yarvis/negocio.json de cada una cambiar "publicar_redes" de "pedir_permiso" a "auto_con_veto" (nueva regla del dueño) | varios | a medias: hecho (DAZMOND comprobado a las 22:55: PR #4 ya fusionada y publicar_redes = auto_con_veto) |
| 0b | Pedidos de principio a fin en DAZMOND y DAZ Premium Fit: prueba en seco y arreglos | dazmond-store, dazpremiumfit-store | a medias: DAZ Premium Fit hecho (PR #3 fusionada); DAZMOND sin acceso al repositorio |
| 0c | Chat de atención al cliente (empezar por DAZMOND, DAZ Premium Fit, DAZ Performance, Valmont) | varios | pendiente |
| 0d | Propuesta de precios con suelo de beneficio para DAZMOND y DAZ Premium Fit | dazmond-store, dazpremiumfit-store | pendiente |
| 1 | DAZ Performance — ofrecer coaching personalizado de entrenamiento y nutrición | DAZ-Premium-Fit-Performance | en curso (conversación) — también la parte de DAZ Performance de 0c (chat de atención) |
| 2 | DAZMOND — catálogos 1.631→1.190 conservando los 2 chalecos; aviso de Google Merchant | dazmond-store | en curso (conversación) — también las partes de DAZMOND de 0, 0b, 0c y 0d |
| 3 | DAZ Premium Fit | dazpremiumfit-store | pendiente |
| 4 | Valmont & Co. | Vamont-Academy | pendiente |
| 5 | Nexus Terminal | nexus-terminal (+ nexus-market-scanner) | en curso (conversación) |
| 6 | Equity Intrinsic | equity-intelligence | pendiente |
| 7 | RealTribu | Quedarpara.com | hecho (conversación) — web lista para abrir; faltan clave del bot y redes (autorizaciones) |
| 8 | SportEVLab | sports-edge | en curso (conversación) |
| 9 | SingVoz | Talento-Vocal | hecho (conversación, 06/12 23:00) — vuelve a la cola para la siguiente vuelta |
| 10 | Study Analytic | EXAM-ANALITICS | hecho (conversación; quedan autorizaciones) |
| 11 | Promozia | Rastreador-de-Precios | en curso (conversación) |
| 12 | NichoPro | Negocios-An-lisis-y-Predicci-n | en curso (conversación) |
| 13 | LinguaTurbo | Aprende-Idiomas | en curso (conversación) |
| 14 | VisaGlobo | Visados | en curso (conversación) |
| 15 | LotoPulse | LotoLab | pendiente |
| 16 | Aurora Alma (solo seguridad) | Psicologo-NO-TE-QUITES-LA-VIDA | en curso (conversación) |
| 17 | Agente-Tiendas — retirar lo de Shopify (sus tareas ya están pausadas) y convertirlo en el motor compartido de productos ganadores: mide demanda real, competencia, coste total, margen neto tras envío, Stripe y devoluciones, disponibilidad del proveedor y diferenciación; marca cada dato como «real» o «estimación» con su fuente; primero sirve a DAZMOND y DAZ Premium Fit (cada uno con sus datos por separado) y después alimenta a Promozia | agente-tiendas | en curso (conversación) |
| 18 | Grandes tiendas de EE. UU. — preparar la entrada de los productos físicos (DAZMOND, DAZ Premium Fit y los que encajen) en Walmart Marketplace, Target Plus, Amazon y otras (Whole Foods solo para suplementos/alimentación, vía su programa de proveedores locales o distribuidor): requisitos reales de cada una con su fuente (empresa de EE. UU., EIN, códigos UPC/GS1, seguro de responsabilidad, envío y devoluciones en EE. UU.), qué cumple ya Community16 LLC y qué falta; fichas y catálogo de cada marca por separado listos para subir; todo alta, pago o contrato va a autorizaciones.md | (YARVIS) | pendiente |

## Registro de la noche
(cada turno añade aquí: hora · negocio · qué se hizo · enlaces de PR · siguiente acción)
- 22:20 · DAZ Performance · PR de redes con veto revisada; devuelto el chat de Telegram al secreto TELEGRAM_CHAT_ID; compila y 15 pruebas OK; fusionada; negocio.json → auto_con_veto · https://github.com/ivanjalda/DAZ-Premium-Fit-Performance/pull/2 · siguiente: volver a subir cloudflare/worker.js (autorizaciones)
- 22:20 · Valmont · PR de redes con veto revisada (compila, sin precios/Stripe/llaves); fusionada; negocio.json → auto_con_veto · https://github.com/ivanjalda/Vamont-Academy/pull/2 · siguiente: punto 4 de la cola
- 22:20 · Promozia · PR de redes con veto fusionada (7 pruebas OK); nueva imagen para compartir (og.png) con la marca Promozia y revisión de salud que acepta «Promozia»; negocio.json → auto_con_veto · https://github.com/ivanjalda/Rastreador-de-Precios/pull/2 · https://github.com/ivanjalda/Rastreador-de-Precios/pull/3 · siguiente: punto 11 de la cola
- 22:30 · DAZ Premium Fit · PR de redes con veto fusionada (6 pruebas OK); negocio.json → auto_con_veto · https://github.com/ivanjalda/dazpremiumfit-store/pull/2 · Pedidos en seco: arreglado el riesgo de pedir dos veces al taller y añadido correo de confirmación al cliente (3 pruebas OK) · https://github.com/ivanjalda/dazpremiumfit-store/pull/3 (abierta, espera tu sí porque empieza a escribir a clientes reales) · siguiente: 0c chat de atención
- 22:30 · DAZMOND · sin hacer: el repositorio dazmond-store no está conectado a este turno automático · siguiente: conectarlo (autorizaciones) y repetir 0 (PR #4) y 0b
22:55 · DAZMOND · Telegram con mensajes sin sentido y repetidos: en el chat del bot había 367 avisos «Diseño … convertido en 0 productos ()» (scripts/design_factory.py, uno por diseño sin prendas nuevas) y 30 «Catálogo es/en … N con fotos repetidas» (scripts/feeds_and_pages.py, cada hora). Arreglado: el aviso de diseño solo sale si se crearon prendas y en español claro; el de catálogos explica el problema en español; filtro general en dz_common.notify que no envía avisos vacíos ni el mismo aviso dos veces en 24 h (prueba en seco OK) · ivanjalda/dazmond-store#6 fusionada · siguiente: comprobar el chat tras la próxima «Tienda cada hora» y seguir con 0b (pedidos en seco)
22:55 · Directores · los 15 director-yarvis.yml están activos (cada 3 h, minuto 11) y escribieron yarvis/estado.json a las 20:16 UTC; su primera ejecución programada aún no ha salido. El director de DAZMOND es director.yml (último informe 15:46 UTC). coordinar_directores (motor.py) corre cada 3 h y solo avisa de problemas nuevos o resueltos · siguiente: comprobar a las 00:11 UTC que todos se actualizan
22:55 · Telegram de los demás · DAZ Performance y Nexus Terminal: sin repeticiones ni mensajes vacíos. DAZ Premium Fit: el vigilante manda un aviso por cada tanda de piezas ocultas («he corregido solo…»); se pasará al informe del día · siguiente: punto 3 de la cola
- 22:45 · Study Analytic · Portada nueva orientada a la venta («Aprueba sabiendo qué va a caer», botón gratis + Premium 5 €/mes con el enlace de Stripe que ya existía, cifras reales: 94 pruebas, 919 exámenes, 35.667 preguntas); planes Gratis/Premium con lo que de verdad incluye; chat de atención ES/EN (Premium, cálculo del %, cancelar, pagos, devoluciones, privacidad → pasa a contacto@); cabecera sin desbordes de 390 a 1920 px en ES/EN; candado HTTPS forzado en GitHub Pages; datos para Google del producto Premium; botón «Conectar Telegram» en Mi espacio (muy pronto) y bot personal preparado en cloudflare/telegram-worker.js; negocio.json actualizado; kit en noche/kits/study-analytic.md; Panel maestro fila 13 actualizada · web fusionada directo a main (compila, sin enlaces rotos) · motores en https://github.com/ivanjalda/EXAM-ANALITICS/pull/2 (pruebas en seco OK; la fusión necesita tu sí) · siguiente: crear el bot y abrir redes (autorizaciones)
- 22:55 · RealTribu · web lista para abrir: oferta clara arriba (Gratis + Premium 5 €/mes con el enlace de Stripe que ya existía), cómo funciona, seguridad, preguntas frecuentes (también para Google), cabecera arreglada en móvil, ES/EN a todo lo ancho; Premium solo promete lo que existe (se quitó «sello verificado» y «planes exclusivos»; se crearon «modo incógnito» y «quién quiere quedar contigo» + regla de seguridad en Firebase); asistente de ayuda con Telegram e incógnito; ficha yarvis/negocio.json al dominio realtribu.com; kit en noche/kits/realtribu.md; Panel maestro actualizado · https://github.com/ivanjalda/Quedarpara.com/commit/bf6647f · siguiente: clave del bot y redes con social@ (autorizaciones)
- 22:45 · DAZ Premium Fit · PR #3 de pedidos (sin duplicados al taller + correo de confirmación al cliente) fusionada · https://github.com/ivanjalda/dazpremiumfit-store/pull/3 · siguiente: vigilar el primer pedido real y el correo en Telegram
- 23:00 · SingVoz · (conversación) web comprobada en vivo en https://singvoz.com con candado, a todo lo ancho, ES/EN, móvil sin desbordes: oferta arriba (Gratis / PRO 2,99 €/mes + botón directo al enlace de Stripe existente), «Cómo funciona PRO en 3 pasos», barra PRO flotante para quien no es PRO, plan PRO con la biblioteca de 1000+ canciones, chat de atención con «Escribir al equipo» → hola@singvoz.com, contacto y aviso legal con hola@singvoz.com; imágenes de marca para redes (avatar, banner YouTube, cabecera); motores de revisión, reparación, mejora diaria, biblioteca y director YARVIS activos; Google Search Console verificado y aviso diario a Bing (IndexNow) · commits c176f9a y 0b623c9 en Talento-Vocal · kit en noche/kits/singvoz.md · siguiente: abrir TikTok/YouTube/Pinterest con social@singvoz.com y renombrar el producto de Stripe a SingVoz (autorizaciones)
