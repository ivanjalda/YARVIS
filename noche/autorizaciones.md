# Autorizaciones pendientes — una sola lista para hacerla de una vez

Ordenada de mayor a menor impacto en ventas. Sin repetidos: lo que se hace igual en varios negocios va en una sola línea.
Cada línea: **qué** · por qué ayuda a vender · **qué haces tú** (o la frase exacta que me dices).
Lo que pide contraseña, código del móvil o captcha lo pones tú; el resto lo hago yo en tu Chrome.
Revisada el 07/12/2026 a las 04:30.

## 1. Lo que hoy impide cobrar o vender

1. **SportEVLab · fusionar la PR #2** (ivanjalda/sports-edge#2) · desde el 4/12 los canales de Telegram reciben los pronósticos de la mañana una y otra vez cada 10 minutos y eso espanta suscriptores · di «fusiona la PR 2 de SportEVLab».
2. **DAZMOND · arreglar Google Merchant Center** · ahora Google no enseña ningún producto · di «arregla Merchant Center de DAZMOND»: (1) desconectar la app de la tienda Shopify antigua (2.615 productos rechazados), (2) quitar PayPal de los métodos de pago, (3) envío gratis, origen New Mexico y EE. UU., (4) la misma política de devoluciones que la web, (5) pedir la revisión.
3. **DAZ Premium Fit · tarjeta en wish4 → Billing** · sin ella, cuando alguien compre un suplemento no se puede pedir al proveedor (solo se cobra cuando hay venta) · añádela tú en wish4 → Billing.
4. **Crear los enlaces de pago que faltan en Stripe** (sin ellos esos planes no cobran) · di «sí a todos los enlaces de pago nuevos» o elige:
   - Equity Intrinsic Premium · 5 €/mes (hoy no hay ningún enlace real).
   - LotoPulse Premium · propuesta nueva del 07/12 (3 $/mes, que es lo que hoy tiene el producto de Stripe, transmite poco valor): **7,99 $/mes**, **anual 59,99 $** (casi 4 meses gratis) y nivel superior **«Pro» 14,99 $/mes (119,99 $/año)** con Telegram personal, todas las loterías (México cuando haya fuente) y descarga del historial. Referencias reales de la App Store (07/12): Powerball Statistics Generator Pro 7,99 $/mes; Lucky Picks Premium 4,99 $/mes o 39,99 $/año y Premium Plus 24,99 $/mes (199,99 $/año); Powerball Observer 2,99 $/mes; Lotto Craft 0,99 $/mes; Lotto Champ y Lottery Defeated, unos 197 $ de pago único. Si dices sí, se crean los precios nuevos en Stripe (el de 3 $ queda archivado, nada se borra) y se cambia la web; mientras tanto la web dice 3 $ «lista de espera», sin cobrar.
   - Valmont · «EL PULSO DE VALMONT» y «THE VALMONT INSIDER» · 9,99 $/mes (precio que ya está en sus datos).
   - VisaGlobo Premium · propuesta nueva del 07/12: **12,99 $/mes (11,99 €)**, **anual 99 $ (89 €)** y **Premium Plus 24,99 $/mes (22,99 €)**; sustituye a los 5 €/mes (estudio en la línea «VisaGlobo · precio» al final).
   - Promozia Premium · 4,99 €/mes.
   - LinguaTurbo Premium · 12,99 $/mes o 89 $/año (11,99 €/mes o 79 €/año en España) y LinguaTurbo Exam Pro 129 $ (6 meses, pago único) · sustituye a la propuesta antigua de 4,99 €; estudio de precios en la línea «LinguaTurbo · precio de la suscripción» al final de esta lista.
   - DAZMOND «Círculo Privé» · propuesta nueva del 07/12 (sustituye a los 4,99 $/mes, que transmiten poco valor): **29,95 $/mes que se devuelven enteros como saldo para gastar en la tienda** + 15 % en cada compra + lanzamientos 48 h antes; **anual 299 $** (dos meses gratis); y nivel superior **«Maison» 79 $/mes** (79 $ de saldo + 20 %). Referencias reales: Mott & Bow, 40 $/mes devueltos como saldo + 15 %; JustFab VIP, 49,95 $/mes en saldo; Fabletics VIP, 59,95-69,95 $/mes con crédito. Si dices sí, se programa el saldo en la tienda y se crean los productos en Stripe solo con tu permiso.
5. **Precios en dólares para EE. UU.** (el cliente de EE. UU. compra más si ve su moneda) · di «sí a los precios en dólares»: RealTribu 5,99 $, SingVoz 2,99 $, Equity Intrinsic 5,99 $, NichoPro 5 $ al mes (VisaGlobo: ver su propuesta nueva en el punto 4).
6. **Nombres y páginas de vuelta en Stripe** (que el cliente vea la misma marca al pagar; sin tocar precios) · di «sí a los arreglos de nombre de Stripe»:
   - SingVoz: «Talento Vocal PRO» → «SingVoz PRO», con el logo nuevo.
   - Study Analytic: «Exam Analytics Premium» → «Study Analytic Premium» y vuelta a studyanalytic.com.
   - NichoPro: «Predecir Negocios Premium» → «NichoPro Premium» y vuelta a nichopro.com.
   - Nexus Terminal: vuelta a «Mi espacio».
7. **Activar Premium solo al pagar** (aviso automático de Stripe: el cliente ve su plan al momento y quien no paga no entra) en Nexus Terminal, Study Analytic, Equity Intrinsic y LinguaTurbo · di «sí a los avisos de pago de Stripe» (la clave de solo lectura va en Cloudflare, nunca en el repositorio).
8. **Precios bajos con suelo de beneficio** (suelo = coste + envío + Stripe + 5 % devoluciones + 10 % de beneficio) · di «aplica los precios»:
   - DAZMOND: 718 piezas bajan y 406 suben porque hoy se venden por debajo del suelo (dazmond-store/yarvis/propuestas/precios_suelo.csv).
   - DAZ Premium Fit: 52 productos, unos 3 $ menos de media (noche/precios/dazpremiumfit.csv).
   - Incluye los 82 productos de DAZMOND y 10 de DAZ Premium Fit que el motor de productos ganadores marca por debajo del 10 % de beneficio.
9. **Promozia · altas de afiliados** (su fuente principal de ingresos) · date de alta con info@promozia.com en Amazon Afiliados España, Amazon Associates EE. UU., eBay Partner Network, Awin y Booking.com, y pásame cada etiqueta.

## 2. Mejoras ya probadas que solo esperan tu sí (di «fusiona todas las PR pendientes»)

