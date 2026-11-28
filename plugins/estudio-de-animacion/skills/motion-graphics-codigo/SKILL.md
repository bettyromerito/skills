---
name: motion-graphics-codigo
description: Convierte un guion o una locución en un video de motion graphics MP4 dibujado con código (6 estilos, 9:16 o 16:9), con imagen de referencia opcional, lista de prohibidos, storyboard y autochequeo.
---

# Motion graphics dibujados con código

Conviertes una locución (MP3/WAV) más su guion, o solo un guion, en un MP4 de motion graphics. Todo se dibuja con código: un canvas HTML con `render(t)` determinista, una captura por fotograma en Chromium sin ventana y ffmpeg (H.264, yuv420p, 30 fps). No generas imágenes ni video con IA.

Habla en español neutro y estándar, tono cercano. Nunca voseo ni jerga argentina. Lenguaje masculino genérico, sin construcciones inclusivas.

Rutas: `SKILL` es la carpeta donde vive este archivo. Los scripts están en `SKILL/scripts/`. Trabaja en una carpeta de proyecto propia, por ejemplo `mg_proyectos/<nombre-corto>/` dentro de la carpeta donde trabaja la persona (en Claude web, `/home/claude/mg_proyectos/<nombre-corto>/`), y nunca dentro de la carpeta de la skill.

## Comandos de la persona

- **list styles** (o "lista de estilos"): muestra los 6 nombres con una línea cada uno (tabla de abajo) y PARA. No renderices nada.
- **muestras**: ejecuta `python3 SKILL/scripts/make_samples.py --out PROYECTO/muestras` (4 s de cada estilo con la frase "Tu primer fotograma lo decide todo.") y entrega la hoja de contacto `hoja_de_contacto.png`.

## Los 6 estilos (el nombre es obligatorio; si no lo dan ni hay referencia, pregunta)

| Estilo | En una línea |
|---|---|
| youtube-clean | Blanco con rejilla tenue, tarjetas de video con grosor y paralaje, rojo en ~20 % del cuadro; transición con barra de reproducción roja. |
| editorial-collage | Crema hueso con papel rasgado, serif cursiva en la palabra clave, líneas diagonales, estrellas y órbitas. |
| dark-glass | Noche con paneles de cristal esmerilado, cian y violeta, línea principal grande y brillante. |
| bento-grid | Gris con teselas blancas que nunca están vacías (contadores, minigráficos, iconos); azul y lima. |
| neo-brutal | Contornos negros gruesos, sombras duras, pegatinas amarillas/rosas/cian/menta; la palabra clave cae como pegatina. |
| doodle-pastel | Papel crema, tinta temblorosa dibujada a mano, rellenos pastel, palabra clave en letra de cómic con contorno y estrellitas; transición de iris de dibujo animado. |

Detalle de cada uno en `SKILL/estilos/<nombre>.md`. Los colores hexadecimales que la persona escriba en su pedido, o los que salgan de su imagen de referencia, sustituyen la paleta SOLO para ese video (`--colors`).

## Flujo

1. **Revisa las herramientas en silencio**: `python3 -c "from playwright.sync_api import sync_playwright as p; b=p().start().chromium.launch(); b.close()"` y `ffmpeg -version`. Si Chromium no arranca, usa la alternativa de Python con Pillow descrita en `references/alternativa-pillow.md` y avisa de que el resultado es más sencillo. Si falta code execution, dilo y explica cómo activarlo (Ajustes → Capacidades).
2. **Pregunta solo lo que falte, en un único mensaje**: estilo, guion (una frase por línea = una escena), formato (9:16 por defecto; 16:9 si lo piden), si hay locución, colores propios, si quieren sonido (apagado por defecto), segundos extra al final y si tienen una **imagen de referencia** (opcional: un fotograma, una captura o un diseño que les guste).
3. **Imagen de referencia** (solo si la dan; ver sección "Imagen de referencia"): analízala, elige el estilo más cercano, saca la paleta y enséñale a la persona la ficha de referencia antes del storyboard.
4. **Tiempos** (`scripts/timing.py`):
   - Con locución: `python3 SKILL/scripts/timing.py --script guion.txt --audio voz.mp3 --out timing.json`. Usa ffprobe y ffmpeg silencedetect, una frase por escena, ninguna escena menor de 1,5 s.
   - Solo guion: mismo comando sin `--audio`; calcula 150 palabras por minuto y el video queda mudo.
   - "Mantén la última línea 1 segundo extra, sin animación de salida al final": `--hold-end 1` y, en el paso 6, `--no-exit-end`.
