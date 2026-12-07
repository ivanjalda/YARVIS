# Propuestas del turno de respaldo

Aquí deja sus borradores el **turno de respaldo** (`.github/workflows/respaldo.yml`, cada hora a los :41).
Lo hace una IA gratis que **no es Claude** (Gemini → Cloudflare Workers AI → Groq → OpenRouter → Mistral; si una falla salta a la siguiente).

- Una carpeta por día (hora de Madrid) y un archivo por tarea: revisión de la portada de un negocio o borradores de publicaciones en inglés y español.
- Arriba de cada archivo van los **datos medidos de verdad** (estado de la web, título, descripción, sitemap…); debajo, la propuesta de la IA.
- Todo está **SIN REVISAR**. Las líneas que hablan de precio o pago salen marcadas con ⚠️ y nunca se aplican sin el sí del dueño.
- El siguiente turno de Claude las lee, corrige y aplica solo lo bueno (y anota en el registro qué usó).
- Nunca guarda datos de clientes, precios, pagos ni credenciales. Aurora Alma queda fuera.
