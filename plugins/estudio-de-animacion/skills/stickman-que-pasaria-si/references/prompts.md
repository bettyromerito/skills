# Prompts etiquetados

La persona copia y pega sin leer, así que cada prompt dice por sí mismo qué es y qué adjuntar.

## Orden de entrega

1. Fichas de personaje: `🧍 FICHA YOU`, `🧍 FICHA BOSS`…
2. Por cada segmento: primero `🖼️ IMAGEN SEG_01` (fotograma inicial) y después `🎬 VIDEO SEG_01`. Nunca un video antes de su imagen.

Al principio de cada tanda, una línea de orden:
`Orden: ficha YOU → imagen SEG_01 → video SEG_01 → imagen SEG_02 → video SEG_02`

## Estructura de cada prompt

- Encabezado visible fuera del bloque: `### 🖼️ IMAGEN SEG_01` o `### 🎬 VIDEO SEG_01`.
- Cada prompt en su propio bloque de código.
- Primera línea dentro del bloque: la etiqueta en inglés. Siempre termina con la frase que evita que el generador la dibuje.
- Después: formato, bloque fijo de estilo, fichas completas de los personajes que salen, la escena, y al final el bloque AVOID.

### Etiqueta de ficha

`CHARACTER SHEET PROMPT — YOU. Generate once and save it; you will attach it to every image of this character. (This label is not part of the image; do not render it as text.)`

### Etiqueta de imagen de segmento

`IMAGE PROMPT — SEG_01, first frame. ATTACH CHARACTER SHEET: YOU. (This label is not part of the image; do not render it as text.)`

Si no sale ningún personaje: `No character sheet needed.` Si salen varios: `ATTACH CHARACTER SHEETS: YOU, BOSS.`

### Etiqueta de video

`VIDEO PROMPT — SEG_01. 15 seconds, 9:16. Attach IMAGE SEG_01 as the first frame. (This label is not part of the video; do not render it as text.)`

Usa la duración y el formato elegidos. Si el generador acepta más referencias, añade: `Also attach CHARACTER SHEET: YOU as reference.`

## Prompt de ficha de personaje

```
CHARACTER SHEET PROMPT — YOU. Generate once and save it; you will attach it to every image of this character. (This label is not part of the image; do not render it as text.)

Character turnaround sheet on a plain off-white background: the same character shown front view, side view and three-quarter view, plus four small head close-ups showing surprised, worried, happy and determined eyes. Aspect ratio 16:9.

[BLOQUE STYLE (LOCKED) completo]

[FICHA CHARACTER "YOU" (LOCKED) completa]

AVOID: [bloque AVOID completo]
```

## Prompt de imagen (fotograma inicial del segmento)

Describe el primer instante del segmento: dónde está cada personaje, pose, expresión, entorno, encuadre y luz. Debe empalmar con el último instante del segmento anterior.

## Prompt de video

Secciones, en este orden (en inglés):

1. Etiqueta.
2. `FORMAT:` formato y duración.
3. `STYLE (LOCKED):` bloque fijo completo.
4. `CHARACTERS (LOCKED):` ficha completa de cada personaje que sale.
5. `ENVIRONMENT:` entorno de la biblia.
6. `TIMELINE:` qué pasa en cada tramo (`0–3s: …`, `3–8s: …`, `8–15s: …`), acciones concretas y visibles.
7. `CAMERA:` encuadres, movimientos, cortes.
8. `MOOD:` emoción del segmento.
9. `AUDIO:` según la voz elegida (ver abajo), siempre con una línea `SFX:` que pone efectos concretos con su segundo, sacados del TIMELINE (whoosh al correr, golpe al caer, tic-tac del reloj, zumbido en momentos de tensión). Los efectos van en todos los clips, también cuando la voz se graba aparte: al unir los clips quedan sonando por debajo de la locución.
10. `CONTINUITY:` cómo empieza (empalma con el final del segmento anterior) y cómo termina (prepara el siguiente). En SEG_01: "Opening shot of the story." En el último: "Final shot, end on a held frame."
11. `AVOID:` bloque negativo completo + `do not restart the story, do not repeat previous scenes, no title cards`.

### AUDIO con voz dentro del clip

```
AUDIO: Native narration. One adult narrator, warm, clear, medium-low pitch, calm documentary delivery with natural pauses, neutral Latin American Spanish with no regional slang. Narration must say exactly, word for word: "[narración del segmento en español]". Time the narration to the actions in the timeline. No background music.
SFX: [efectos con su segundo, por ejemplo: 0s soft cartoon whoosh as YOU moves, 8s light pop, 12s ticking clock]. Clean cartoon sound effects, kept below the narration.
```

Si el video es en inglés, cambia el idioma y la línea de acento.

### AUDIO con voz aparte

```
AUDIO: No narration, no voice, no dialogue, no music. Cartoon sound effects only, clear and well timed to the action, moderate volume so a voiceover can sit on top later. Pacing guide for the voiceover (do not speak it): [narración del segmento].
SFX: [efectos con su segundo, por ejemplo: 3s fast whoosh, 4-8s quick light footsteps, 12s ticking clock].
```

