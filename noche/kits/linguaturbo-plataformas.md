# LinguaTurbo — plataformas donde está su cliente (cursos y suscripciones) y foros

LinguaTurbo no vende productos físicos (el punto 18 de Walmart/Target no aplica). Su equivalente son las tiendas de libros, cursos y audio donde busca el estudiante de EE. UU. y España. Todo el material ya existe en el repositorio `Aprende-Idiomas`; las altas de cuenta están en `noche/autorizaciones.md`.

## 1. Amazon KDP (libros Kindle y en papel bajo demanda) — prioridad 1
Material: las guías que crea `premium/generar_guias.py` (15 idiomas × inglés/español, 12 páginas con gráficos). Para Kindle conviene una versión con más páginas (añadir resúmenes de examen y el plan de 30 días); para papel, tamaño 6×9 in.
Ficha propuesta (serie «LinguaTurbo Quick Guides», autor/editorial Community16 LLC):
- Título EN: «Learn Spanish Fast: Key Verbs, Everyday Phrases and a 30-Day Plan (LinguaTurbo Quick Guide)». Igual para los otros 14 idiomas.
- Título ES: «Aprende inglés rápido: verbos clave, frases útiles y plan de 30 días (Guía rápida LinguaTurbo)».
- Descripción EN: «Start speaking from week one with what people actually use: the 15 most useful verbs with pronunciation and examples, 20 everyday phrases, sentence patterns, false friends, a 30/90/180-day plan and a summary of the official exams. Includes a printable 30-day tracker.»
- 7 palabras clave EN: learn spanish fast · spanish for beginners · spanish phrases · spanish verbs · spanish study plan · DELE preparation · spanish workbook.
- 3 categorías: Foreign Language Study & Reference › Spanish · Language Learning › Self-Study · Test Preparation (en los de examen).
- Libros de examen aparte (fuerte demanda en EE. UU.): «TOEFL iBT 2026 Quick Guide», «IELTS vs TOEFL: Which One and How to Pass», «Duolingo English Test Quick Guide» (con `examenes_resumen.json`).
- Necesita: cuenta KDP con el EIN de Community16 LLC (entrevista fiscal), cuenta bancaria para cobros y aprobar precio → autorizaciones.

## 2. Gumroad o Payhip (venta directa de las guías PDF y del pack Premium)
- Producto 1: «LinguaTurbo Premium Pack — 15 language guides (PDF, EN/ES)». Producto 2: guía suelta por idioma.
- Ventaja: venden a todo el mundo con tarjeta y PayPal, y se enlazan desde la web y las redes sin esperar a Stripe.
- Texto de la ficha: el mismo de KDP + «Instant PDF download · 12 pages with charts · English and Spanish versions».
- Necesita: abrir cuenta y aprobar precio → autorizaciones.

## 3. Teachers Pay Teachers (profesores de EE. UU.)
- Lo que más se compra allí: fichas imprimibles. Encaja: «Spanish Verbs & Phrases Printable Pack», «30-Day Language Study Tracker», «Official Exam Cheat Sheets».
- Gratis para subir recursos gratuitos (sirve para atraer tráfico a la web); vender requiere su plan de vendedor → autorizaciones.

## 4. Podcast de la píldora diaria (Spotify, Apple Podcasts, YouTube Music)
- «LinguaTurbo Daily Pill»: 1 minuto al día con la frase y el verbo del día en su audio propio. Se publica solo por RSS.
- Preparable sin permiso: el motor ya crea los audios; falta el episodio diario y el `podcast.xml` (siguiente mejora técnica).
- Alta: Spotify for Creators y Apple Podcasts Connect con social@linguaturbo.com → autorizaciones.

## 5. Directorios gratis (enlaces que Google valora y tráfico de gente que busca apps de idiomas)
- AlternativeTo (alternativa a Duolingo, Babbel, Busuu), Product Hunt (lanzamiento), SaaSHub, «Language learning resources» en listas de GitHub (awesome-language-learning).
- Texto corto EN: «LinguaTurbo — learn 15 languages starting with what people actually use: daily challenges and streaks, audio, a smart trainer and free official exam guides (TOEFL 2026, IELTS, DELE). Free to start.»
- Alta con social@ → autorizaciones.

## 6. Google y Bing (fichas)
- Hecho: Google Search Console verificado para linguaturbo.com y mapa del sitio enviado; datos estructurados en las 53 guías (Course, FAQPage, BreadcrumbList) y en la portada (Organization, Course).
- Hecho: aviso diario a Bing por IndexNow con las 70+ páginas.
- No aplica Google Business Profile ni Bing Places (no hay local físico).

## 7. Foros y comunidades — respuestas listas (aportar valor; enlazar solo si ayuda; 1 al día por comunidad)
Cada respuesta usa solo datos reales de la web. Se publican a mano o por la cuenta de la marca cuando exista.

