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

## Vuelta 2 (06/12/2026) — captación en EE. UU.

### Páginas de búsqueda (hechas, se rehacen solas cada día)
| Inglés (EE. UU.) | Español (hispanos de EE. UU.) | Lo que busca la gente |
|---|---|---|
| /en/us-llc-non-resident.html | /es/llc-estados-unidos-extranjero.html | form LLC non resident · abrir LLC siendo extranjero |
| /en/best-state-to-form-llc.html | /es/mejor-estado-para-abrir-llc.html | best state for LLC · mejor estado para LLC |
| /en/florida-llc-miami.html | /es/abrir-llc-florida-miami.html | Florida LLC cost · abrir LLC en Florida/Miami |
| /en/what-to-sell-online.html | /es/que-vender-online.html | what to sell online · qué vender por internet |
| /en/best-countries-to-start-a-business.html | /es/mejores-paises-para-emprender.html | best countries to start a business |
| /en/luxury-vs-regular-products.html | /es/productos-lujo-vs-normales.html | luxury vs regular products |
| /en/sell-on-amazon-us-from-abroad.html | /es/vender-en-amazon-usa-desde-fuera.html | sell on Amazon from abroad |
Cada una: datos con fuente oficial, preguntas frecuentes marcadas para Google (FAQ), enlace al otro idioma (hreflang), botón gratis + Premium y aviso diario a Bing (IndexNow, sin cuenta).

### Publicación diaria (hecha)
- `scripts/social_posts.py` prepara cada día imagen 1080×1080 con logo (`/posts/AAAA-MM-DD.png`) y textos EN/ES (`data/posts/AAAA-MM-DD.json`) para Instagram, Facebook, TikTok, Pinterest y X.
- Al dueño le llega la vista previa con «🚫 No publicar» en cuanto exista el secreto TELEGRAM_OWNER_CHAT; el worker guarda el veto y responde `/veto/AAAA-MM-DD`. El publicador sube solo si no hay veto (se conecta cuando existan las cuentas).

### Fichas para Google y Bing (hechas en la web)
- Organización (logo, empresa, correo info@), sitio web, artículo y preguntas frecuentes en cada página; canonical y hreflang en la portada; sitemap con todas las páginas nuevas.
- NichoPro es un servicio en línea sin local: no usa Google Business Profile ni Bing Places.

### Respuestas listas para foros (aportar valor; enlazar solo cuando ayuda, 1 de cada 5)
1. **r/smallbusiness · r/Entrepreneur — “Can a non-US resident open an LLC?”**: Yes. Pick a state (New Mexico and Wyoming are cheap and remote-friendly; Florida if you'll operate in Miami), appoint a registered agent, file the Articles of Organization online, then get an EIN. Without an SSN/ITIN you write “Foreign” on line 7b of Form SS-4 and apply by phone (+1 267-941-1099), fax or mail. Official steps and costs side by side: nichopro.com/en/us-llc-non-resident.html
2. **Quora ES — “¿Cuánto cuesta abrir una LLC en Florida?”**: 125 US$ al presentarla en Sunbiz (100 de alta + 25 del agente registrado) y 138,75 US$ de informe anual antes del 1 de mayo; si se presenta tarde, 538,75 US$. Fuente: dos.fl.gov/sunbiz. Guía paso a paso: nichopro.com/es/abrir-llc-florida-miami.html
3. **r/ecommerce · r/dropship — “How do you find products with real demand?”**: Cross three free sources: Amazon Movers & Shakers (hourly), Google Trends and import data (World Bank) to spot countries buying far more of a category than usual. Then check margin: sell for 3× cost to cover ads, shipping, fees and returns.
4. **r/digitalnomad · r/emprendedores — “¿Mejor país para abrir empresa si vendo online?”**: Depende de dónde vives y a quién vendes: vivir en España y vender en España → S.L.; vender a todo el mundo sin vivir en EE. UU. → LLC (Nuevo México/Wyoming); servicios digitales en la UE → OÜ en Estonia con e-Residency. Comparativa con costes oficiales: nichopro.com/es/mejor-estado-para-abrir-llc.html
5. **Indie Hackers — “Luxury vs. mass-market for a first store?”**: Luxury = high margin per unit but more capital in stock, trust (certificates, clear returns) and many brands are gated on Amazon; regular = low margin, volume and price wars. Start with the one whose cash cycle you can afford.

### Plataformas donde está el cliente de una suscripción como NichoPro (fichas listas; las altas van a autorizaciones)
- **Product Hunt** · nombre: NichoPro · lema: «Where and how to start a business, with official data» · descripción: Daily Viability Index by country and sector (World Bank data), company-setup guides for non-residents (US LLC, Florida, UK, Estonia) and best-seller lists. Free plan + Premium daily report.
- **Indie Hackers (producto)** · mismo texto + historia: «built by a one-person US LLC from New Mexico».
- **AlternativeTo** · alternativa a Exploding Topics / Statista para emprendedores, gratis.
- **Substack o Beehiiv (boletín gratis semanal)** · «NichoPro Weekly: 3 opportunities + 1 setup guide», capta correos que luego pasan a Premium.
