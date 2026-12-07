# Dependencias de terceros por negocio y plan para depender menos (punto 27)

Fecha: 2026-12-07. Hecho SOLO LEYENDO los repositorios (workflows, scripts y webs). No se cambió nada. No aparece ninguna clave: solo los NOMBRES de los secretos que usan los workflows.
Lo que no se ve en el repositorio se marca así: «no se ve en el repositorio».

## 1. Lo que usan TODOS los negocios (dependencias comunes)

| Servicio | Para qué | Si falla o sube de precio | ¿Se puede sustituir? |
|---|---|---|---|
| GitHub (repos, Pages, Actions) | Guarda el código, publica las webs y ejecuta todos los trabajos programados (cron) | Es el mayor punto único de fallo: sin GitHub no hay webs ni automatizaciones. Actions tiene minutos gratis; si se acaban o cambian las reglas, se paran publicaciones y correos | Sí, con copia: Cloudflare Pages o Netlify pueden servir la misma web; el código ya es nuestro (está en git) |
| Telegram (bots) | Avisos al dueño (botón «No publicar»), canales ES/EN, suscripciones | Se pierden los avisos y los canales; las webs siguen | Parcial: ntfy.sh ya aparece en YARVIS como aviso alternativo; correo de respaldo (Brevo) |
| Gemini (Google) | Redacción y revisión con IA en casi todos los negocios | Se paran textos automáticos; las webs siguen | Sí: YARVIS ya tiene turno de respaldo con Gemini, Cloudflare Workers AI, Groq, OpenRouter, Mistral, Cerebras y Hugging Face. Todo lo de esas IA lo revisa Claude antes de publicar |
| Brevo | Correo diario y listas (suscriptores) | Sin él no sale el correo diario; la lista de contactos queda en Brevo | Parcial: exportar la lista a CSV a diario al repositorio; Brevo se puede cambiar por otro servicio de correo (no se ve en el repositorio ninguna copia hoy) |
| Stripe | COBRAR (suscripciones y ventas) | Sin Stripe no entra dinero | NO se puede sustituir hoy (única pasarela de cobro). Solo se reduce el riesgo con copia de pedidos/clientes y, si el dueño lo autoriza algún día, una segunda pasarela |
| Cloudflare (Workers, dominios) | Dominios, trabajadores (bots/asistentes) y IA gratis | Si falla, se caen dominios y asistentes | Los dominios se pueden transferir a otro registrador; los Workers están en el repo |
| IndexNow / Bing / Yahoo / Google | Avisar a buscadores de páginas nuevas | Menos visitas; no afecta a ventas ya hechas | Sí: son avisos gratuitos, hay varios |
| Meta (Instagram/Facebook/Threads), TikTok, Pinterest, YouTube | Publicaciones automáticas diarias | Se paran las redes; los tokens pueden caducar | No son sustituibles (es donde está la audiencia). Mantener la web y el correo como canal propio |
| Fuentes de Google (fuentes de letra), CDN | Letras y librerías de la web | La web se ve distinta si fallan | Sí: alojar las letras en el propio repositorio |

## 2. Tabla por negocio

Cada fila: servicios vistos en workflows/scripts, datos y riesgo para ventas (A alto, M medio, B bajo).

