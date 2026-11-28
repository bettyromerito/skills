---
name: "motion-graphics-escenas-etiquetas"
description: "Úsala junto con motion-graphics-escenas al entregar prompts: cada prompt de imagen y de video va en su bloque con etiqueta interna (tipo, línea, beat, qué adjuntar), en orden imagen y luego video."
---

# Formato de entrega con etiquetas (complemento de motion-graphics-escenas)

Aplica estas reglas en la Etapa 6 de `motion-graphics-escenas` (y en cualquier entrega de prompts de imagen y de video para escenas). Las reglas de producción de esa skill no cambian; esta solo define cómo se presentan los prompts. La persona suele copiar todo y pegar sin leer, así que cada prompt debe decir por sí mismo qué es y qué adjuntar.

## Orden de entrega

Por cada línea del guion: primero los prompts de imagen de sus beats, en orden, y después el prompt de video de esa línea. Nunca pongas un video antes de sus imágenes.

Al inicio de cada tanda, escribe una línea de orden, por ejemplo: `Orden: imagen 1.1 → imagen 1.2 → video 1 → imagen 2.1 → imagen 2.2 → video 2`.

## Estructura de cada prompt

- Cada prompt va en su propio bloque de código.
- Encima del bloque, un encabezado visible con emoji: `### 🖼️ IMAGEN 1.1` (línea.beat) o `### 🎬 VIDEO 1` (número de línea).
- La primera línea dentro del bloque es una etiqueta en inglés, y la última frase de la etiqueta evita que el generador la dibuje como texto.
- No metas notas explicativas dentro del bloque salvo la etiqueta y las instrucciones de producción habituales.

### Etiqueta de imagen

`IMAGE PROMPT — Line N, Beat M. ` seguido de una de estas dos frases:
- Con personaje: `ATTACH THE CHARACTER REFERENCE SHEET.`
- Sin personaje: `No character sheet needed.`

Si la línea tiene un solo beat, usa `Line N, single beat.` Termina con: `(This label is not part of the image; do not render it as text.)`

### Etiqueta de video

`VIDEO PROMPT — Line N. ` seguido del modelo y la duración si la persona los indicó (por ejemplo `Omni model, 10 seconds, 16:9.`; si no indicó modelo, escribe solo `10 seconds, 16:9.`), y después el orden de adjuntos: `Attach Image N.1 first and Image N.2 second.` (o `Attach Image N.1 only.` si hay una sola imagen). Termina con: `(This label is not part of the video; do not render it as text.)`

El orden de adjuntos debe coincidir con la numeración «Reference Image 1 / 2» que usa el prompt de video.

## Cierre de la entrega

Termina con un resumen breve: qué imágenes llevan la ficha del personaje adjunta y cuántas imágenes lleva cada video.

## Texto para voz

Si la persona pide el texto para generar la voz, entrégalo como un bloque de código limpio con el guion aprobado palabra por palabra (una línea de guion por párrafo), sin etiquetas ni numeración, y sugiere generar la voz por línea para sincronizar con las escenas de 10 s.

## Tono

Español neutro y estándar, sin voseo ni jerga argentina, con lenguaje masculino genérico. Los prompts van en inglés; el texto en pantalla, en el idioma del guion.