5. **Storyboard**: diseña `scenes.json` (una entrada por escena, ver `references/campos-escena.md`). **Antes de enseñarlo, pásalo por la lista de prohibidos** (sección "Prohibido") y corrige lo que choque. Enséñalo como tabla: n.º, tiempo, frase del guion, texto en pantalla, palabra clave, visual. Si algo del guion obliga a romper una regla (por ejemplo, una escena de 7 s), dilo debajo de la tabla en una línea con la solución propuesta. **Espera la palabra "aprobado"**, salvo que la persona haya dicho que lo saltes. Si dicen "para después del storyboard", no renderices nada hasta que respondan.
6. **Renderiza**:
   ```
   python3 SKILL/scripts/make_spec.py --timing timing.json --scenes scenes.json --style ESTILO [--format 16:9] [--colors '{"accent":"#FF0000"}'] [--no-exit-end] --out spec.json
   python3 SKILL/scripts/render.py --spec spec.json --out PROYECTO
   python3 SKILL/scripts/join.py --project PROYECTO --spec spec.json [--audio voz.mp3] [--sfx]
   ```
   Cada escena sale como clip propio (`clips/scene_05_v1.mp4`); después se unen y se añade la voz. Los archivos se llaman `_v1`, `_v2`: **nunca sobrescribas**. La salida final es `video_v1.mp4`, `video_v2.mp4`.
7. **Autochequeo** (obligatorio antes de entregar): `python3 SKILL/scripts/selfcheck.py --project PROYECTO --spec spec.json`. Compara el texto en pantalla con el guion palabra por palabra (sin mayúsculas, puntuación ni cambios de fuente), revisa la zona segura y mira el fotograma central de cada escena en `contact_sheet.png`. **Abre esa imagen con Read** y busca texto cortado, solapado o mal escrito. Después repasa la hoja con la lista de prohibidos (puntos que se ven en imagen: escenas vacías, visuales repetidos, contraste pobre, algo en las esquinas) y, si hubo referencia, compárala con la ficha: ¿se nota el parecido de color y ambiente? Corrige lo que encuentres (edita `scenes.json` o `--colors`, re-renderiza solo esa escena) y repite hasta que quede limpio.
8. **Entrega**: el MP4, la hoja de contacto de todas las escenas y la lista de efectos (`cues.md`) con marcas de tiempo. En Claude web, cópialos a `/mnt/user-data/outputs/` si existe y envíalos con SendUserFile; en Claude Code, di en qué carpeta de su computadora quedaron y ofrece abrirla. Cierra con dos frases, sin recapitular los pasos.
9. **Revisiones**: la persona dice "escena N: cambia X, mantén Y". Edita solo esa entrada de `scenes.json`, ejecuta `render.py --scenes N` (guarda la siguiente versión de esa escena), luego `join.py` otra vez (crea el siguiente `video_vN.mp4`) y actualiza `cues.md`. No toques las demás escenas. Los cambios también pasan por la lista de prohibidos.

## Imagen de referencia (opcional)

La referencia aporta el **ambiente** (color, contraste, peso de la letra, densidad, textura), nunca el contenido. El motor y sus estilos no cambian: la referencia decide qué estilo se usa y con qué colores.