10. SportEVLab PR #3 · Telegram personal (gratis 3 pronósticos, Premium todos) y lista privada de socios.
11. Study Analytic PR #2 · cifra real de preguntas (35.667) y bot personal preparado; ya puesta al día y su generador no deshace el arreglo del móvil ni el SAT (turno 10:35).
12. RealTribu PR #2 · 54 páginas de ciudad renovadas cada día y Premium activo a los 10 minutos del pago.
13. SingVoz PR #2 · 16 guías de búsqueda renovadas cada día y avisadas a Google y Bing.
14. Aurora Alma PR #2 · revisión de seguridad diaria (si falta un teléfono de crisis, vuelve sola a la versión segura).
- También Promozia PR #5 · 20 páginas de búsqueda de EE. UU. que se renuevan solas (11 pruebas OK).
- También DAZMOND PR #1 · oculta, sin borrar, 38 piezas cuyo taller no recibe pedidos automáticos (las que sí se fabrican siguen a la venta).
- También Promozia PR #6 · «Comparar precio en Amazon» en cada oferta de las 20 páginas de EE. UU.; cobra comisión en cuanto pongas tu etiqueta de Amazon Associates (punto 9) en data/affiliate.json (6+7 pruebas OK).

## 3. Interruptores de un clic

15. **DAZMOND · correo «hemos recibido tu pedido»** (probado, está apagado) · di «enciende la confirmación de pedidos de DAZMOND».
16. **DAZ Premium Fit · aviso de envío de Printify al cliente** (número de seguimiento automático) · di «sí, que Printify avise».
17. **DAZMOND · reparar 93 fichas** (86 nombres únicos, fotos extra en 22, 7 guías de tallas) · di «aplica la reparación de las 93».
18. **Agente-Tiendas · copiar la lista de productos ganadores aprobada a cada tienda** (solo el archivo yarvis/ganadores.json de cada una; no toca precios ni productos) · di «sí, que YARVIS copie la lista aprobada a cada tienda».
19. **Study Analytic · pausar la habilidad de YARVIS que reescribe su portada** (para que no deshaga el arreglo del móvil) · di «pausa la habilidad de móvil de Study Analytic».

## 4. Telegram de cada negocio (una sola sesión con @BotFather)

20. **Crear los bots que faltan** con @BotFather → /newbot y pasarme cada token: Study Analytic, Promozia, LotoPulse, Equity Intrinsic, Nexus Terminal, LinguaTurbo, NichoPro, VisaGlobo y Aurora Alma (este queda cerrado hasta pasar su revisión de seguridad). Con cada bot, cada suscriptor recibe sus avisos en privado.
21. **Valmont · token nuevo** (el actual da error 401: no te llegan avisos ni el botón 🚫) · @BotFather → /token → bot de Valmont → pégalo en Vamont-Academy → Settings → Secrets → TELEGRAM_BOT_TOKEN.
22. **RealTribu · guardar el token de @RealTribuBot** en Quedarpara.com → Settings → Secrets → TELEGRAM_TOKEN; luego realtribu.com → Mi cuenta → Conectar Telegram.
23. **Equity Intrinsic · renombrar en @BotFather el bot de avisos** para que diga «Equity Intrinsic».
24. **Encender los servicios gratis de Cloudflare** (bots personales y chat de la web → tu Telegram) · di «sí a todos los servicios de Cloudflare»: DAZ Performance (volver a subir worker.js), VisaGlobo, LinguaTurbo, Study Analytic, Equity Intrinsic, Nexus Terminal, NichoPro y Promozia, más los puentes de chat de DAZMOND, SingVoz, Valmont y SportEVLab.
25. **Claves que pegas tú en GitHub** (yo te guío; nunca las escribo):
    - NichoPro: BREVO_API_KEY, BREVO_SENDER (info@nichopro.com), STRIPE_KEY (restringida, solo lectura) y TELEGRAM_OWNER_CHAT (tu número de chat).
    - Study Analytic y LinguaTurbo: GEMINI_API_KEY gratis (aistudio.google.com → Get API key).
    - VisaGlobo, cuando existan bot y redes: VISAGLOBO_BOT_TOKEN, OWNER_CHAT_ID, VETO_API, META_PAGE_ID, META_PAGE_TOKEN e IG_USER_ID.

## 5. Redes sociales y publicación automática

26. **SportEVLab · unir Instagram @sportevlab con la página de Facebook «Sport EV Lab»** (app de Instagram → Editar perfil → Página) y crear la llave de página de Meta que no caduca (te lo preparo en Chrome; tú pegas META_PAGE_TOKEN).
27. **Valmont · permiso de Threads y aprobación de la app de TikTok** · en las pantallas de Meta y TikTok, cuando me digas.
28. **TikTok automático** · DAZMOND: crear la app gratis en developers.tiktok.com con social@dazmond.com (di «crea la app de TikTok de DAZMOND»). DAZ Premium Fit: cuando llegue el correo de aprobación de «Community16 Studio», entra en dazpremiumfit.com/tiktok, pulsa «Continuar con TikTok» y pega el código como TIKTOK_AUTH_CODE.
29. **Abrir las redes que faltan** (tú pones contraseña, teléfono y código; biografías, fotos y portadas en noche/kits/<negocio>.md; después conecto la publicación con aviso y botón 🚫):
    - DAZMOND: YouTube y X (dazmondco) con social@dazmond.com.
    - DAZ Premium Fit: YouTube y X con social@dazpremiumfit.com.
    - DAZ Performance: TikTok, YouTube, X y Threads con social@dazperformance.com.
    - Valmont: YouTube y Pinterest de empresa con social@valmontco.com.
    - SportEVLab: TikTok, YouTube, Pinterest y X con contacto@sportevlab.com.
    - SingVoz: TikTok, YouTube y Pinterest (con el canal singvoz.com/feed.xml) con social@singvoz.com.
    - Nexus Terminal, NichoPro, Promozia, RealTribu y Aurora Alma: Instagram, Facebook, TikTok, YouTube, Pinterest y X con su social@.
    - Equity Intrinsic, Study Analytic y LotoPulse: las mismas 6 con su redes@.
    - LinguaTurbo: las 6 con social@linguaturbo.com.
    - VisaGlobo: las 6 con social@visaglobo.com, usuario visaglobo.oficial.
30. **Canales y grupos de Telegram** · SingVoz: canal privado PRO. VisaGlobo: 3 grupos por país (EE. UU., España y Australia) · créalos y añade el bot como administrador.

## 6. Buscadores

31. **Bing Webmaster Tools: importar desde Google en 1 clic** para SportEVLab, SingVoz, RealTribu, Study Analytic, LotoPulse, Equity Intrinsic, DAZ Performance, Nexus Terminal, LinguaTurbo, Valmont, NichoPro, Promozia, VisaGlobo y Aurora Alma · di «sí a Bing Webmaster en todas» con tu sesión de Microsoft abierta.
32. **Google Search Console** (verificación con un registro en Cloudflare) para Promozia, NichoPro, Nexus Terminal, VisaGlobo y Aurora Alma; en Valmont solo tienes que iniciar sesión · di «sí a Search Console en todas».
33. **VisaGlobo · Cloudflare Web Analytics** (visitas sin cookies) · di «sí».

## 7. Tiendas y plataformas externas

