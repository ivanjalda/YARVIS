# Kit de empresa completa — RealTribu (realtribu.com)

Repositorio: `ivanjalda/Quedarpara.com` · Empresa: Community16 LLC · Precio ya existente: Premium 5 €/mes (enlace de Stripe ya creado, no se ha tocado).

## Lo que ya está activo (comprobado el 06/12/2026)
- Web en https://realtribu.com con candado, en español e inglés, a todo lo ancho y adaptada a móvil.
- Arriba del todo: qué es, para quién y cuánto cuesta («Gratis: perfil, Deportes y Grupos de apoyo» · «Premium 5 €/mes: todo desbloqueado») con botones «Únete gratis» y «Ver Premium».
- Secciones nuevas: Cómo funciona (3 pasos), Tu seguridad primero, Preguntas frecuentes (también como datos para Google).
- Suscripción: parte gratis (perfil, Deportes, Grupos de apoyo, chat privado, avisos en Telegram, 2 planes) y Premium (14 secciones, 154 planes, sección Internacional con 51 países, tarjeta destacada, modo incógnito, ver quién quiere quedar contigo, álbumes privados con permiso).
- Lo prometido en Premium existe de verdad: se quitaron «sello verificado» y «planes exclusivos semanales» porque no estaban hechos, y se crearon «modo incógnito» y «quién quiere quedar contigo».
- Atención al cliente: asistente de Ayuda en la web (ES/EN) que responde precio, cancelación, cuenta, privacidad, fotos, chat, quedadas, distancia, países, seguridad, Telegram e incógnito. Lo que no sabe se guarda y el motor de soporte lo manda al dueño por Telegram; el dueño responde `/r código respuesta` y el asistente lo aprende.
- Revisión y reparación automáticas: motor de mantenimiento cada 3 horas (comprueba web, enlaces, pagos, Firebase y los demás motores; vuelve a la última versión buena si algo se rompe; activa solo el candado).
- Crecimiento diario: motor de mejora (308 páginas de planes ES/EN, mapa del sitio, aviso a Bing/Yandex con IndexNow, publicación diaria con imagen y vídeo), motores de psicología y diseño (pruebas A/B de frases, colores y botón), relaciones (gente nueva compatible y recordatorios), gestión (parte diario).
- Google Search Console: dominio verificado y mapa del sitio enviado.
- Bing: aviso automático diario con IndexNow.
- Correos de marca: hola@realtribu.com (contacto y avisos legales) y social@realtribu.com (para abrir redes), ambos reenvían a community16jalda@gmail.com.
- Bot de Telegram @RealTribuBot creado (nombre, descripción y logo). Falta su clave en GitHub (ver autorizaciones).
- Conexión con YARVIS: `yarvis/director.py` cada 3 horas escribe `yarvis/estado.json`.

## Redes sociales (se abren con social@realtribu.com)
Nombre de usuario propuesto en todas: **realtribu** (si está cogido: **realtribu.app**, **realtribuapp** o **therealtribu**). YouTube @realtribu no existe hoy; en el resto se comprueba al abrir.

| Red | Usuario | Para qué |
|---|---|---|
| Instagram | @realtribu | Reels diarios (el vídeo del día ya se genera solo) y carrusel del plan del día |
| Facebook | RealTribu | Página de marca + grupos de quedadas por ciudad |
| TikTok | @realtribu | Vídeo vertical diario (ya se genera en `publicaciones/AAAA-MM-DD/es.mp4` y `en.mp4`) |
| YouTube | @realtribu | Shorts con el mismo vídeo |
| Pinterest | realtribu | Un pin por plan (308 páginas de planes ya existen) |
| X | @realtribu | Plan del día |

**Biografía (ES):** Gente real. Planes reales. 🎉 Encuentra gente de tu ciudad para correr, cenar, salir o conocer a alguien. 51 países. Gratis 👉 realtribu.com
**Biography (EN):** Real people. Real plans. 🎉 Find people in your city to run, eat out, party or meet someone. 51 countries. Free 👉 realtribu.com
**Foto de perfil:** `logo-512.png` del repositorio. **Portada:** `og.png` del repositorio.