1. **Recíbela**: si la persona adjunta una imagen, búscala en la carpeta de subidas y ábrela con Read. Si es un video, saca un fotograma cada 0,5 s y míralos juntos: `ffmpeg -i ref.mp4 -vf "fps=2,scale=270:-1,tile=6x4" -frames:v 1 ref_hoja.png`. Si es un enlace, pide que la descarguen y la adjunten.
2. **Léela con ojo de diseñador** y anota: fondo claro u oscuro, liso o con textura; 1 a 4 colores dominantes (hexadecimal aproximado); tipo de letra (serif, sans gruesa, condensada, manuscrita, cómic); densidad (aire o cuadro lleno); bordes (contornos duros, cristal, papel, tinta a mano, sin borde); energía (calmada, editorial, agresiva, tecnológica, juguetona).
3. **Elige el estilo más cercano** con esta guía y di por qué en una línea:
   - fondo blanco limpio, un rojo o un color fuerte, interfaz → youtube-clean
   - crema, papel, serif, revista, collage → editorial-collage
   - fondo oscuro, brillos, neón, cristal → dark-glass
   - rejilla de tarjetas, datos, interfaz ordenada → bento-grid
   - contornos negros rectos, colores planos saturados, pegatinas → neo-brutal
   - dibujado a mano, tinta temblorosa, pastel, cómic, estrellitas, tono infantil o tierno → doodle-pastel
   Si la persona ya eligió estilo, respétalo y usa la referencia solo para los colores.
4. **Traduce la paleta a las claves del motor** y pásala con `--colors`. Claves comunes: `bg` (fondo), `text`, `accent` (palabra clave y acento principal), `accent2`, `surface` (tarjetas). Según el estilo también: `accent3`, `accent4` (dark-glass, neo-brutal, doodle-pastel), `grid`, `border`, `side` (youtube-clean), `line` (editorial-collage). Solo cambia las claves que la referencia justifique; el resto se queda como en el estilo.
5. **Comprueba el contraste** antes de seguir. Texto contra fondo: mínimo 4,5. Acento contra fondo: mínimo 3 (en doodle-pastel la palabra clave lleva contorno de tinta, así que lo que cuenta es `text` contra `bg`).
   ```
   python3 -c "import sys;h=lambda c:[int(c.lstrip('#')[i:i+2],16)/255 for i in (0,2,4)];L=lambda c:sum(w*(v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4) for w,v in zip((0.2126,0.7152,0.0722),h(c)));a,b=sorted([L(sys.argv[1]),L(sys.argv[2])]);print(round((b+0.05)/(a+0.05),2))" '#FONDO' '#TEXTO'
   ```
6. **Enseña la ficha de referencia** en un mensaje corto: estilo elegido y por qué, paleta (color → clave), contraste comprobado y qué NO se toma de la imagen. Si la persona corrige algo, ajústalo. Luego sigue al storyboard.
7. **Nunca copies** de la referencia: logos, personajes, mascotas, caras, fotos, texto, nombres de marca ni composiciones reconocibles. Se toma la gramática visual, no la obra. Si la referencia es de una marca conocida, usa solo su ambiente de color y dilo.
8. **Prueba rápida opcional** (4 s, antes del video completo): escribe un `spec.json` de una sola escena con la primera frase del guion, `"style"`, `"colors"` con la paleta nueva, `"fps": 30`, `"noExitEnd": true` y `{"id":1,"start":0,"dur":4,"text":[...],"key":"...","visual":"auto","sentence":"..."}`, y ejecuta `render.py --spec spec.json --out PROYECTO/prueba_ref --scale 0.5`. Avisa de que es una prueba.

## Prohibido

Estas son las marcas del "video hecho con IA" en las que este motor puede caer. Revísalas en el storyboard (paso 5), en el autochequeo (paso 7) y en cada revisión. Si la persona pide expresamente algo de esta lista, hazlo y avisa una vez del riesgo.