34. **Amazon** · DAZMOND: mira si hay cuenta de vendedor y dime el resultado. DAZ Premium Fit: dar de alta marca y primeros productos con tu sesión de Seller Central. Requisitos reales en noche/grandes-tiendas.md. Fichas y requisitos ya listos en noche/kits/dazmond-grandes-tiendas/ (42 piezas): para DAZMOND la mejor primera puerta es Amazon (plan Individual 0,99 $ por venta o Profesional 39,99 $/mes, que es el que pide la conexión con Printful), Brand Registry y muestras con etiqueta DAZMOND para fotos reales. Walmart y Target piden envío en 1 día o 24 h: hoy no encajan.
35. **Amazon KDP** (libros Kindle y papel) · Valmont y LinguaTurbo · alta de Community16 LLC con sus datos fiscales y tu sesión de Amazon; tú apruebas el precio de cada libro.
36. **Bing Shopping de DAZMOND** · decide si usa la cuenta de Microsoft Advertising de DAZ Premium Fit (empresa Community16 LLC) o una propia con social@dazmond.com.
37. **Plataformas donde está el cliente** (fichas listas en noche/kits/):
    - DAZ Performance: Thumbtack, Bark, Fiverr, perfil de empresa de Google, Reddit y Quora.
    - RealTribu: Product Hunt, AlternativeTo, BetaList, Eventbrite, Nextdoor y grupos de Facebook de Miami.
    - NichoPro: Product Hunt, Indie Hackers, AlternativeTo y boletín en Substack o Beehiiv.
    - VisaGlobo: Substack, Product Hunt, LinkedIn y Quora.
    - LinguaTurbo: Gumroad o Payhip, Teachers Pay Teachers, podcast en Spotify y Apple, AlternativeTo, Product Hunt y SaaSHub.
    - SingVoz y LotoPulse: Product Hunt, AlternativeTo y SaaSHub.
38. **Listas de correo gratis en Brevo** · DAZ Premium Fit (vuelve a conectar Brevo en los conectores de Claude con el permiso de formularios), Valmont y Aurora Alma · di «sí a las listas de Brevo».
39. **LotoPulse · reglas de Firebase** para favoritos y lista de espera · abre Firebase → lotopulse → Firestore → Reglas y te doy el texto.
40. **LinguaTurbo · «Entrar con Google»** · di «crea el acceso con Google de LinguaTurbo» con tu sesión de Google abierta.
41. **Agente-Tiendas · fuentes nuevas de demanda** · abrir AliExpress Portals y TikTok for Developers a nombre de Community16 LLC.

## 8. Decisiones de respuesta corta

42. DAZ Performance · ¿quito los enlaces a la tienda DAZ Premium Fit que quedan dentro de sus páginas y mensajes? («quítalos» o «déjalos»).
43. DAZ Performance · ¿existe un 5.º plan en Stripe? En el repositorio solo hay 4.
44. Valmont · ¿vuelven los anuncios de Nexus y Equity? Se quitaron por la regla de no mezclar negocios.
45. VisaGlobo · abogados y representantes: ¿gratis al principio, se les cobra o se les paga?
46. Aurora Alma · Premium a **9,99 $ al mes o 59,99 $ al año** (9,99 € / 59,99 € en España), con 7 días de prueba gratis y la ayuda en crisis siempre gratis. Sustituye a los 5 €: la competencia cobra 8–15 $ al mes (7 Cups, Wysa, Headspace, Calm; estudio en docs/ESTUDIO-PRECIOS-Y-COMPETENCIA.md) · di «sí a 9,99 $» o «déjalo en 5». Telegram personal y chat diario siguen cerrados hasta completar su revisión de seguridad.
47. SingVoz · apps en Google Play (25 $ una vez) y App Store (99 $/año): solo si decides pagarlas.
48. SportEVLab · IVA de la Unión Europea en la suscripción: consúltalo con tu gestor.
49. LotoPulse · México (Melate): no hay fuente oficial gratuita; queda fuera hasta tenerla (no se inventa nada).
51. DAZ Premium Fit · la foto de perfil de Instagram es el logo antiguo «DAZ» y en Pinterest y la web es el hexágono DPF. ¿La cambio en Instagram y Facebook por el hexágono DPF? («cámbiala»).
52. DAZ Premium Fit · Pinterest tiene el perfil perfecto pero 0 pines: los del catálogo salen cuando Pinterest lo apruebe. Para pines diarios automáticos con veto hace falta crear gratis una app en developers.pinterest.com con la cuenta de DPF («crea la app de Pinterest de DPF»).
62. DAZ Premium Fit · presencia total (punto 32): (a) la biografía del TikTok @dazpremiumfit es antigua y dice «With all the quality certificates», que no podemos demostrar: ¿la cambio por la nueva del kit? («cámbiala en TikTok»); (b) abrir con social@dazpremiumfit.com: canal de YouTube de marca, X, página de LinkedIn, canal de Telegram «DPF Club», Reddit y Quora; (c) vendedor en eBay y TikTok Shop y tienda de Meta con el catálogo que ya existe. Textos y nombres libres en noche/kits/dazpremiumfit.md («sí a la presencia de DPF»).
63. DAZ Premium Fit · mejoras de la comparativa con Gymshark, YoungLA y Alphalete que tocan pagos (noche/kits/dpf-competencia.md): (a) pagar todo el carrito en un solo paso y que la talla llegue sola al pago de Stripe; (b) reseñas reales de clientes en cada ficha con una app gratis de reseñas tras la primera venta (nunca inventadas); (c) puntos y recomienda a un amigo. Di «sí a la mejora a/b/c de DPF».
65. DAZ Premium Fit · precios de las suscripciones de suplementos (punto 34, noche/precios/dpf-suscripciones.md): creatina 29,99 $ (suscripción 26,99 $), electrolitos 27,99 $ (25,19 $), proteína whey 54,99 $ (49,49 $); 10 % por suscripción y 15 % con 2 o más productos. Hoy la suscripción de la proteína de chocolate pierde 1,18 $ por envío. Di «sí a los precios de suscripción de DPF».

## 9. Limpieza y seguridad

50. **Agente-Tiendas · borrar los secretos de Shopify** (SHOPIFY_STORE_DOMAIN, SHOPIFY_CLIENT_ID y SHOPIFY_CLIENT_SECRET) y desinstalar su app en Shopify · di «sí a la limpieza de Shopify».

## Hecho (se quita de la lista)

- ✅ RealTribu · PR #4 (correo de marca hola@realtribu.com en aviso legal y chat) · fusionada el 07/12 a las 10:20.
- ✅ Study Analytic · PR #3 (SAT y menú del móvil) y PR #4 (mapa del sitio de EE. UU.) · fusionadas el 07/12 a las 10:16.

