# Kit de empresa completa — Study Analytic (studyanalytic.com)

Repositorio: `ivanjalda/EXAM-ANALITICS` · Empresa: Community16 LLC · Idiomas: español e inglés.

## Qué vende (en 5 segundos)
- **Gratis:** resúmenes de exámenes oficiales con el % de cada tema, los 8 conceptos con más probabilidad de salir y 3 preguntas repetidas por examen.
- **Premium · 5 €/mes** (enlace de Stripe que ya existía en el repositorio: `https://buy.stripe.com/3cI00kdrubGQ1MadKS1gZ2J`): lista completa de probabilidades, todas las preguntas repetidas con respuesta oficial, simulacro en PDF, exámenes oficiales para descargar, técnica y plan de 30 días.
- Datos reales a 06/12/2026: 94 pruebas analizadas, 919 exámenes oficiales, 35.667 preguntas clasificadas (MIR, EIR, PIR, FIR, BIR, QIR, RFIR, selectividad, oposiciones, SAT, USMLE, LSAT, AP, ciudadanía…).

## Correos (ya activos, reenvían a community16jalda@gmail.com)
- `contacto@studyanalytic.com` → avisos legales, contacto y chat de atención.
- `redes@studyanalytic.com` → para abrir redes y plataformas (hace el papel de social@; no hace falta crear otro).

## Redes (ninguna creada todavía; se abren con redes@)
Nombre propuesto en todas: **@studyanalytic** (si está cogido: @studyanalytic_es / @studyanalyticapp). La disponibilidad se comprueba al crear la cuenta.
- Instagram, Facebook (página), TikTok, YouTube, Pinterest, X.
- Foto de perfil: `img/logo-512.png` · Portada: `img/banner-1500x500.png` (X/YouTube) y `img/portada-1640x624.png` (Facebook).
- Biografía ES: «Aprueba sabiendo qué va a caer. Resúmenes de exámenes oficiales (MIR, EIR, oposiciones, selectividad) con el % de cada tema y preguntas repetidas. Gratis 👉 studyanalytic.com»
- Biografía EN: «Pass knowing what will come up. Official exam summaries (USMLE, SAT, LSAT, AP) with the % of every topic and repeated questions. Free 👉 studyanalytic.com»

## Plan de publicaciones (automático, diario, con veto por Telegram cuando se conecten las redes)
- Lunes: «El tema que más cae en…» (un examen, gráfico de barras con %).
- Martes: «Pregunta que se repite» (enunciado oficial + «¿sabes la respuesta?», respuesta al día siguiente).
- Miércoles: fechas y plazos de convocatorias (BOE / organismo oficial).
- Jueves: «3 conceptos con 100 % de probabilidad» de un examen.
- Viernes: truco de examen basado en datos (ej.: «el 7 % del MIR va en negativo»).
- Sábado/domingo: resumen semanal y enlace a Premium.
- Pinterest: ya existen 11 pines con la marca (`img/pin-*.png`) y el canal RSS `feed.xml` para publicar solo.

## Buscadores y plataformas
- Google Search Console: verificado con etiqueta en la web; mapa del sitio `sitemap.xml` enviado (comprobar que Google ya lo ha leído).
- Bing: la web avisa a Bing cada día con IndexNow (ya funciona). Falta dar de alta Bing Webmaster Tools con redes@ (importar desde Google en 1 clic).
- Pinterest: cuenta de empresa con redes@ y reclamar el dominio studyanalytic.com.
- Amazon/marketplaces: no aplica por ahora (no vende productos físicos). Más adelante: guías en PDF en Amazon KDP.

## Foros y comunidades (aportar valor, nunca spam: responder dudas con un dato y enlazar solo si ayuda)
- EE. UU.: Reddit r/Step1, r/USMLE, r/Sat, r/LSAT, r/APStudents, r/premed; Quora (temas USMLE/SAT).
- España: Reddit r/oposiciones y r/spain (hilos de estudios), grupos de Telegram de MIR/EIR y de selectividad, Quora en español.
- Regla: 1 respuesta útil al día por comunidad, con un dato real de nuestros resúmenes.

## Comparación con la competencia (qué hacen mejor y qué hemos copiado mejorándolo)
- EE. UU.: UWorld, Magoosh, Quizlet → oferta clara arriba, precio visible, prueba gratis, confianza (pago seguro). **Aplicado:** portada nueva con «Aprueba sabiendo qué va a caer», botón gratis + botón Premium 5 €/mes, cifras reales y línea de confianza.
- España: academias AMIR y CTO (MIR/EIR), academias de oposiciones → bancos de preguntas y simulacros. **Aplicado:** simulacro en PDF con las preguntas más probables y respuestas oficiales.
- Siguiente mejora para superar a todos: modo práctica en la web (responder preguntas reales y ver la respuesta oficial) y app móvil instalable.

## Atención al cliente
- Chat de la web (ES/EN): responde qué incluye Premium, cómo se calcula el %, cancelar, pagos, devoluciones y privacidad; lo que no sabe lo pasa a contacto@ (y a Telegram cuando exista el bot).
- Devoluciones: solo se preparan; las aprueba el dueño.

## Telegram personal por usuario
- Preparado en el repositorio: `cloudflare/telegram-worker.js` (guarda los usuarios en Cloudflare KV, privado) y botón «Conectar Telegram» en Mi espacio (sale «Muy pronto» hasta que exista el bot).
- Falta crear el bot y desplegarlo (ver autorizaciones).