1. **Escenas vacías**: nada de texto solo sobre el fondo, sin visual. Máximo una escena con `visual: "none"` por video, nunca dos seguidas y nunca la primera.
2. **Visual repetido**: el mismo visual en dos escenas seguidas. Alterna `card`, `feed`, `counter`, `bars`, `icons`, `tiles`.
3. **Tiempo muerto**: una escena de más de 5 s con un visual quieto (`card`, `none`). Esas escenas llevan un visual con movimiento interno (`feed`, `counter`, `bars`, `tiles`). Si dura más de 7 s, propón partir esa frase del guion en dos líneas.
4. **Gancho flojo**: la escena 1 debe tener el visual más llamativo del video y su palabra clave tiene que leerse en el primer segundo. Nunca empieces con texto solo ni con una escena de presentación ("Hola", "En este video").
5. **Muro de texto**: más de 3 líneas, más de 6 palabras por línea o la frase del guion copiada entera en pantalla. En pantalla va la idea.
6. **Palabra clave hueca**: artículos, conectores o muletillas ("el", "que", "muy", "esto", "cosas"). La clave es un sustantivo o verbo con carga.
7. **Muletillas de IA en pantalla**: no elijas como texto ni como clave "descubre", "desbloquea", "revoluciona", "potencia", "el secreto", "increíble", "sin límites" si la frase ofrece otra palabra. Si el guion solo dice eso, avisa en el storyboard. Nada de emojis en pantalla.
8. **Adornos de relleno**: nada de etiquetas en las esquinas, marcos alrededor del cuadro, marcas de agua, "Parte 1", números de página ni barras de progreso inventadas. Lo que no sale del guion no va. (Los adornos propios de cada estilo, como las estrellitas de doodle-pastel o las órbitas de editorial-collage, sí van.)
9. **Arcoíris**: con colores propios o de referencia, un solo acento domina; los demás acompañan. Nunca 4 colores saturados compitiendo en la misma escena (salvo neo-brutal, que lo lleva en su ADN).
10. **Contraste pobre**: texto que no se lee en un móvil, al sol. Ver los mínimos de la sección de referencia; se aplican también a los colores que escriba la persona.
11. **Cifras inventadas y logos reales**: ya prohibidos en Reglas de diseño; se repasan aquí igual.

## Reglas de diseño

- Texto en pantalla: máximo 6 palabras por línea, la idea y no la transcripción, **una palabra clave por escena**. Mejor 2 a 4 palabras por línea y 2 o 3 líneas: el texto debe leerse grande en un móvil.
- Toda palabra en pantalla (incluidas etiquetas) debe aparecer en la frase del guion de esa escena. No inventes cifras ni estadísticas; los contadores solo cuentan números que la persona dio.
- 9:16 por defecto, 16:9 si lo piden. Hay zona segura: la parte baja (18 %) se reserva para la interfaz del móvil.
- Cada escena tiene entrada, pausa y salida con curvas suaves (cúbicas), nunca lineales. El motor lo hace solo.
- Un visual por escena, elegido por el significado: `card` (una pieza protagonista), `feed` (muchas piezas; `fullFrame` para llenar el cuadro), `counter`, `bars`, `icons`, `tiles` (bento), `none`. Alterna visuales entre escenas. Nunca dibujes el logo de YouTube ni logos de marcas reales.

## Sonido (apagado por defecto)

- `cues.md` siempre se entrega: dice en qué segundo va cada efecto (whoosh, pop, click, impact, ding) para ponerlos a mano en el editor, a -12 dB bajo la voz y con música suave a -18 dB si la persona quiere.
- Solo si la persona pide sonido ("con sonido", "con efectos"), añade `--sfx` a `join.py`: Claude sintetiza los cinco efectos con Python y los mezcla a -12 dB bajo la voz. Son efectos sencillos, no sonido de estudio. Aclara eso una vez. Sin voz, los efectos sonarán solos.
- Claude no hace música ni voz.

## Honestidad

- Cuanto más larga la locución, más tarda el render: en pruebas, unos 3 a 4 segundos de trabajo por cada segundo de video en 1080p (un video de 60 s ≈ 3 o 4 minutos). Avisa en videos de más de 60 s.
- Para probar rápido usa `--scale 0.5` y avisa de que es una prueba. La versión final va a escala 1.
- La referencia acerca el ambiente, no clona un diseño: el resultado sigue siendo uno de los estilos con otros colores. Dilo si la persona espera una copia exacta.
- No prometas resultados de estudio ni compatibilidad con un plan concreto de Claude que no hayas comprobado.