| Negocio (repo) | Servicios de terceros vistos | Datos externos | Riesgo ventas |
|---|---|---|---|
| DAZ Performance (DAZ-Premium-Fit-Performance) | GitHub Pages/Actions, Telegram (canales ES/EN), Gemini, Meta (Facebook/Instagram), Stripe (enlaces buy.stripe.com), Cloudflare Worker propio (daz-performance-bot), IndexNow, Yahoo | No se ve en el repositorio ninguna API de datos de pago | A (Stripe + Meta) |
| Valmont (Vamont-Academy) | GitHub Pages/Actions (10 trabajos), Stripe (API), Brevo, Telegram, Gemini (2 claves), Meta, Threads, TikTok, Pinterest, YouTube, Google Merchant (base.google.com), IndexNow, Bing, Pexels (vídeos) | Pexels para imágenes/vídeo | A (Stripe, ventas de libros y cursos) |
| Nexus Terminal (nexus-terminal + nexus-market-scanner) | GitHub Pages/Actions (18 trabajos en el escáner), Stripe (enlaces), Telegram, Brevo (API y formularios sibforms), Cloudflare, Firebase (cuenta), IndexNow | Polygon, Twelve Data, FRED, Yahoo Finance, Stooq, noticias por RSS (varios medios) | A (datos de mercado de terceros: sin ellos no hay producto) |
| Equity Intrinsic (equity-intelligence) | GitHub Pages/Actions (14 trabajos), Brevo, Telegram, Stripe, Firebase (identitytoolkit para cuentas), IndexNow | Polygon, FRED, SEC (sec.gov), Yahoo Finance, Stooq, Tesoro de EE. UU. | A (datos financieros de terceros, algunos con límites) |
| RealTribu (Quedarpara.com) | GitHub Pages/Actions, Firebase (cuenta de servicio), Stripe, Telegram, fuentes de Google, IndexNow | Datos de usuarios en Firebase (no son nuestros: viven en Google) | A (Firebase guarda usuarios y quedadas) |
| SportEVLab (sports-edge) | GitHub Pages/Actions, Stripe, Brevo, Firebase, Telegram (canal normal y premium), Cloudflare Worker (sportevlab-asistente), Gemini | The Odds API (clave), football-data.org (clave), ESPN, Jolpica (F1), MotoGP, Euroleague, tennismylife, RSS de medios | A (cuotas y resultados de terceros; la API de cuotas puede ser de pago/limitada) |
| SingVoz (Talento-Vocal) | GitHub Pages/Actions, Stripe, Brevo, Telegram ES/EN, IndexNow, Yahoo | Licencias con secreto propio (LICENSE_SECRET) | M |
| Study Analytic (EXAM-ANALITICS) | GitHub Pages/Actions, Gemini, Telegram ES/EN, IndexNow | BOE (datos oficiales públicos) | M (sin Stripe en workflows: cobro no se ve en el repositorio) |
| Promozia (Rastreador-de-Precios) | GitHub Pages/Actions, Telegram, Facebook/Instagram, Pinterest, eBay (afiliados), IndexNow, Amazon (enlaces) | Webs de ofertas (chollometro, dealnews, slickdeals, hip2save, etc.) y eBay API | A (depende de las webs de ofertas y de los programas de afiliados) |
| NichoPro (Negocios-An-lisis-y-Predicci-n) | GitHub Pages/Actions, Stripe, Brevo, Telegram ES/EN, Pinterest, IndexNow, Bing/Google | Banco Mundial, FMI, Google Trends, Google News | M |
| LinguaTurbo (Aprende-Idiomas) | GitHub Pages/Actions, Gemini, Telegram (ES/EN/premium), Cloudflare (carpeta cloudflare), IndexNow | flagcdn.com (banderas) | M (cobro no se ve en los workflows) |
| VisaGlobo (Visados) | GitHub Pages/Actions, Telegram, Meta (Facebook/Instagram), VETO_API (servicio propio o externo: no se ve en el repositorio cuál es), IndexNow | Webs oficiales de gobiernos para vigilar cambios (BOE, USCIS, etc.) | M |
| LotoPulse (LotoLab) | GitHub Pages/Actions, Telegram, Meta, IndexNow | Resultados de loterías (data.ny.gov, megamillions, powerball, loteriasyapuestas, etc.) y RSS de noticias | M (si una web de resultados cambia, se rompe la lectura) |
| Aurora Alma (Psicologo-NO-TE-QUITES-LA-VIDA) | GitHub Pages/Actions, Gemini, Telegram | No se ven más | M (Gemini es clave: respuestas de apoyo; revisar siempre por seguridad) |
| agente-tiendas | GitHub Actions | Amazon, AliExpress, Google Trends, TikTok Ads (lecturas públicas) | B |
| YARVIS (motor propio) | GitHub Actions, Telegram, ntfy.sh, Gemini, Cloudflare Workers AI, Groq, OpenRouter, Mistral, Cerebras, Hugging Face, Stripe (clave presente, solo para lectura/seguridad: no se ve para qué en detalle) | Google News, BibleGateway | M (si cae, se pierde la coordinación, no las ventas) |
| DAZMOND (dazmond-store, solo lectura) | GitHub Pages/Actions, Stripe, Printify, Printful, InterestPrint (proveedores de impresión y envío), Brevo, Telegram, Gemini, Meta, Firestore, Google Merchant, tipo de cambio del BCE | Pexels | A (proveedores de impresión: si fallan, no se envían pedidos) |
| DAZ Premium Fit tienda (dazpremiumfit-store, solo lectura) | Igual que DAZMOND más TikTok y Threads, con 10 trabajos | Webs de marcas para comparar (nike, adidas, gymshark...) | A (Stripe + Printify/Printful/InterestPrint) |

## 3. Plan ordenado por riesgo para las ventas

### Riesgo 1 - Stripe (cobros) en Valmont, DAZMOND, DAZ Premium Fit, SportEVLab, SingVoz, NichoPro, RealTribu, Equity y Nexus
- Qué pasa si falla: no entra dinero. No se puede sustituir hoy.
- Qué hacer: copia diaria de pedidos, clientes y suscripciones (solo lectura) en un archivo del repositorio privado de cada negocio; aviso por Telegram si un cobro falla; no tocar nada de pagos sin permiso expreso del dueño.

### Riesgo 2 - GitHub (Pages y Actions) en TODOS los negocios
- Qué pasa si falla: se caen webs, correos y publicaciones.
- Qué hacer: copia espejo semanal de todos los repositorios (por ejemplo en un segundo servicio gratuito o en la cuenta de Cloudflare); plan B de alojamiento en Cloudflare Pages ya preparado; vigilar los minutos gratis de Actions (hay muchos trabajos cada hora).

