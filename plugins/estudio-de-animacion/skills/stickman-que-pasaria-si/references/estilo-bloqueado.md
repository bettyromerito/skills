# Estilo visual bloqueado

Todos los videos de esta skill comparten la misma identidad: monitos de palito minimalistas en 2D plano. Este archivo tiene (1) la descripción del estilo, (2) el bloque fijo que se pega en cada prompt y (3) las plantillas de la biblia de producción.

## 1. El estilo en pocas palabras

**Personajes**
- Monito de palito negro: cabeza circular negra y rellena, torso, brazos y piernas como líneas negras finas de grosor uniforme.
- Ojos blancos grandes y simples con pupila negra; la expresión se cuenta con los ojos y las cejas (sorpresa, miedo, confianza, confusión, alegría, determinación).
- Sin boca o con una boca mínima. Sin dedos, sin anatomía realista.
- Cada personaje recurrente se distingue por **un accesorio y un color de acento** (gorra roja, lentes azules, bata blanca, bufanda amarilla). Nada más.
- Proporciones constantes: cabeza grande (aprox. un cuarto de la altura total), piernas largas.

**Escenarios**
- Escenas normales: fondo crema, blanco roto o color claro liso, con una línea de suelo y muy pocos elementos.
- Escenas de tensión: fondos oscuros (azul noche, morado, negro) con luz dramática controlada.
- Objetos simples y reconocibles, de formas planas (reloj, edificio, laboratorio, coche).

**Color:** negro dominante en personajes. Acentos apagados (rojo, azul, amarillo, verde) solo cuando cuentan algo.

**Cámara:** planos generales para situar, medios para acción, primeros planos de los ojos en momentos clave, travellings al correr, empujes y alejamientos dramáticos, cámara lenta y congelados en el clímax. La cámara siempre sirve a la historia.

## 2. Bloque fijo para pegar en cada prompt (en inglés)

Pega este bloque completo en cada prompt de imagen y de video, sin resumirlo:

```
STYLE (LOCKED): Minimalist flat 2D stickman cartoon animation. Characters are black stick figures: solid black circular heads, thin uniform black lines for torso, arms and legs, large simple white eyes with black pupils, expressions shown through eyes and eyebrows only, no detailed mouth, no fingers, no realistic anatomy. Clean vector look, flat colors, no gradients on characters, no textures. Backgrounds: plain cream/off-white or light solid color with a simple ground line and minimal readable props for normal scenes; darker controlled dramatic lighting only for tense scenes. Black is the dominant character color; muted red, blue, yellow or green accents only where they matter to the story. Smooth, expressive, readable motion. Cinematic but uncluttered composition. Character-specific features written in each CHARACTER block (hair, eye color, eyelashes, clothing, accessories) override these defaults; the round black head and stick body never change.
```

Bloque negativo (va al final de cada prompt):

```
AVOID: photorealism, 3D rendering, realistic human anatomy, detailed faces, textures, busy or detailed backgrounds, random costume or color changes, changes to head shape or body proportions, extra characters not described, on-screen text or subtitles unless specified, watermarks, logos, real brands, real people.
```

## 3. Biblia de producción

### Ficha de personaje (una por personaje recurrente)

Escríbela en inglés, porque se pega tal cual en los prompts:

```
CHARACTER "YOU" (LOCKED): black stick figure, solid black round head about one quarter of total height, large white oval eyes with black pupils, thin black limbs of equal thickness, long legs. Signature accessory: small red baseball cap worn forward. Accent color: muted red (#C0392B). Default posture: upright, curious, slightly leaning forward. Expression range: surprised, excited, worried, determined.
```

Campos obligatorios: nombre corto en mayúsculas, cabeza, ojos, proporciones, accesorio firma, color de acento (con código), postura habitual, rango de expresiones.

Reglas:
- Máximo 3 personajes recurrentes por video; los extras son "background stick figures, no accessories".
- Accesorios distintos y colores distintos entre personajes para que se reconozcan a tamaño de móvil.
- El protagonista suele ser `YOU` (la historia va en segunda persona).

