# Kit de empresa completa — SportEVLab (sportevlab.com)

Estado comprobado el 06/12/2026 por la noche. Solo datos reales del repositorio `sports-edge` y de las cuentas ya abiertas.

## Qué vende
- **Gratis (con cuenta):** todos los pronósticos en la web, favoritos, Telegram personal con los 3 más claros de cada mañana (cuando se fusione la PR #3).
- **Premium · 5 €/mes** (producto de Stripe `prod_VhZGVtgxug6sPH`, enlace de pago `https://buy.stripe.com/bJebJ2fzC5isgH4fT01gY3J`, ya existentes): todos los pronósticos del día de 12 deportes, canal privado de Telegram, Telegram personal con sus deportes, resultados en directo, balance de cada noche y correo diario. Se cancela desde el portal de Stripe.
- Sin promesas de ganancias: en la portada sale el historial real de aciertos y fallos (67,5 % de 3.042 predicciones resueltas el 06/12).

## Correo de marca
- contacto@sportevlab.com → contacto de la web, avisos legales y redes (ya activo, reenvía a community16jalda@gmail.com).
- pronosticos@sportevlab.com → ya activo (envíos de Brevo).

## Redes (las que YA tiene se quedan como están)
| Red | Cuenta | Estado |
|---|---|---|
| Telegram | @sportevlab (ES), @sportevlab_en (EN), 2 canales privados Premium y bot @SportEVLabPremiumBot | ✅ publican solos cada día |
| Facebook | página «Sport EV Lab» (facebook.com/profile.php?id=61597202183637), con logo, portada, web y correo | ✅ creada; falta la publicación automática (autorizaciones) |
| Instagram | @sportevlab, perfil de empresa con logo, biografía y contacto@ | ✅ creada; falta unirla a la página de Facebook desde el móvil y la publicación automática (autorizaciones) |
| TikTok | — (nombre propuesto: sportevlab) | falta: abrir con contacto@sportevlab.com (autorizaciones) |
| YouTube | — (nombre propuesto: @sportevlab) | falta: abrir con contacto@sportevlab.com (autorizaciones) |
| Pinterest | — (nombre propuesto: sportevlab, cuenta de empresa) | falta: abrir con contacto@sportevlab.com (autorizaciones) |
| X | — (nombre propuesto: @sportevlab) | falta: abrir con contacto@sportevlab.com (autorizaciones) |

Los nombres de TikTok, YouTube, Pinterest y X no se han podido comprobar sin abrir la cuenta; si «sportevlab» está cogido, usar «sportevlab.oficial» o «sportevlabhq».

Biografía (ES): 📊 Pronósticos deportivos con datos reales · ⚽🎾🏀 12 deportes, aciertos y fallos publicados · 💎 Premium 5 €/mes: todo en tu Telegram · +18 · sportevlab.com
Biografía (EN): 📊 Sports predictions built on real data · ⚽🎾🏀 12 sports, every hit and miss published · 💎 Premium €5/month: everything in your Telegram · 18+ · sportevlab.com
Foto de perfil: `img/favicon-512.png` (matraz dorado y verde). Portada: `img/og-image.jpg`.

## Buscadores y plataformas
| Plataforma | Estado |
|---|---|
| Google Search Console | ✅ dominio sportevlab.com (acceso desde el Panel de Mi cuenta) |
| Bing / IndexNow | ✅ cada mañana el motor de mejora avisa a Bing de las páginas nuevas (clave `5e7a1c94b3d24f8e9a6c0d2f71b8e4a3.txt`, respuesta 202) |
| Bing Webmaster Tools | falta: dar de alta sportevlab.com con la cuenta Microsoft del dueño (autorizaciones) |
| Mapa del sitio | ✅ sitemap.xml se rehace solo cada día con las páginas del Diario |
| Amazon / marketplaces | no aplica (es una suscripción digital) |

## Foros y comunidades (aportar valor, sin spam)
- Reddit: r/sportsbook (hilos diarios de análisis), r/SoccerBetting, r/NBA_Bets, r/apuestas — compartir el análisis de un partido con su probabilidad y el historial público; nunca prometer ganancias.
- Quora (ES y EN): «¿cómo se calcula la probabilidad de un partido?», «what is expected value in betting» — explicaciones con enlace a aprender.html.
- Foros de apuestas en español (Forobet, Apuestas Deportivas en Telegram) — aportar estadísticas, siempre diciendo que somos SportEVLab y con aviso +18.
Plan: 2 aportaciones útiles por semana y plataforma desde la cuenta de la marca. Juego responsable siempre visible.

## Revisión, reparación y crecimiento automáticos (ya activos)
- Revisión diaria (`revision.yml`), mantenimiento cada 2 horas que relanza tareas caídas y recupera datos estropeados (`mantenimiento.yml`), mejora diaria con página nueva del Diario, mapa del sitio y aviso a Bing (`mejora.yml`).
- Atención al cliente: asistente de la web (Cloudflare + Gemini) con las dudas de Premium, cancelación y reembolsos (PR #3); lo que no resuelve va a contacto@sportevlab.com.

## Conexión con YARVIS
- Director común (`yarvis/director.py`, cada 3 horas) escribe `yarvis/estado.json`. Ficha `yarvis/negocio.json` completada con el producto, el enlace de pago, la llamada a la acción y las redes.

## Vuelta 2 (07/12) · captación en EE. UU.

### Páginas de búsqueda (ya publicadas)
- Inglés (`/picks/`): NFL picks today · NBA picks today · College basketball picks today · College football picks today · NHL picks today · MLB picks today · UFC picks · Soccer picks today.
- Español (`/pronosticos/`): pronósticos NFL hoy · NBA hoy · baloncesto universitario NCAA · fútbol americano universitario NCAA · NHL hoy · MLB hoy · UFC · fútbol hoy.
- Cada una: pronósticos del día que se cargan solos, cuotas americanas, acierto en directo de la liga, últimos aciertos y fallos, preguntas frecuentes con datos para Google, aviso 21+ y 1-800-GAMBLER, enlace a la versión en el otro idioma. Están en el mapa del sitio.

### Plataformas donde está el cliente de una suscripción de pronósticos (EE. UU.)
| Plataforma | Para qué | Estado |
|---|---|---|
| Whop (whop.com) | el mayor mercado de EE. UU. de suscripciones de «sports picks»; la gente compra allí directamente | ficha lista (abajo); alta en autorizaciones |
| Catálogos de canales de Telegram (tgstat.com, telegramchannels.me) | quien busca canales de pronósticos | ficha lista; alta en autorizaciones |
| Google Search Console | enviar `sitemap.xml` con las páginas nuevas | ya verificado; se envía solo con robots.txt |
| Bing | aviso diario IndexNow | ✅ (y las páginas nuevas cuando se fusione la PR #5) |

Ficha (EN): **SportEVLab Premium — data-driven sports picks.** Every prediction of the day across 12 sports (NFL, NBA, college basketball & football, NHL, MLB, UFC, soccer, tennis…) with the win probability from our own model, the best odds found and a public record of every hit and miss. Private Telegram + personal Telegram with your sports + daily email. No guarantees, no hype. 21+. Cancel any time.
Ficha (ES): **SportEVLab Premium — pronósticos deportivos con datos.** Todos los pronósticos del día de 12 deportes con la probabilidad de nuestro modelo, la mejor cuota y el historial público de aciertos y fallos. Telegram privado, Telegram personal con tus deportes y correo diario. Sin promesas de ganancias. +18 (21+ en EE. UU.). Cancelas cuando quieras.

### Foros: 2 borradores listos (publicar desde la cuenta de la marca y diciendo que somos SportEVLab)
- r/sportsbook (hilo diario de la NFL/NBA, sin enlaces si el hilo lo prohíbe): «Model numbers for tonight: Seahawks 80 % vs Cowboys (best price -286), Lightning 62 % vs Blue Jackets. Our NFL live record is 65 % over 43 picks — every hit and miss is public. Not advice; 21+.»
- Quora (ES): «¿Cómo se calcula la probabilidad de que un equipo gane?» → explicación del modelo tipo Elo, ventaja de campo y forma reciente, con enlace a sportevlab.com/aprender.html y aviso de que acertar el favorito no es ganar dinero.

### Publicaciones diarias con veto (PR #4)
Imagen diaria 1080×1350 con el logo, los 3 favoritos más claros, el acierto en directo y el aviso 21+, texto EN/ES. Vista previa al Telegram personal del dueño con «🚫 No publicar»; sale sola en Facebook e Instagram a las 2 horas cuando estén la PR #3, la #4 y la llave de Meta.

## Vuelta 4 (07/12 noche) · mejor web del sector (punto 7) y presencia total (punto 32)

### Comparación con los 3 mejores de EE. UU. (precios con fuente, 07/12/2026)
| | Action Network | Dimers | Lines.com | SportEVLab |
|---|---|---|---|---|
| Precio | PRO 24,99 $/mes o 119,99 $/año | Pro 29,99 $/mes | 29,95 $/mes (3 meses 69,95 $) | 5 €/mes |
| Prueba gratis | — | 3 días | 7 días | gratis con cuenta (3 pronósticos) |
| Lo que vende | porcentajes de apuestas, alertas de expertos | «cada apuesta, cada partido, cada día», modelo de datos | puntuación de confianza con IA | probabilidad de un modelo propio + historial público |
| Prueba social | expertos con racha | cifras de rendimiento (25K+ apuestas/año, 15 años) y logos de medios | «menos de 1 $ al día» | 67,5 % de 3.067 resueltas, cada fallo publicado |
Lo que copiamos y mejoramos: (1) cifras grandes y comprobables arriba (hecho: historial real en la portada y en cada página de liga); (2) prueba gratis y plan anual (propuesto en autorizaciones, precio nuevo); (3) «cada partido, cada día» en tu Telegram (hecho con el Telegram personal, PR #3); (4) mostrar la mejor cuota en formato americano (hecho en las páginas «picks today»). Lo que hacemos mejor que ellos: cada pronóstico y cada fallo publicados y sin borrar, y precio muy inferior.
Fuentes: actionnetwork.com/subscribe · dimers.com/subscription · lines.com/premium · scoresandstats.com/es/preguntas-frecuentes · tips.gg/es/premium.

### Fichas para plataformas de suscripciones (punto 32)
- **Product Hunt / AlternativeTo / SaaSHub / Indie Hackers** — nombre: SportEVLab · lema (EN): «Sports predictions with real probabilities and a public record of every hit and miss» · categoría: Sports / Sports betting tools · alternativa a: Action Network, Dimers, Covers · etiquetas: sports-analytics, nfl, nba, predictions, telegram · imagen: img/og-image.jpg y una captura de /picks/nfl-picks-today.html · enlace: https://sportevlab.com/?utm_source=<plataforma>.
- **Substack** «SportEVLab Weekly»: cada lunes el balance real de la semana (aciertos y fallos por liga) + 3 lecturas del modelo; gratis; invita a Premium.
- **Medium**: 3 artículos de valor (EN/ES): «How we turn real results into win probabilities», «Why picking the favourite is not a betting strategy», «Our public record: 3,000+ settled predictions».
- **Whop**: ficha EN/ES ya escrita arriba (vuelta 2); producto = el mismo Premium (precio según autorización de precios).
