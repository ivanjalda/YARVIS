# Kit de empresa completa — NichoPro (nichopro.com)

Repositorio: `ivanjalda/Negocios-An-lisis-y-Predicci-n` · Empresa: Community16 LLC · Idiomas: inglés y español (mercado principal EE. UU.).
Correos: `info@nichopro.com` (web, avisos legales, atención al cliente) · `social@nichopro.com` (para abrir redes y plataformas). Los dos reenvían a community16jalda@gmail.com.

## Qué vende (en 5 segundos)
- **Gratis:** ranking de países y sectores con datos oficiales, plan de negocio automático, guías clave (dónde abrir la empresa, residente o extranjero, más vendidos por plataforma, lo más rentable para tienda online, lujo vs. normal), noticias cada hora y Mi espacio con favoritos.
- **Premium · 5 €/mes** (enlace de Stripe que ya existía: `https://buy.stripe.com/7sYbJ2cnqcKU1Ma7mu1gZ2K`): informe diario personal por correo y por Telegram privado.
- Botón de compra visible arriba en la portada («Hazte Premium»).

## Comparación con las 3 mejores webs del sector (EE. UU. y España)
- **Exploding Topics / Google Trends** (tendencias): muestran la tendencia al momento. NichoPro ya enlaza las listas oficiales en vivo (Amazon, Walmart, AliExpress, TikTok, Google Trends) y añade el Índice de Viabilidad por país.
- **Stripe Atlas / Doola** (crear LLC): oferta muy clara en una frase y precio arriba. Copiado: barra de oferta Gratis/Premium con precio en la portada y comparativa de jurisdicciones con coste oficial y fuente.
- **ENISA / Pae Electrónico** (España, oficial): pasos y formularios oficiales. NichoPro los tiene por país y además separa residente/extranjero.
- Siguiente mejora: testimonios solo cuando haya clientes reales (nunca inventados) y un ejemplo de informe Premium visible.

## Redes (nombre propuesto: **@nichopro**; comprobar al crear, alternativa @nichopro.oficial)
- Instagram, Facebook, TikTok, YouTube, Pinterest y X, todas con social@nichopro.com.
- Biografía ES: «Dónde y cómo emprender con datos oficiales. Ranking diario de países y sectores, guías para crear tu empresa y productos que más se venden. Gratis en nichopro.com».
- Bio EN: «Where and how to start a business, with official data. Daily country & sector ranking, company setup guides and best-selling products. Free at nichopro.com».
- Foto de perfil: `assets/logo-512.png` · Portada: `assets/og-image.png`.

## Plan de publicaciones (automático y diario cuando se conecten las redes, con aviso y botón «no publicar» en Telegram)
- Lunes: país del día (Índice de Viabilidad + 3 datos oficiales).
- Martes: producto con demanda sin cubrir (dato del Banco Mundial).
- Miércoles: cómo abrir una LLC/S.L./LTD/OÜ siendo extranjero (1 paso por imagen).
- Jueves: lista oficial que más sube hoy (Amazon Movers & Shakers) con enlace.
- Viernes: lujo vs. normal / margen con la calculadora.
- Sábado: noticia fiscal o bancaria de la semana.
- Domingo: resumen semanal + invitación a Premium.
- Pinterest: ya existe `feed.xml` (RSS) para publicar solo los informes y guías diarias.

## Buscadores y plataformas
- Google Search Console: verificar nichopro.com (registro DNS en Cloudflare) y enviar `sitemap.xml`.
- Bing Webmaster Tools: importar desde Google en 1 clic.
- Pinterest Business: cuenta con social@ y conectar el RSS `https://nichopro.com/feed.xml`.
- No vende productos físicos: no necesita Amazon ni Google Merchant.

## Foros y comunidades (aportar valor, sin spam)
- Reddit: r/Entrepreneur, r/smallbusiness, r/ecommerce, r/digitalnomad, r/emprendedores · Quora (ES/EN): preguntas sobre LLC para extranjeros y qué vender online · Indie Hackers.
- Regla: responder la pregunta completa con el dato oficial y su fuente; enlazar la guía de NichoPro solo cuando ayude, 1 de cada 5 respuestas como máximo.

## Atención al cliente
- Chat de la web (ES/EN): países, crear empresa, residente/extranjero, más vendidos, lujo, Premium, cancelar, factura, reembolsos. Lo que no resuelve → info@nichopro.com y, cuando exista el bot, al Telegram del dueño.
- Reembolsos: solo se preparan; los decide el dueño.

## Telegram personal por usuario
- Hecho en el repositorio: `cloudflare/telegram-worker.js` (usuarios solo en Cloudflare KV, privado) y tarjeta «Conectar mi Telegram» en Mi espacio (sale «Muy pronto» hasta que exista el bot).
- Falta: crear el bot y desplegar el worker (autorizaciones).

## Conexión con YARVIS
- `yarvis/director.py` cada 3 horas escribe `yarvis/estado.json`; `yarvis/negocio.json` actualizado con el enlace de pago real y los correos de marca.