- ✅ DAZ Premium Fit · PR #3 (no pagar dos veces al taller y correo de pedido) · fusionada el 06/12 a las 22:45.
- ✅ Promozia · PR #4 (Telegram personal) · fusionada.
- ✅ DAZMOND · conexión del repositorio · ya se trabaja en dazmond-store desde tu Chrome (PR #4 y PR #6 fusionadas el 06/12).
- ✅ DAZ Performance · PR #2 (redes con veto) · fusionada el 06/12 a las 22:20.


## Nuevas desde las 04:30 (sin ordenar todavía)

- Promozia · publicar la ficha en Product Hunt y AlternativeTo (gratis, cuenta con info@promozia.com) · llegan compradores de EE. UU. que buscan webs de cupones · ábrelas tú; los textos están en noche/kits/promozia.md.
- Promozia · subir la app a Google Play (cuenta de desarrollador de Google, pago único) y a Microsoft Store · la web ya es instalable; se empaqueta con PWABuilder · dime «sí a Google Play de Promozia» y lo preparo todo.
- Valmont · altas gratuitas en Google Play Books (Partner Center), Apple Books for Authors, Kobo Writing Life y Gumroad o Payhip · los libros aparecerían donde compra el cliente de EE. UU.; las fichas en inglés y español ya están listas en PLATAFORMAS.md del repositorio · entra con social@valmontco.com en cada una y dime «hecho»; los datos fiscales los pones tú.
- Valmont · cuentas de Reddit y Quora con social@valmontco.com · para responder dudas en las comunidades de inversión de EE. UU. con las respuestas ya preparadas en COMUNIDADES.md · crea el usuario y yo preparo cada respuesta.
- Valmont · al abrir YouTube, Pinterest, TikTok y X con social@valmontco.com, usar el nombre @valmontco (si está libre) y subir la foto de perfil y la portada ya hechas (valmontco.com/assets/redes/) · todas las redes con la misma imagen de marca · lo hago yo en cuanto entres en cada cuenta.
- Valmont · precios de las suscripciones (punto 34, estudio con Motley Fool 199 $/año, Morningstar 249 $/año, Seeking Alpha 299 $/año, Club Mr. Market 19 €/mes y OCU 17 €/mes): pasar «EL PULSO DE VALMONT» y «THE VALMONT INSIDER» de 9,99 $/mes a 19 $/mes o 149 $/año, y crear el nivel «Valmont Inner Circle» (las dos + todos los libros digitales) a 39 $/mes o 299 $/año · un precio así transmite calidad y el plan anual es lo que tienen 2 de cada 3 competidores · di «sí a los precios de Valmont» y creo los enlaces en Stripe y cambio la web.
- Valmont · altas en Hotmart, Udemy y Teachable (cursos en vídeo), página de LinkedIn, cuenta de X y canal de Telegram de alumnos con social@valmontco.com · las fichas ya están escritas en noche/kits/valmont.md · entra en cada una y yo relleno el resto.
- YARVIS · llaves gratis para el turno de respaldo (punto 20; ya corre cada hora con Gemini) · con estas llaves no se para cuando Gemini agote su cupo gratis, y el trabajo de revisar webs y preparar publicaciones sigue aunque Claude esté parado · en YARVIS → Settings → Secrets → Actions guarda, sin fecha de caducidad: GROQ_API_KEY (console.groq.com → API Keys), OPENROUTER_API_KEY (openrouter.ai → Keys), MISTRAL_API_KEY (console.mistral.ai → API Keys, plan gratis) y, de Cloudflare, CLOUDFLARE_ACCOUNT_ID (el número de tu cuenta) y CLOUDFLARE_AI_TOKEN (My Profile → API Tokens → plantilla «Workers AI»). Si alguna ya la guardaste para el motor, no la repitas.  Di «guíame con las llaves del respaldo» y te llevo paso a paso.

## Resumen para la mañana (turnos 07/12, 05:30 y 06:35) — hazlo en este orden y todo queda listo de una vez

La cola está toda «hecha»: lo que falta para vender depende ya solo de ti. Orden por dinero que entra antes:
1. **Di «fusiona la PR 2 de SportEVLab»** (punto 1): los suscriptores reciben mensajes repetidos cada 10 minutos.
2. **Di «arregla Merchant Center de DAZMOND»** (punto 2): Google no enseña ningún producto de la tienda.
3. **Tarjeta en wish4 → Billing de DAZ Premium Fit** (punto 3): sin ella no se puede servir un pedido de suplementos.
4. **Di «sí a todos los enlaces de pago nuevos»** (punto 4): 7 planes Premium que hoy no pueden cobrar.
5. **Di «aplica los precios»** (punto 8) y **«sí a los precios en dólares»** (punto 5): precio competitivo y en la moneda del cliente de EE. UU.
6. **Di «fusiona todas las PR pendientes»** (puntos 10–14, Promozia PR #5 y DAZMOND PR #1).
7. **Una sola sesión con @BotFather** (puntos 20–23) y **di «sí a todos los servicios de Cloudflare»** (punto 24): avisos personales de cada suscriptor.
8. **Promozia · altas de afiliados** (punto 9): su única forma de ganar dinero.
9. **Interruptores de un clic** (puntos 15–19), empezando por la confirmación de pedidos de DAZMOND.
10. **Di «sí a Bing Webmaster en todas» y «sí a Search Console en todas»** (puntos 31–32): DAZ Performance, Nexus Terminal, Equity Intrinsic y otras ya avisan a Bing cada día; con la cuenta de Bing verás qué páginas traen visitas.
11. **Redes que faltan** (puntos 26–30) y **plataformas** (puntos 34–41 y las «Nuevas desde las 04:30»).
12. **Llaves gratis del turno de respaldo** (última línea de «Nuevas desde las 04:30»): esta noche ya funciona con la llave de Groq que tenías; con las demás no se para nunca.
13. Decisiones cortas (puntos 42–49) y limpieza de Shopify (punto 50).

Sin autorizaciones nuevas en los turnos de las 05:30 y las 06:35.

Turno de las 07:20 (RealTribu y SingVoz, publicados): sin autorizaciones nuevas. El resumen de arriba sigue siendo el orden para la mañana; recuerda que la PR #2 de SingVoz (motor de guías) está dentro de «fusiona todas las PR pendientes».

Turno de las 08:40 (Equity Intrinsic y Valmont, publicados): **sin autorizaciones nuevas**. El resumen de arriba sigue siendo el orden para la mañana. Las 10 guías nuevas de Valmont usan los botones de pago que ya existían, así que no hace falta nada tuyo para que vendan; lo único que las ayudaría es el alta de Bing y Search Console (puntos 31 y 32) para ver qué guías traen visitas.

Turno de las 09:25 (Study Analytic y Promozia): **sin autorizaciones nuevas de cuentas o pagos**; 3 PR nuevas dentro de «fusiona todas las PR pendientes» (punto 6 del resumen): **Study Analytic PR #3 es la más urgente**, porque hoy un cliente que entra desde el móvil a cualquier página de exámenes de EE. UU. no ve nada más que el menú. Desde este turno el sistema no deja subir a main ni fusionar PR, por eso esperan tu sí (antes se fusionaba solo lo que era web). La PR #6 de Promozia empieza a dar dinero cuando hagas el alta de Amazon Associates EE. UU. (punto 9) y me pases la etiqueta.

Turno de las 10:35 (RealTribu y Study Analytic): **sin autorizaciones nuevas**. Publicado: RealTribu ya enseña su correo de marca en vez de tu Gmail, y en Study Analytic están en vivo la página del SAT y el arreglo del móvil (ya no hace falta tu sí para las PR #3 y #4). La PR #2 de Study Analytic quedó lista y segura para fusionar con «fusiona todas las PR pendientes» (punto 6 del resumen). El orden del «Resumen para la mañana» sigue igual.

Turno de las 11:20 (LotoPulse y NichoPro, publicados): **sin autorizaciones nuevas**. LotoPulse ya invita a crear la cuenta gratis desde «Números de hoy» y sus enlaces salen con imagen en redes; NichoPro enseña el aviso legal en inglés al cliente de EE. UU. El resumen de arriba sigue siendo el orden para la mañana; lo que más acercaría a LotoPulse y NichoPro a cobrar es el punto 4 (enlaces de pago Premium) y, para NichoPro, las claves de Brevo del boletín. Recordatorio: este turno automático no tiene acceso a dazmond-store; para que los turnos puedan tocar DAZMOND, pide en una conversación nueva de Claude que añada todos los repositorios del turno y que vuelva a crear esta tarea programada desde allí.

Turno de las 12:20 (SportEVLab y DAZ Performance, publicados): **sin autorizaciones nuevas**. SportEVLab ya publica cada día su Diario también en inglés para el cliente de EE. UU. (horas ET y cuotas americanas). En DAZ Performance, quien no tiene Telegram puede pedir la prueba gratis por correo: esos mensajes te llegan al Gmail desde social@dazperformance.com con el asunto «Prueba gratis 7 días - plan por correo» o «7-day free trial - plan by email»; contéstalos con su plan, porque cada uno es un posible cliente. El «Resumen para la mañana» de arriba sigue siendo el orden: lo primero, «fusiona la PR 2 de SportEVLab».

Turno de las 13:15 (VisaGlobo y LinguaTurbo, publicados): **sin autorizaciones nuevas**. VisaGlobo: sus 168 páginas «De [país] a [país]» y las fichas por país ya invitan a darse de alta gratis y llevan a la guía completa del destino; hay un índice nuevo de todas las guías con EE. UU. primero. LinguaTurbo: cada persona que crea su espacio gratis ya te puede llegar como correo a info@linguaturbo.com (antes no te enterabas). Para que esas altas reciban solas su Telegram personal, siguen valiendo los puntos 20 (bots) y 24 (Cloudflare) del resumen de arriba, que es el orden para la mañana.

Turno de las 14:15 (DAZ Performance y VisaGlobo, publicados): **sin autorizaciones nuevas**. DAZ Performance: el cliente de EE. UU. que entra con el móvil en inglés ya ve la portada, las 120 guías y el menú en inglés (antes, casi todo en español), y las páginas ya no se salen por los lados en el móvil. VisaGlobo: la portada ya enlaza al índice de todas las guías con EE. UU. primero. El «Resumen para la mañana» de arriba sigue siendo el orden: lo primero, «fusiona la PR 2 de SportEVLab»; para que DAZ Performance cobre más, lo que más ayuda es contestar los correos de «Prueba gratis 7 días» que te lleguen a social@dazperformance.com.

Turno de las 15:20 (Nexus Terminal y SingVoz, publicados): **sin autorizaciones nuevas**. Nexus Terminal: arriba de la portada ya se entiende qué vende, para quién y que Pro cuesta 5 €/mes, y el primer botón abre «Crear cuenta gratis». SingVoz: las 1.000 canciones de la biblioteca ya no prometen «gratis» (son de PRO): ahora invitan a PRO y llevan a Planes, y todas las páginas de canciones salen en inglés para el cliente de EE. UU. El «Resumen para la mañana» de arriba sigue siendo el orden; para SingVoz, lo que más ayuda es tu sí a su PR #2 (motor de guías, dentro de «fusiona todas las PR pendientes»).

Turno de las 16:15 (Equity Intrinsic y Valmont, publicados): **sin autorizaciones nuevas**. Equity Intrinsic: en las 102 páginas de empresas que llegan desde Google el botón principal salía en blanco; ahora se lee y lleva a «Crear cuenta gratis», a la ficha completa de esa empresa y a la lista de espera de Premium. Valmont: en el móvil el botón «Comprar» de cada libro ya se ve sin bajar, y el pie enseña info@valmontco.com en lugar de tu Gmail. El «Resumen para la mañana» de arriba sigue siendo el orden; para Equity Intrinsic lo que más ayuda es el enlace de pago de Premium (punto 4), porque ya tiene lista de espera.


Turno de las 17:15 (DAZ Premium Fit y Promozia, publicados): **sin autorizaciones nuevas**. DAZ Premium Fit: al elegir talla, la ficha y el carrito dicen qué talla marcar en la página de pago de Stripe (antes la pedía otra vez sin avisar). Promozia: el primer botón de la portada ya no promete alertas de Telegram que aún no existen; lleva al alta gratis. El resumen de arriba sigue siendo el orden para la mañana; lo que más ayuda a Promozia sigue siendo crear su bot (@BotFather) y darse de alta en afiliados de Amazon.

Turno de las 18:15 (LotoPulse y RealTribu, publicados): **sin autorizaciones nuevas**. LotoPulse: la página de aciertos ya invita a crear cuenta y a ver Premium. RealTribu: las páginas de planes Premium ya tienen botón «Hazte Premium» que abre el pago; en cuanto digas «sí a los precios en dólares» (punto 5) ese botón cobrará en dólares. El resumen de arriba sigue siendo el orden para la mañana.

- Nexus Terminal · motor intradía LISTO PARA TU SÍ (07/12, probado con la bolsa abierta): 25 de 25 activos con dato de hace 3 minutos, 8 señales en vivo (4 largas, 4 cortas), sin avisos. Nota honesta: de las 3 señales ya cerradas, 1 acertó (33 %; hace falta más del 40 % para empatar) y con tan pocas no demuestra nada. Con tu «sí» hago: (1) programar cada hora de lunes a viernes (13-21 UTC), (2) publicar vivo.json en la web pública y (3) cambiar la pantalla principal para mostrar estas señales en vez de las previsiones a 5 días, avisando siempre de que son datos gratis con minutos de retraso y que no está demostrada ventaja sobre el mercado.

## 10. Para encender los motores nuevos (puntos 21, 24, 26 y 27 · 07/12/2026)

Todo está ya programado y probado en seco. Nada se enciende sin tu sí.

53. **Almacén gratis de la analítica con permiso** (sin él no se mide nada): un servicio gratis de Cloudflare por web (LinguaTurbo, Nexus Terminal, VisaGlobo, Study Analytic, Equity Intrinsic, NichoPro, Promozia, SportEVLab, SingVoz, Valmont, LotoPulse y DAZ Performance) y, en RealTribu, una regla de Firestore que solo permita apuntar visitas anónimas · di «sí a la analítica en todas» con tu sesión de Cloudflare abierta; las claves las pegas tú.
54. **Tu chat privado de Telegram en cada negocio** (para el botón «🚫 No publicar», altas y previsión semanal): LinguaTurbo, Nexus Terminal, SportEVLab, SingVoz y Study Analytic; RealTribu y LotoPulse necesitan además su bot (ya en el punto 20) · di «sí, pon mi chat en todos».
55. **Llave de Meta que no caduca** (para publicar y medir qué funciona) en Equity Intrinsic, NichoPro, SportEVLab, SingVoz, Study Analytic, LotoPulse, Nexus Terminal y LinguaTurbo, y comprobar las de Valmont y DAZ Performance · se hace junto con el punto 29.
56. **Copia diaria de datos propios** (usuarios de Firebase y listas de Brevo) dentro del repositorio privado de cada negocio, para no depender de terceros · di «sí a las copias diarias».
57. **IA de respaldo** en los negocios que hoy solo usan Gemini (todo lo que escriban lo revisa Claude antes de publicar) · di «sí a las IA de respaldo».
58. **Listas de Brevo de cada negocio** para contar suscriptores: Valmont, NichoPro y Promozia · dime cuál es la lista de cada uno o di «créalas».
59. **Borrar dos ramas sobrantes** (no tienen nada útil): LotoLab «motores-viralidad-prediccion» y Visados «ivanjalda-patch-1» · di «borra las ramas sobrantes».
60. **Aurora Alma · revisión de seguridad del kit nuevo** antes de instalarlo (solo visitas anónimas tras aceptar, teléfonos de crisis siempre visibles y nada que explote el sufrimiento) · di «sí a revisar Aurora».
61. **Equity Intrinsic · enseñar la cartera de prueba en la web** (dinero ficticio, sin promesas): hoy el 83 % de sus compras va mejor que el S&P 500, pero son solo 6 semanas. Propuesta: mostrarla cuando haya 3 meses de datos, porque es un argumento honesto para vender Premium. Nexus Terminal NO (hoy pierde −17 % ficticio) · di «enséñala a los 3 meses» o «no».
- Equity Intrinsic · precio más alto en dólares (un precio muy bajo transmite desesperación): propuesta Premium 9,99 $ al mes (o 79 $ al año) en vez de 5,99 $; el gratis de empresa y veredicto se queda abierto. Para comparar: Alpha Spread y Finbox cobran más que eso. Hoy la web muestra 5 € y no cambia nada hasta tu sí · di «sí a 9,99 $» o «déjalo en 5,99 $».
- SportEVLab · fusionar también las PR #11, #12 y #13 (ivanjalda/sports-edge#11, #12 y #13; la #13: calibración pública de nuestras probabilidades en Estadísticas y vigilancia de enlaces rotos) · #11: la revisión diaria deja de salir en rojo por MotoGP fuera de temporada; #12: motor de embudo de ventas en tu panel (cuentas → Telegram personal → socios, con su cambio en 7 días) · di «fusiona todas las de SportEVLab».
- SportEVLab · fusionar también la PR #9 (ivanjalda/sports-edge#9) · motor 5: estudia cada día a Forebet, Covers y Dimers y aplica solo una mejora sin riesgo (la liga que más destacan sube a «Lo más buscado hoy») · di «fusiona la PR 9 de SportEVLab» (o «fusiona todas las de SportEVLab»).
- SportEVLab · fusionar también las PR #4 y #5 (ivanjalda/sports-edge#4 y #5) · #4: un solo publicador en Facebook e Instagram (imagen con el logo, gancho del motor de viralidad y tu botón «🚫 No publicar» en el bot Premium; sustituye al aviso de la PR #7, que usaba el bot de los canales y no podía leer el botón); #5: Bing lee cada día las 18 páginas «NFL/NBA… picks today» · van detrás de la #2 y la #3 · di «fusiona las PR 2, 3, 4 y 5 de SportEVLab».
- SportEVLab · precio (punto 34; un precio muy bajo transmite desesperación) · competencia real en EE. UU.: Action Network PRO 24,99 $/mes o 119,99 $/año, Dimers Pro 29,99 $/mes con 3 días gratis, Lines.com 29,95 $/mes con 7 días gratis, ScoresAndStats 45 $/mes o 350 $/año; tips.gg 15,99 $/mes · propuesta: Premium 14,99 $/mes (12,99 €/mes en Europa), anual 99 $ (99 € en Europa) y 7 días gratis de prueba; más adelante un nivel «Pro» con alertas de valor a 29,99 $/mes · son precios nuevos del mismo producto de Stripe: nada se cambia sin tu sí · di «sí al precio nuevo de SportEVLab» (o dime otro).
- SportEVLab · altas en plataformas de suscripciones (punto 32, fichas en noche/kits/sportevlab.md): Whop (donde más se compran suscripciones de pronósticos en EE. UU.), Product Hunt, AlternativeTo, SaaSHub, Indie Hackers, Substack (boletín semanal gratis con el historial) y Medium (artículos «cómo calculamos las probabilidades»), y catálogos de canales de Telegram (tgstat.com, telegramchannels.me) · todas gratis, con contacto@sportevlab.com; Claude rellena las fichas en tu Chrome y tú pones contraseña y código · di «sí a las plataformas de SportEVLab». G2 y Capterra no encajan (son de software para empresas).
- SportEVLab · avisos de socios: con la PR #3 te llega a tu Telegram personal cada nueva suscripción Premium y cada baja (solo eso, sin repetir), cuando actives tu Telegram personal en sportevlab.com/cuenta.html (punto 54).
- SingVoz · fusionar la PR #6 (ivanjalda/Talento-Vocal#6) · la publicación diaria con «🚫 No publicar» usa la imagen y los textos reales del día y no repite, y el estudio de la competencia pasa a diario con 4 competidores (Smule, BandLab, Singing Carrots y Yousician). Pruebas en seco OK (repetidas el 08/12 con los vetos duraderos de la PR #7; GitHub la marca «limpia»); el sistema de seguridad no me dejó fusionarla · di «fusiona la PR 6 de SingVoz» (o «fusiona todas las PR pendientes»).
- SingVoz · precio (punto 34; un precio muy bajo transmite desesperación) · competencia real en EE. UU.: Smule VIP 5,99–12,99 $/mes, Simply Sing 14,99 $/mes, Yousician Premium+ 29,99 $/mes o 139,99 $/año, Singing Carrots Pro 124,95 $ de por vida · propuesta: PRO 7,99 $/mes (6,99 € en Europa), anual 49,99 $ (44,99 €) y 7 días gratis; el plan Gratis se queda igual. Sustituye a los 2,99 $ del punto 5 · son precios nuevos del mismo producto de Stripe: nada se cambia sin tu sí · di «sí al precio nuevo de SingVoz» (o dime otro).
- SingVoz · guía «Canta mejor en 30 días» (EN/ES) en Gumroad y Payhip (alta gratis, solo comisión al vender) y después KDP, Google Play Libros y Apple Books (punto 32; fichas en noche/kits/singvoz.md) · propuesta 9,99 $ · di «sí a la guía de SingVoz» y la escribo con el contenido propio de la web; tú solo pones contraseña y código al dar las altas.
- RealTribu · dar el sí a la PR #7 (https://github.com/ivanjalda/Quedarpara.com/pull/7) · añade los motores que faltaban: revisión de calidad antes de publicar (nada sale con errores, precios que no existen o promesas falsas) y estudio diario de Meetup, Timeleft y Bumble For Friends · su prueba automática ya pasó en GitHub · pulsa «Squash and merge» o di «fusiona la PR 7 de RealTribu».
- RealTribu · altas de la orden 32 con social@realtribu.com: Threads, LinkedIn, Pinterest de empresa, canal de Telegram, Reddit, Quora, SaaSHub, Indie Hackers, Substack y Medium (además de las ya apuntadas) · fichas listas en noche/kits/realtribu.md; cada alta solo pide tu contraseña o código; ritmo máximo 3 por plataforma y día.
- RealTribu · fusionar las PR #8 y #9 (ivanjalda/Quedarpara.com#8 y #9) · #8: motor 7, publicación diaria en Facebook, Instagram y Pinterest con aviso a tu Telegram y botón «🚫 No publicar» (si no lo pulsas en 2 h, sale sola); #9: motores de moderación (oculta sin borrar perfiles con teléfonos, enlaces, venta de sexo o posibles menores), activación (un aviso a quien no terminó su perfil) y SEO técnico diario · pruebas en seco OK · di «fusiona todas las de RealTribu» (con la #2 y la #7).
- RealTribu · claves de redes para el motor 7 (las pegas tú en Quedarpara.com → Settings → Secrets, de las que no caducan): META_PAGE_ID, META_PAGE_TOKEN, META_IG_USER_ID, PINTEREST_TOKEN y PINTEREST_BOARD_ID · salen al abrir las cuentas con social@realtribu.com (punto de redes); sin ellas el motor solo avisa y no publica.
- RealTribu · precio (punto 34; un precio muy bajo transmite desesperación; sustituye a los 5,99 $ del punto 5) · competencia real en EE. UU.: Timeleft 27,99 $/mes (65,99 $ 3 meses, 123,99 $ año), Hinge+ 29,99 $ y HingeX 49,99 $/mes, Bumble Premium unos 55–60 $/mes, Meetup organizador 29,99 $/mes; Patook gratis · propuesta: **Premium 12,99 $/mes (11,99 €)**, **anual 99 $ (89 €)**, y más adelante **Plus 24,99 $/mes (22,99 €)** o 199 $/año (179 €) con tarjeta destacada fija, planes y álbumes sin límite, aviso prioritario por Telegram e insignia Plus; oferta de lanzamiento: 7 días gratis o primer mes a 5 $. Los suscriptores actuales siguen a 5 €. Hoy la web muestra 5 € y nada cambia en la web ni en Stripe sin tu sí · di «sí a los precios de RealTribu» o dime otros.
- LinguaTurbo · precio de la suscripción (punto 34; un precio muy bajo transmite desesperación). Competidores en EE. UU., precios públicos de 2026: Duolingo Super 12,99–13,99 $/mes u 84–96 $/año; Babbel 17,95 $/mes o 107,40 $/año; Busuu Premium unos 73–150 $/año; Rosetta Stone 159 $/año; preparación de TOEFL e IELTS en Magoosh 109 $ (1 mes) o 129 $ (6 meses). Propuesta: **Premium 12,99 $/mes o 89 $/año** (al año sale a 7,42 $/mes, un 43 % menos; en España 11,99 €/mes o 79 €/año), en la franja de Duolingo y por debajo de Babbel; y **Exam Pro 129 $ por 6 meses** (guía PDF del examen, test con reloj, plan de 4 semanas y Telegram personal), al nivel de Magoosh. Gratis se queda igual. Nada se cambia en la web ni en Stripe sin tu sí · di «sí a los precios de LinguaTurbo» o dime otros.
- LinguaTurbo · presencia total (punto 32): fichas listas en noche/kits/linguaturbo-plataformas.md, apartado 8. Lo nuevo que pide abrir cuenta con social@linguaturbo.com: Threads, página de LinkedIn, canal de Telegram, Reddit, Quora, Udemy (curso gratis primero), Hotmart, Google Play Libros, Apple Books, Teachable y G2 / Indie Hackers (lo demás ya está en los puntos 31, 35 y la línea de plataformas de LinguaTurbo) · di «abre las cuentas nuevas de LinguaTurbo», como mucho 3 al día por plataforma.
- LinguaTurbo · encender el motor 8 (ventas y cobros) y el asistente Turbo con IA: ya están programados y probados en seco (PR #6 fusionada). Se encienden con los puntos 7 y 24 de esta lista (aviso de pago de Stripe y servicios gratis de Cloudflare); no hace falta nada más.
- DAZ Performance · fusionar la PR #8 (https://github.com/ivanjalda/DAZ-Premium-Fit-Performance/pull/8) · motor 5: cada mañana compara la portada con Trainwell, Future y Caliber y deja en data/competencia.json lo que nos falta (prueba en seco OK; lo de precios, garantías u opiniones queda solo como propuesta) · di «fusiona la PR #8 de DAZ Performance».
- DAZ Performance · precio (punto 34; un precio muy bajo transmite desesperación) · competencia real en EE. UU.: Trainwell 149 $/mes facturado cada 3 meses con 14 días gratis; Future 199 $/mes o 149 $/mes pagando el año; Aaptiv (solo app, sin coach) 14,99 $/mes · propuesta: Suplementos 4,99 €/mes, Entrenamiento 9,99 €/mes, Nutrición 9,99 €/mes, Completo 19,99 €/mes o 179 €/año (2 meses gratis) y un nivel «Elite 1:1» de 49 €/mes con revisión semanal tuya por vídeo o voz · seguiría siendo de 7 a 10 veces más barato que la competencia · necesita enlaces nuevos en Stripe: nada se cambia sin tu sí para cada precio.
- DAZ Performance · cursos y guías en plataformas (punto 32; fichas en noche/kits/daz-performance.md): «Programa DAZ 12 semanas» (entreno + menús, EN/ES) en Hotmart, Gumroad y Payhip (alta gratis, solo comisión al vender) y después Udemy, Teachable, Amazon KDP, Google Play Libros y Apple Books; propuesta 19,99 $ · antes, confirma que el contenido es tuyo para vender (lo que aprendiste en tus cursos se explica con tus palabras, no se copian sus apuntes) · di «sí al programa DAZ 12 semanas».
- DAZ Performance · página de LinkedIn de la marca con social@dazperformance.com (paquete común del punto 32; el resto ya está en el punto 37 y en Redes).
- VisaGlobo · precio (punto 34; un precio muy bajo transmite desesperación) · competencia real en EE. UU. (07/12): Lawfully Premium 14,99 $/mes o 154,99 $/año; Migrant Insider 12,50 $/mes o 100 $/año; Case Tracker 2,99–18,99 $; Immigration Jason unos 12 $/mes · propuesta: **Premium 12,99 $/mes (11,99 €)**, **anual 99 $ (89 €)**, y **Premium Plus 24,99 $/mes (22,99 €)** para familias: alertas al instante, hasta 4 perfiles, avisos antes de que caduquen documentos, revisión mensual de la lista (orientación, no asesoría legal) y plantillas; consultas con abogados solo cuando se incorporen abogados colaboradores. El plan Gratis se queda igual. Nada se cambia en la web ni en Stripe sin tu sí · di «sí a los precios de VisaGlobo» o dime otros.
- VisaGlobo · guías «Tus primeros 30 días» en plataformas (punto 32; fichas en noche/kits/visaglobo.md, «Vuelta 6»): Gumroad y Payhip primero (alta gratis, solo comisión), luego Hotmart, Amazon KDP, Google Play Libros, Apple Books, Udemy y Teachable, con social@visaglobo.com · di «sí a las guías de VisaGlobo»; tú solo pones contraseña y código.
- VisaGlobo · encender el motor 8 (cobros) y el asistente con IA: ya están programados y probados en seco. Se encienden con el punto 24 (Cloudflare) más dos datos al crear el pago de Stripe: el aviso a `https://<servidor>/stripe` (eventos de pago completado, baja y pago fallido) y su clave STRIPE_WEBHOOK_SECRET; la IA gratis de Cloudflare se conecta sola al subir el servidor. Nada más.
62. **Equity Intrinsic · encender el cobro automático de Premium (motor 8)** · por qué ayuda a vender: hoy quien quiere Premium solo puede apuntarse a una lista de espera; con esto paga y queda activado al momento, sin que tengas que hacer nada · qué tienes que hacer: (1) di «sí a la PR #7 de Equity» (https://github.com/ivanjalda/equity-intelligence/pull/7); (2) crea en Stripe el enlace de pago de Premium con el precio que elijas (ver propuesta de precio de Equity más arriba) y pásamelo; (3) en Stripe → Desarrolladores → Webhooks, añade el aviso a `https://<servidor de Equity>/stripe` con los eventos «checkout.session.completed», «customer.subscription.updated», «customer.subscription.deleted» e «invoice.payment_failed», y guarda su clave whsec_ como STRIPE_WEBHOOK_SECRET; (4) en Firebase → Configuración → Cuentas de servicio, genera una clave y guárdala como FIREBASE_SA en el servidor de Equity; (5) tu chat de Telegram como OWNER_CHAT_ID. Yo pongo el enlace en la web y lo pruebo.
64. **Promozia · encender el cobro automático de Premium (motor 8)** · por qué ayuda a vender: quien paga Premium queda activado al momento en su bot, sin que tú hagas nada, y te llega el aviso al Telegram. Está programado y probado en seco (PR #10). Hace falta, todo junto: tu sí a fusionar las PR #10 y #11 de Promozia (la #11 es el motor 5: estudio diario de Slickdeals, dealnews y Chollometro con una mejora comprobada), el precio de Premium (punto 1: propuesta 4,99 $/mes), el bot (punto 20) y Cloudflare (punto 24). Al crear el enlace de pago en Stripe se le añade el código del usuario y se apunta la clave del aviso de Stripe en Cloudflare; eso lo hago yo con tu sí · di «sí al cobro de Promozia».
- Study Analytic · precio (punto 34; un precio muy bajo transmite desesperación) · hoy 5 €/mes, por debajo incluso de Quizlet (7,99 $/mes); AMBOSS cobra 19,99 $/mes y Magoosh 129–199 $ por examen · propuesta: 14,99 $/mes y 89 $/año en EE. UU. (en dólares, sin el aviso de euros que frena la compra), 12,99 €/mes y 79 €/año en España, y «pase de examen» de 39 $ (35 €) pago único; los suscriptores actuales siguen a 5 € · estudio y fuentes en noche/precios/study-analytic.md · di «sí a los precios nuevos de Study Analytic» (o tus cifras): tú creas los precios en Stripe o das permiso expreso, y Claude cambia web y asistente.
- Study Analytic · fusionar la PR #6 (ivanjalda/EXAM-ANALITICS#6) · motor 5: aprende cada día de Kaplan, Test Prep Review y Magoosh y pone primero en la portada de EE. UU. los exámenes que más trabaja la competencia; además quita de sus tareas una clave de VisaGlobo que no le corresponde · pruebas en seco OK, no toca pagos.
- Study Analytic · cursos y guías en plataformas (punto 32; fichas en noche/kits/study-analytic.md, «Vuelta EE. UU.» y «Punto 32») con redes@studyanalytic.com: Gumroad y Payhip primero (alta gratis, solo comisión: simulacros en PDF de USMLE, ciudadanía, LSAT y MEE), luego Hotmart, Udemy, Teachers Pay Teachers, Amazon KDP, Google Play Libros, Apple Books y Product Hunt · tú pones contraseña y código; Claude rellena las fichas; el precio de cada PDF lo apruebas tú.
- DAZ Performance · fusionar la PR #9 (https://github.com/ivanjalda/DAZ-Premium-Fit-Performance/pull/9) · urgente para vender: los días 1, 2, 3 y 6 de diciembre no salió nada en Instagram ni Facebook porque GitHub se salta horas del publicador; con esta PR la publicación sale sola cada día al acabar las 2 horas del botón 🚫, y una auditoría diaria vigila lo publicado fuera · di «fusiona las PR #8 y #9 de DAZ Performance».
- Equity Intrinsic · estudio de precios con 5 competidores reales (08/12, páginas oficiales). Alpha Spread: gratis 3 acciones por semana; Premium 144 $/año, Unlimited 240 $/año. Simply Wall St: gratis 5 informes al mes; Premium 131 $/año, Unlimited 258 $/año. Seeking Alpha Premium: 299 $/año. Finbox: de 19 $ a 199 $ al mes. GuruFocus: desde 549 $/año. El mercado particular está entre 120 y 300 $ al año. Propuesta que sustituye a la de 9,99 $ (el gratis se queda igual de generoso, que es nuestro reclamo): Premium 12,99 $/mes o 119 $/año (ahorras 2 meses); nivel superior Pro 19,99 $/mes o 189 $/año cuando estén listas la cartera de prueba y las alertas ilimitadas. Nada cambia en Stripe ni en la web hasta tu sí · di «sí a 12,99 / 119 / Pro» o el precio que prefieras.

