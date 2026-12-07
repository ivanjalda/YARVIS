# Kit de empresa completa — LinguaTurbo (linguaturbo.com)

Repositorio: `ivanjalda/Aprende-Idiomas` · Empresa: Community16 LLC · Idiomas de la web: inglés y español · Mercados: EE. UU., España, Australia y Latinoamérica.

## Qué vende (en 5 segundos)
- **Gratis (ya activo):** 15 idiomas empezando por lo que más se usa (verbos, frases, estructuras), retos diarios con rachas y metas tipo app, entrenador con repaso inteligente, resúmenes de 15 exámenes oficiales (Cambridge, IELTS, TOEFL 2026, Duolingo, EOI, DELE, SIELE, DELF, Goethe, CILS, JLPT, HSK 3.0, TOPIK, Celpe-Bras), método «piensa en el idioma», audios propios y Mi espacio con favoritos y progreso.
- **Premium (preparado, «Próximamente», sin precio):** guía PDF profesional de cada idioma (15 × ES/EN, con gráficos y tablas), audios propios, planes de examen, Telegram personal, plan de 30 días para pensar en el idioma, sin publicidad. Muestra gratis ya publicada: `muestras/linguaturbo-guia-ingles-muestra-es.pdf` y `-en.pdf`.
- No hay enlace de Stripe en el repositorio: el producto y el precio propuestos están en autorizaciones.

## Correos (ya activos, reenvían a community16jalda@gmail.com)
- `info@linguaturbo.com` → avisos legales, contacto y chat de atención (ya puesto en la web).
- `social@linguaturbo.com` → para abrir todas las redes y plataformas.

## Redes (ninguna creada todavía; se abren con social@linguaturbo.com)
Nombre propuesto en todas: **@linguaturbo** (si está cogido: @linguaturbo_app / @linguaturbo.official). La disponibilidad se comprueba al crear la cuenta.
- Instagram, Facebook (página), TikTok, YouTube, Pinterest, X.
- Foto de perfil: `img/logo-512.png` · Portadas: `img/banner-1500x500.png` (X/YouTube) y `img/portada-1640x624.png` (Facebook) · Pin: `img/pin-1000x1500.png` · Imagen para compartir: `og.png`.
- Biografía ES: «Aprende cualquier idioma empezando por lo que de verdad se usa. 15 idiomas, retos diarios y resúmenes de exámenes oficiales (Cambridge, IELTS, TOEFL, DELE, EOI). Gratis 👉 linguaturbo.com»
- Biografía EN: «Learn any language starting with what people actually use. 15 languages, daily challenges and official exam summaries (Cambridge, IELTS, TOEFL, DELE). Free 👉 linguaturbo.com»

## Plan de publicaciones (automático y diario; con veto por Telegram cuando se conecten las redes)
El motor ya genera cada día los textos listos para Instagram, Facebook, TikTok, Pinterest, X y Telegram (`publicaciones.json`) con el verbo y la frase del día.
- Lunes: «Palabra del día» en 15 idiomas (carrusel con audio propio).
- Martes: «Así es el examen» (un resumen oficial con el gráfico de pesos).
- Miércoles: «Reto del día» (5 preguntas; respuesta al día siguiente).
- Jueves: técnica para pensar en el idioma (de `metodo_cerebro.json`).
- Viernes: «Falsos amigos» de un idioma.
- Sábado/domingo: muestra gratis de la guía Premium y enlace a la web.
- YouTube Shorts / TikTok: vídeo vertical de 20 s con la frase del día y su audio propio.

## Buscadores y plataformas
- Google Search Console: la propiedad verificada era la dirección antigua (ivanjalda.github.io/Aprende-Idiomas). Falta añadir **linguaturbo.com** como dominio y enviar `sitemap.xml` (autorizaciones).
- Bing: la web avisa a Bing cada día con **IndexNow** (llave publicada en la web; activo desde esta noche). Falta Bing Webmaster Tools con social@ (importar desde Google en 1 clic).
- Pinterest: cuenta de empresa con social@ y reclamar el dominio linguaturbo.com.
- Amazon/marketplaces: no aplica todavía. Más adelante: guías PDF como libros en Amazon KDP (el generador ya las crea).
- Google Business / Bing Places: no aplica (no hay local físico).

## Foros y comunidades (aportar valor, nunca spam)
- EE. UU./internacional: Reddit r/languagelearning, r/learnspanish, r/EnglishLearning, r/IELTS, r/TOEFL, r/LearnJapanese, r/ChineseLanguage, r/French; Quora (aprender idiomas, IELTS/TOEFL).
- España y Latinoamérica: Reddit r/spain y r/askspain (hilos de EOI y Cambridge), Forocoches/ForoEOI (hilos de exámenes), grupos de Telegram de EOI y de Cambridge B2/C1.
- Regla: 1 respuesta útil al día por comunidad, con un dato real de nuestros resúmenes; enlazar solo si ayuda.

## Comparación con la competencia (qué hacen mejor y qué hemos copiado mejorándolo)
- EE. UU.: Duolingo, Babbel, Busuu → rachas, metas diarias, empezar gratis sin registro y oferta clara arriba. **Aplicado:** rachas con fuego, meta diaria (10/20/40 XP), calendario de 28 días, logros, reto del día y bloque «Gratis / Premium» arriba del todo.
- Babbel y Busuu abren con una prueba de nivel. **Aplicado (07/12):** test con reloj en los 15 idiomas (15 preguntas en 6 min), con nota, repaso de fallos con audio, XP, botón para compartir la nota y paso a Premium.
- España: ABA English, academias de EOI/Cambridge → foco en exámenes oficiales y certificado. **Aplicado:** resúmenes oficiales de 15 exámenes con peso de cada parte, consejos, errores y plan de 4 semanas, y guías PDF descargables.
- Lo que ellos no tienen y nosotros sí: 15 idiomas en un sitio, método para pensar en el idioma y aprender varios a la vez, audios propios y Telegram personal.
- Siguiente mejora: modo examen (preguntas tipo test cronometradas) y app instalable en el móvil.

## Atención al cliente
- Chat de la web (ES/EN): responde precio, pagos, cancelar, devoluciones, certificados, cuenta y Telegram; «hablar con una persona» → info@ y, cuando exista el bot, a tu Telegram.
- Devoluciones: solo se preparan; las aprueba el dueño.

## Telegram personal por usuario
- Preparado: `cloudflare/worker.js` (suscriptores en Cloudflare KV privado, enlace personal t.me/<bot>?start=<código>, píldora diaria por usuario, chat a una persona, aviso al dueño de cada alta) con 11 pruebas en seco OK.
- Botón «Conectar mi Telegram» en Mi espacio (sale «muy pronto» hasta que exista el bot).
- Falta crear el bot y desplegar el worker (autorizaciones).

## Conexión con YARVIS
- Director activo cada 3 horas (`director-yarvis.yml` → `yarvis/estado.json`).
- `yarvis/negocio.json` actualizado: oferta, público, Premium propuesto, correos, Telegram personal y publicar_redes = auto_con_veto.
