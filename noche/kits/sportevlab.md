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