1. **r/TOEFL · «What changed in the TOEFL in 2026?»** — «Since January 2026 the TOEFL iBT has new tasks (Build a Sentence, Write an Email, Listen and Repeat, Take an Interview), it's about 90 minutes of testing and each section is scored 1–6 (with a comparable 0–120 for two years). Old 0–120 practice books don't match the new format, so practise with ETS's 2026 material. I summarised the parts and weights here: https://linguaturbo.com/guides/toefl-ibt.html»
2. **r/IELTS · «IELTS or TOEFL for a US university?»** — «Check your university's page first: most US universities accept both. The real difference is format: TOEFL is shorter since 2026 and fully on screen; IELTS has a face-to-face speaking test. Side-by-side comparison with official sources: https://linguaturbo.com/guides/ielts-vs-toefl.html»
3. **r/languagelearning · «Fastest way to start a new language?»** — «Start with the ~15 most frequent verbs and ~20 survival phrases, review them with spaced repetition (a few minutes a day) and speak out loud from day one. Then add sentence patterns ("I want to + verb"). I keep free lists like that for 15 languages: https://linguaturbo.com/guides/»
4. **r/learnspanish · «How long to learn Spanish?»** — «The US Foreign Service Institute estimates about 600–750 class hours for an English speaker to reach professional level, but basic conversation comes much sooner if you start with high-frequency verbs and phrases. Free 30/90/180-day plans: https://linguaturbo.com/guides/learn-spanish.html»
5. **r/languagelearning · «How do I stop translating in my head?»** — «Inner monologue (narrate what you do in the language), labelling objects at home and short daily voice notes work well because they force retrieval. 8 techniques step by step: https://linguaturbo.com/guides/how-to-think-in-another-language.html»
6. **Foro EOI / r/askspain · «¿Cómo es el examen de certificado de la EOI?»** — «Desde el RD 1/2019 son cinco partes que pesan lo mismo (20 % cada una): comprensión escrita, comprensión oral, producción escrita, producción oral y mediación. Necesitas al menos el 65 % en total y el 50 % en cada parte. Resumen con plan de 4 semanas: https://linguaturbo.com/guias/eoi-certificado.html»
7. **r/spain / grupos Cambridge · «¿B2 First o C1 Advanced?»** — «Depende de lo que te pidan (oposición, máster, empresa). Los dos tienen 4 partes; Reading and Use of English pesa el 40 % y las otras tres el 20 % cada una. Guías: https://linguaturbo.com/guias/cambridge-b2-first.html y https://linguaturbo.com/guias/cambridge-c1-advanced.html»
8. **Quora EN · «What is the easiest language for English speakers?»** — «By the official FSI estimates, Spanish, French, Italian, Portuguese and Dutch are among the fastest (around 600–750 class hours), while Arabic, Chinese, Japanese and Korean take the longest. Full ranking: https://linguaturbo.com/guides/easiest-languages-to-learn.html»

## 8. Presencia total (punto 32 · 07/12) — fichas listas para lo que faltaba
Ritmo: como mucho 3 altas nuevas por plataforma y día. Todas con social@linguaturbo.com, el logo (img/logo-512.png) y la portada (img/banner-1500x500.png, img/portada-1640x624.png). El dueño solo pone contraseña, teléfono o código.

**Redes que faltaban en el paquete común** (además de Instagram, Facebook, TikTok, YouTube, Pinterest y X):
- Threads: se abre desde el Instagram @linguaturbo con la misma biografía.
- Página de LinkedIn «LinguaTurbo» (empresa: Community16 LLC · sector E-learning · Albuquerque, NM). Descripción EN: «LinguaTurbo helps adults learn any of 15 languages starting with what people actually use, and prepare official exams (TOEFL 2026, IELTS, Cambridge, DELE, Goethe, JLPT, HSK). Free to start at linguaturbo.com.» Ideal para TOEFL/IELTS de profesionales que emigran.
- Canal de Telegram «LinguaTurbo · Daily Pill» (público, la píldora del día) además del bot personal.
- Reddit (cuenta u/linguaturbo) y Quora (perfil de marca): las 8 respuestas del apartado 7, una al día como máximo por comunidad.

**Cursos, libros y guías:**
- Udemy · curso gratis primero (Udemy permite cursos gratis de hasta 2 h, ideal para llevar alumnos a la web): «Learn Any Language Fast: The 15 Verbs and 20 Phrases That Matter Most». Lecciones: 1) Por qué empezar por lo más usado; 2) Los 15 verbos clave (vídeo por idioma con el audio propio); 3) 20 frases de supervivencia; 4) Pensar en el idioma (metodo_cerebro.json); 5) Tu plan de 30 días; 6) Test con reloj en linguaturbo.com. Después, uno de pago por examen («TOEFL iBT 2026 in 4 Weeks», con examenes_resumen.json); precio lo aprueba el dueño.
- Hotmart (fuerte en hispanos de EE. UU. y Latinoamérica): producto «Pack LinguaTurbo: 15 guías de idiomas en PDF (ES/EN)» y, aparte, «Prepara tu examen oficial en 4 semanas». Mismo texto que KDP.
- Google Play Libros y Apple Books: los mismos ePub/PDF de la serie «LinguaTurbo Quick Guides» (apartado 1), autor y editorial Community16 LLC.
- Teachable (escuela propia «LinguaTurbo Academy»): el curso de examen en vídeo; el plan gratis de Teachable cobra comisión por venta, así que solo cuando haya curso grabado.
- Payhip / Gumroad y Teachers Pay Teachers: ya en el apartado 2 y 3.
- Directorios de servicios (Product Hunt, AlternativeTo, SaaSHub): ya en el apartado 5; añadir G2 (categoría Language Learning) e Indie Hackers (historia del lanzamiento).