### Entornos

Una línea por entorno, en inglés, para reutilizar:

```
ENVIRONMENT "CITY STREET": plain cream background, single grey ground line, three simple flat grey buildings with yellow windows on the right, nothing else.
```

### Resumen para presentar a la persona

Presenta la biblia como tabla corta en español: personaje, accesorio, color, personalidad. Debajo, entornos y paleta en una línea cada uno.

## 4. Personalizar personajes

El protagonista de serie es el monito con gorra roja (ficha `YOU` de arriba). Cualquiera se puede cambiar. Ofrece este menú en un solo mensaje para que la persona responda todo junto:

> Dime lo que quieras de esta lista (lo que no digas, lo elijo yo):
> - **Chico o chica**
> - **Pelo:** sin pelo, corto, de punta, rizos, melena, largo, coleta, dos coletas o moño · y su color (castaño, rubio, pelirrojo, negro, rosa, azul...)
> - **Ojos:** blancos de serie o de color (verde, azul, marrón, morado, dorado...) · con o sin pestañas
> - **Ropa:** nada (monito clásico), camiseta, falda, vestido, bata de científico o capa · y su color
> - **Accesorio:** gorra, lentes, lazo, bufanda, corona, auriculares (puede ser más de uno)
> - **Color favorito** (para el accesorio y los detalles)

**Esencia que no cambia:** cabeza redonda negra, cuerpo y extremidades de palito, 2D plano. Si piden algo fuera de eso (cara realista, cuerpo musculoso, un personaje famoso), di en una frase que rompería el estilo y ofrece lo más cercano dentro de él.

**Chica sin estereotipos obligatorios:** "chica" no obliga a falda ni pestañas; si solo dice "chica", usa pelo largo o coleta y pregunta nada más. Respeta exactamente lo que pida.

**Contraste:** el pelo negro se pierde sobre la cabeza negra; úsalo gris muy oscuro (#4A4A4A) en el modo código y escribe "very dark charcoal hair with a subtle lighter edge" en los prompts.

### Vocabulario para la ficha en inglés

- Pelo: short hair, spiky hair, curly afro hair, shoulder-length bob, long straight hair, single ponytail, two pigtails, top bun, bald.
- Ojos de color: "large white oval eyes with [green] irises and black pupils"; pestañas: "three small white eyelashes on the outer corner of each eye".
- Ropa: simple flat [purple] A-line skirt; flat [pink] sleeveless dress; white lab coat; flat [red] cape; flat [green] t-shirt.
- Accesorios: small [red] baseball cap, round [blue] glasses, [purple] hair bow, [yellow] scarf, small gold crown, [green] headphones.

Ejemplo de ficha personalizada:

```
CHARACTER "YOU" (LOCKED): black stick figure girl, solid black round head about one quarter of total height, large white oval eyes with green irises and black pupils, three small white eyelashes on the outer corner of each eye, thin black limbs of equal thickness, long legs. Hair: chestnut brown single ponytail tied with a small purple band, side fringe. Clothing: simple flat purple A-line skirt. Accent color: purple (#8E5BC9). Default posture: confident, upright. Expression range: surprised, excited, worried, determined.
```

## 5. Ficha para guardar

Cuando el protagonista sea nuevo o personalizado, entrégalo así, en un solo bloque de código, para que la persona lo copie a sus notas y lo pegue en su próximo video:

```
=== MI PERSONAJE: [nombre que le dé la persona] ===
Descripción: [una frase en español]

FICHA PARA PROMPTS:
CHARACTER "YOU" (LOCKED): [ficha completa en inglés]

FICHA PARA MODO CÓDIGO:
"tu": {"pelo": "coleta", "color_pelo": "castaño", "ojos": "verde", "pestañas": true, "ropa": "falda", "color_ropa": "morado", "acento": "morado"}
=== FIN ===
```

Cuando alguien pegue una ficha así, úsala exactamente; no la rediseñes.