### Riesgo 3 - Proveedores de impresión y envío (Printify, Printful, InterestPrint) en DAZMOND y DAZ Premium Fit
- Qué pasa si falla: los pedidos pagados no se envían.
- Qué hacer: tener al menos dos proveedores por producto (ya hay tres integrados), copia diaria del catálogo con referencias y precios, y aviso al dueño si un proveedor devuelve error.

### Riesgo 4 - Datos de mercado y deportes de terceros (Nexus, Equity Intrinsic, SportEVLab)
- Servicios: Polygon, Twelve Data, FRED, Yahoo, Stooq, SEC; The Odds API, football-data, ESPN y otras.
- Qué pasa si falla o sube de precio: el producto se queda sin datos; algunas fuentes tienen límites gratis.
- Qué hacer: guardar cada día los datos descargados en el propio repositorio (histórico propio, nuestro y gratis); tener una segunda fuente por cada dato (por ejemplo Stooq/Yahoo/FRED como respaldo de Polygon); avisar por Telegram si una fuente devuelve error.

### Riesgo 5 - Firebase (RealTribu, SportEVLab, Equity, Nexus)
- Qué pasa si falla: se pierden cuentas, quedadas y suscriptores guardados allí.
- Qué hacer: exportación diaria de las colecciones a un archivo en el repositorio privado; no se ve en el repositorio ninguna exportación hoy.

### Riesgo 6 - Brevo (correo diario y listas)
- Qué pasa si falla: se para el correo y la lista queda atrapada.
- Qué hacer: exportar a diario las listas a CSV al repositorio privado; segundo servicio de correo gratis de reserva (a elegir con permiso del dueño).

### Riesgo 7 - Redes sociales (Meta, TikTok, Pinterest, YouTube, Threads)
- Qué pasa si falla o caduca el token: se paran las publicaciones (no las ventas directas).
- Qué hacer: renovar tokens solos donde se pueda, aviso por Telegram si caducan, y empujar a la gente al correo y al canal de Telegram (canales propios).

### Riesgo 8 - Fuentes web que se leen (Promozia, LotoPulse, VisaGlobo)
- Qué pasa si falla: se rompe la lectura si la otra web cambia o bloquea.
- Qué hacer: varias fuentes por dato, guardar la última lectura buena y avisar si una fuente deja de responder; respetar condiciones de uso de cada web.

### Riesgo 9 - IA (Gemini y respaldo)
- Qué pasa si falla o sube de precio: se paran textos automáticos.
- Qué hacer: ya existe el turno de respaldo de YARVIS (Gemini, Cloudflare Workers AI, Groq, OpenRouter, Mistral, Cerebras, Hugging Face). Extenderlo a los negocios que hoy solo usan Gemini (Valmont, DAZ, Study Analytic, LinguaTurbo, Aurora Alma, SportEVLab). Regla fija: lo que escriba una IA de respaldo lo revisa y corrige Claude antes de publicarse. Aurora Alma: siempre revisión humana/Claude por tratarse de salud mental.

### Riesgo 10 - Telegram
- Qué pasa si falla: no llegan avisos ni el botón «No publicar»; como no pulsar significa seguir adelante, lo normal es que se publique igual.
- Qué hacer: segundo canal de aviso (ntfy.sh ya está en YARVIS y correo).

## 4. Lo que NO se puede sustituir
- Stripe como cobro (sin alternativa autorizada).
- Las propias redes sociales (Meta, TikTok, Pinterest, YouTube): es donde está la gente; solo se reduce el riesgo con canales propios (correo, Telegram, web).
- Las fuentes oficiales de datos (SEC, BOE, gobiernos): son la fuente, no hay otra.

## 5. Lo que ya es nuestro
- Todo el código, los textos y las webs están en repositorios (git) y se pueden mover.
- Los trabajos programados son nuestros (workflows).
- Los dominios y Workers están en la cuenta de Cloudflare del dueño.
- Copia de seguridad diaria de DATOS: no se ve en el repositorio como práctica general (en YARVIS, respaldo.yml es un turno de IA de respaldo, no una copia de datos).

## 6. Siguiente paso propuesto
1. Un único trabajo diario «copia de datos» por negocio (exportar Firebase, Brevo y datos descargados a archivos del repo privado), sin tocar pagos.
2. Extender el respaldo de IA a los negocios que solo usan Gemini, con revisión de Claude.
3. Aviso por Telegram de tokens caducados y fuentes caídas.
4. Plan B de alojamiento (Cloudflare Pages) probado en un negocio pequeño primero.

## 7. Autorizaciones que haría falta pedir al dueño
- Crear las copias diarias de datos (nuevos workflows) en cada repositorio.
- Segunda cuenta/servicio gratuito para espejo de repositorios y para correo de reserva.
- Cualquier segunda pasarela de cobro (solo si el dueño lo decide).
- Activar claves de IA de respaldo en los negocios que hoy no las tienen.