## Ejemplo completo de un segmento

### 🖼️ IMAGEN SEG_01

```
IMAGE PROMPT — SEG_01, first frame. ATTACH CHARACTER SHEET: YOU. (This label is not part of the image; do not render it as text.)

Aspect ratio 9:16.

STYLE (LOCKED): Minimalist flat 2D stickman cartoon animation. Characters are black stick figures: solid black circular heads, thin uniform black lines for torso, arms and legs, large simple white eyes with black pupils, expressions shown through eyes and eyebrows only, no detailed mouth, no fingers, no realistic anatomy. Clean vector look, flat colors, no gradients on characters, no textures. Backgrounds: plain cream/off-white or light solid color with a simple ground line and minimal readable props for normal scenes; darker controlled dramatic lighting only for tense scenes. Black is the dominant character color; muted red, blue, yellow or green accents only where they matter to the story. Smooth, expressive, readable motion. Cinematic but uncluttered composition. Character-specific features written in each CHARACTER block (hair, eye color, eyelashes, clothing, accessories) override these defaults; the round black head and stick body never change.

CHARACTER "YOU" (LOCKED): black stick figure, solid black round head about one quarter of total height, large white oval eyes with black pupils, thin black limbs of equal thickness, long legs. Signature accessory: small red baseball cap worn forward. Accent color: muted red (#C0392B). Default posture: upright, curious, slightly leaning forward. Expression range: surprised, excited, worried, determined.

SCENE: Simple bedroom on a cream background: a flat bed on the left, a round alarm clock on a small table showing 7:00. YOU sits up in bed, eyes wide open with surprise, one hand raised in front of the face, looking at the hand. Medium shot, character centered in the lower half, empty space above.

AVOID: photorealism, 3D rendering, realistic human anatomy, detailed faces, textures, busy or detailed backgrounds, random costume or color changes, changes to head shape or body proportions, extra characters not described, on-screen text or subtitles unless specified, watermarks, logos, real brands, real people.
```

### 🎬 VIDEO SEG_01

```
VIDEO PROMPT — SEG_01. 15 seconds, 9:16. Attach IMAGE SEG_01 as the first frame. (This label is not part of the video; do not render it as text.)

FORMAT: 9:16 vertical, 15 seconds.

STYLE (LOCKED): [bloque completo, igual que arriba]

CHARACTERS (LOCKED): [ficha completa de YOU, igual que arriba]

ENVIRONMENT: Simple bedroom, cream background, flat bed, round alarm clock.

TIMELINE:
0–3s: YOU sits in bed staring at the raised hand; the hand flickers with tiny speed blur.
3–8s: YOU jumps out of bed; the movement is so fast the character leaves a short trail of motion lines; the room objects stay perfectly still.
8–12s: YOU is suddenly fully dressed by the door, cap on, the bed already made behind.
12–15s: Close-up on the alarm clock: the second hand barely moves. Hold.

CAMERA: Medium shot, quick whip pan following YOU to the door, then a slow push-in on the clock.

MOOD: Curiosity turning into excitement, with a hint of unease at the end.

AUDIO: Native narration. One adult narrator, warm, clear, medium-low pitch, calm documentary delivery with natural pauses, neutral Latin American Spanish with no regional slang. Narration must say exactly, word for word: "Imagina que despiertas y todo a tu alrededor va diez veces más lento. Te vistes, tiendes la cama y sales… y el reloj apenas se ha movido un segundo." Time the narration to the actions in the timeline. No background music.
SFX: 0s soft rustle as YOU sits up, 3s fast cartoon whoosh, 8s light pop as YOU appears by the door, 12-15s slow ticking clock. Clean cartoon sound effects, kept below the narration.

CONTINUITY: Opening shot of the story. Ends on the alarm clock close-up; SEG_02 starts in the street outside.

AVOID: [bloque AVOID completo], do not restart the story, do not repeat previous scenes, no title cards.
```

En la entrega real, **no** uses "[bloque completo, igual que arriba]": pega los bloques enteros en cada prompt. Aquí se abrevian solo para no repetir el ejemplo.

## Texto de locución (si la voz va aparte)

Entrega un bloque de código limpio con la narración aprobada palabra por palabra, separada por segmento con una línea en blanco y sin etiquetas dentro del bloque. Recomienda grabar o generar la voz completa de una vez (mismo narrador de principio a fin) y subirla junto con los clips para unirlos.

## Mini guía de uso (para cerrar el paso 7)

Explícala en 4 líneas:
1. Genera primero las fichas de personaje y guárdalas.
2. Para cada segmento: genera la imagen adjuntando la ficha; luego genera el video adjuntando esa imagen como primer fotograma.
3. Nombra los clips SEG_01, SEG_02… para no perder el orden.
4. Si un clip sale con el personaje cambiado, regenera ese clip; no sigas con uno que rompe la continuidad.
