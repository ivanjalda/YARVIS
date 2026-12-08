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

---
## Vuelta EE. UU. (07/12/2026): primera venta en EE. UU.

### Páginas de búsqueda ya publicadas (44, inglés y español)
- Inglés: https://studyanalytic.com/us/index.html — USMLE most tested topics, U.S. citizenship test questions, LSAT question types, ACT, 10 AP, GRE, GRE Subject, TOEFL, IELTS, MPRE, UBE/MBE, MEE.
- Español (hispanos de EE. UU.): https://studyanalytic.com/es-us/index.html — p. ej. «preguntas del examen de ciudadanía americana», «temas más preguntados del USMLE».
- Cada página: tabla de temas con % real, conceptos que se repiten, preguntas frecuentes (FAQ para Google), botones a resumen gratis, práctica y Premium, y el aviso «se cobra en euros, tu tarjeta lo convierte a dólares».
- Se regeneran solas cada día y entran en el sitemap en cuanto se fusione la PR #2.

### Fichas para Google y Bing (ya hechas en el código, sin cuenta nueva)
- Datos estructurados Article + FAQPage en cada página de EE. UU.; Product en la portada; hreflang inglés↔español; canonical.
- Cuando Bing Webmaster esté dado de alta (ya apuntado), enviar `https://studyanalytic.com/sitemap.xml`; en Google Search Console reenviar el mismo sitemap tras fusionar la PR #2.
- Consultas objetivo (EE. UU.): «usmle most tested topics», «high yield usmle topics», «us citizenship test questions», «100 civics questions» (2008) / «128 civics questions» (2025), «preguntas examen ciudadania americana en español», «lsat question types frequency», «ap biology frq topics», «mee most tested subjects».

### Foros y comunidades de EE. UU. (respuestas listas; publicar desde la cuenta de la marca cuando exista, aportando el dato y el enlace solo si ayuda)
- r/Step1, r/step2, r/medicalschool — «In the official NBME/FSMB sample tests we classified, the biggest blocks were surgery & emergency medicine (13.8%), GI (11.3%) and cardio (8.8%). Free breakdown by topic: https://studyanalytic.com/us/usmle-most-tested-topics.html»
- r/USCIS, r/immigration, grupos de Facebook de ciudadanía, foros en español (Univision comunidad, r/inmigracion) — «Si estudias para la ciudadanía: en las preguntas oficiales de USCIS lo que más pesa es Principios de la democracia (20 %), el Congreso (13 %) y el federalismo (12 %). Tienes práctica gratis en español: https://studyanalytic.com/es-us/preguntas-examen-ciudadania-americana.html»
- r/LSAT, r/lawschooladmissions — «In the released LSATs we analysed, inference/must-be-true questions were ~21% of everything, comparative passages 12.5% and flaw questions 11%. Free table: https://studyanalytic.com/us/lsat-question-types-frequency.html»
- r/barexam — «In the 11 official MEE releases we classified, Contracts & Sales came up most (25%), then Wills/Trusts (16%) and Business Associations (15%): https://studyanalytic.com/us/mee-most-tested-subjects.html»
- r/APStudents, r/APbio — «Across 4 years of official AP Bio FRQs: Chemistry of life 28%, Gene expression 16%, Experimental design 15%: https://studyanalytic.com/us/ap-biology-most-tested-topics.html»
- r/ACT — «In the official ACT practice tests we analysed, English style & concision was the single biggest block (15%): https://studyanalytic.com/us/act-most-tested-topics.html»
- Quora (EN y ES): mismas cifras en preguntas tipo «What is most tested on…?».
- Regla: una respuesta útil por hilo, sin repetir el mismo texto en el mismo día, siempre con la cifra real.

### Entrada en plataformas de cursos y material (preparado; las altas van en autorizaciones)
- Gumroad o Payhip: vender el simulacro en PDF y la lista de probabilidades por examen (USMLE, ciudadanía, LSAT, MEE) como descarga suelta; sin cuota mensual, comisión por venta. Ficha: título «<Examen>: most likely questions from official exams (PDF)», portada con logo, descripción con las cifras de la página de EE. UU.
- Teachers Pay Teachers: hojas de práctica de AP y de ciudadanía para profesores (público clave en EE. UU.).
- Udemy (cuenta de instructor gratis): curso corto «U.S. Citizenship Test 2025: study by topic» con la práctica oficial; enlaza a la web.
- Product Hunt: lanzamiento gratuito de Study Analytic como herramienta.
- La web ya se instala como app (sin pagar tiendas).

### Punto 32 · plataformas de cursos, libros y guías (08/12/2026)
Producto base para todas: «<Examen>: the most likely questions, from official exams» (PDF con logo, EN; versión ES para ciudadanía y oposiciones). Portada 1600×2560 con logo y color de marca; descripción con las cifras reales de la página de EE. UU. del examen.
- Hotmart: mismo PDF como producto digital; Hotmart es fuerte con hispanos de EE. UU. y Latinoamérica → priorizar «Examen de ciudadanía americana en español».
- Amazon KDP (Kindle y papel): «U.S. Citizenship Test by Topic» (EN) y «Examen de ciudadanía americana por temas» (ES), con las preguntas oficiales de USCIS (dominio público) ordenadas por peso real.
- Google Play Libros (Partner Center) y Apple Books for Authors: las mismas dos ediciones.
- Udemy: curso corto gratis «U.S. Citizenship Interview: practice by topic» que enlaza al simulacro.
- Teachers Pay Teachers: hojas de práctica AP (Biology, Calculus, US History) por tema.
- Product Hunt: lanzamiento «Study Analytic — know what's on your exam before you sit it».
Todo con redes@studyanalytic.com; cada alta en autorizaciones.md.