## Plataformas y buscadores
- Google Search Console: hecho.
- Bing Webmaster Tools: los avisos ya llegan con IndexNow; para ver estadísticas hace falta entrar con una cuenta Microsoft e importar desde Google Search Console (autorización).
- Pinterest Business: con social@ (autorización).
- Google Business / Bing Places: no aplica (no hay local físico).
- Amazon: no aplica (no vende productos físicos ni libros).

## Foros y comunidades (aportar valor, sin spam)
- Reddit: r/MeetNewPeople, r/socialskills, r/MakeNewFriendsHere, r/Spain, r/madrid, r/barcelona, r/AskNYC. Responder dudas sobre cómo hacer amigos en una ciudad nueva y, solo cuando encaje, mencionar que existe RealTribu.
- Quora (ES/EN): «¿Cómo conocer gente nueva en mi ciudad?», «How to make friends as an adult?». Respuestas largas y útiles con el enlace al final.
- Foros de expats y Erasmus (Expatica, InterNations, grupos Erasmus de Facebook): la sección Internacional encaja muy bien.
- Ritmo: 3 respuestas útiles por semana, nunca copiar y pegar el mismo texto.

## Plan de publicaciones (automático en cuanto existan las cuentas)
- Cada día: imagen 1080x1350 + vídeo vertical del «plan de hoy» en ES y EN con el logo (ya se genera solo).
- Lunes: plan de la semana · miércoles: seguridad y consejos para la primera quedada · viernes: planes de fin de semana · domingo: grupos de apoyo (sin promesas, con teléfonos de ayuda).
- Con la regla del dueño: se publica solo tras los motores de revisión y llega aviso a Telegram con botón «no publicar».

## Vuelta 2 (06/12/2026) — captación en EE. UU.
- Páginas de búsqueda en la web (ya publicadas): https://realtribu.com/ciudades/en/ (inglés) y https://realtribu.com/ciudades/ (español), 21 ciudades de EE. UU. (Miami primero, Nueva York, Los Ángeles, Chicago, Houston, Dallas, Austin, San Antonio, Orlando, Tampa, Fort Lauderdale, Atlanta, Phoenix, San Diego, San Francisco, Seattle, Denver, Las Vegas, Boston, Washington DC, Philadelphia) y 6 de España. Responden a búsquedas como «make friends in Miami», «meet new people in Miami», «conocer gente en Miami».
- Cada página lleva a la web con la ciudad ya puesta y el país EE. UU.

### Plataformas donde está el cliente (fichas listas; las altas van en autorizaciones)
| Plataforma | Para qué | Texto de la ficha |
|---|---|---|
| Product Hunt | Lanzamiento ante público tecnológico de EE. UU. | «RealTribu — Pick a plan, meet real people in your city. Running, dinner, nightlife, language exchange or dates in 51 countries. Free, Premium €5/mo.» |
| AlternativeTo | Aparecer como alternativa a Meetup, Bumble BFF y Timeleft | Mismo texto + «Free plan with sports and support groups.» |
| BetaList | Primeros usuarios curiosos | Mismo texto |
| Eventbrite (eventos gratis) | Quedadas reales en Miami con enlace a la web | «RealTribu Miami: Coffee & make new friends (free)» |
| Facebook: grupos de Miami (Miami Newcomers, Expats in Miami, Latinos en Miami) | Gente recién llegada | Ver respuestas abajo |
| Nextdoor (página de empresa) | Vecinos que buscan planes | Mismo texto, en inglés y español |

### Respuestas para foros (aportar valor primero; nunca el mismo texto dos veces)
- r/Miami, r/MiamiSocialClub, r/AskNYC, r/LosAngeles, r/MeetNewPeople, r/socialskills:
  EN: «What worked for me in a new city: pick one recurring activity (run club, padel, language exchange) and go 3 weeks in a row — people recognize you by the third time. Apps help to find the first group; I'm building RealTribu (realtribu.com) for exactly that, but the key is repeating the same plan.»
- Grupos hispanos de Miami en Facebook:
  ES: «Si acabas de llegar a Miami, lo que más ayuda es elegir un plan fijo (correr, pádel, intercambio de idiomas) e ir varias semanas seguidas. Si quieres encontrar gente que busque lo mismo, en realtribu.com eliges el plan y ves quién se apunta en tu ciudad. Es gratis.»
- Ritmo: 3 respuestas útiles por semana, adaptadas a cada pregunta. Decir siempre que RealTribu es nuestro.
