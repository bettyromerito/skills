---
name: "stickman-vs-comparacion"
description: "Crea videos VS cinemáticos de monitos de palito (2-3 mentalidades en un reto físico) como MP4 9:16 a 60 fps hecho con código, con efectos de sonido opcionales y ZIP del proyecto."
---

# Stickman VS: videos de comparación hechos con código

Produce videos verticales tipo "¿QUIÉN LLEGA AL ORO?": 2 o 3 monitos blancos, cada uno con una mentalidad (Sin IA / Copia y Pega / Dirige la IA), compiten en UN reto físico. Hay un contador en vivo, la dificultad sube, el más débil se rinde y se pone gris, y el ganador brilla en rojo y llega a la meta dorada. Todo se dibuja con código: nada de IA de imagen o video, nada de diapositivas ni imágenes fijas.

Habla con el usuario en español neutro, casual y directo. Las preguntas de selección van numeradas y siempre permiten una idea propia.

## Flujo (no te saltes etapas; espera respuesta en cada una)

### Paso 1. 10 temas
Si el usuario no trae un tema claro, propón 10 temas VS originales (si da un nicho, como marketing, IA o productos digitales, adáptalos a él). Para cada uno escribe:
- Título en pantalla: "¿QUIÉN ___?" (la última palabra va en dorado)
- Personajes (2 o 3, de izquierda a derecha, del más débil al más fuerte)
- Gancho emocional (una frase)
- Potencial visual (qué se ve: reto, contador y giro)

Cierra con: "¿Cuál te gusta? Elige uno (1–10) o comparte tu propia idea VS." y ESPERA. Si el usuario ya trae un tema VS claro, salta este paso.

### Paso 2. 10 acciones físicas
Para el tema elegido, propón 10 retos físicos ligados al tema (empujar vagoneta, cruzar puente, cavar túnel, escalera infinita, levantar peso, cuerda, muro, plataformas que caen, torre de bloques, llenar un tanque...). Para cada uno: nombre, clímax visual en una línea y por qué encaja con las mentalidades. Recomienda 1 o 2. Pregunta "¿Cuál acción te gusta? Elige una (1–10) o comparte la tuya." y ESPERA.

### Paso 3. Preguntas finales (en un solo mensaje; usa la herramienta de preguntas si la hay)
1. **Audio:** ¿con efectos de sonido hechos con código o mudo? (Si nadie contesta, va con sonido.)
2. **Idioma de los textos en pantalla:** español (predeterminado) o inglés.
No preguntes por la música: nunca se usa música con derechos. Si el usuario la quiere, entrega el `sfx.wav` suelto para que la ponga él en su editor.

### Paso 4. Planear antes de dibujar
Escribe primero (para ti, en el código o en notas):
1. La idea en una frase que entienda alguien distraído.
2. Un mundo fijo: la posición de cada carril, objeto y meta. Cada plano es solo una cámara sobre ese mundo.
3. Perfiles de velocidad por personaje en m/s, como lista de (tiempo, velocidad), integrados para obtener la posición. Así el contador y los pasos salen de la misma fuente y nada da saltos. Ajusta los números hasta que el ganador llegue a 100 en el clímax.
4. Una lista de 9 a 11 planos con tiempos (gancho, plano general, travelling, contrapicado, primer plano, holandés, push-in...). Debe haber un cambio visual con sentido cada 3 a 5 s.
5. La estructura: 0–3 s gancho; 3–8 s presentación; 8–18 s lucha principal (cada uno decide distinto); 18–30 s escalada (el débil se rinde después del segundo 5, nunca antes); 30–42 s clímax y premio; final con CTA ("¿CUÁL ERES TÚ? COMENTA 1, 2 O 3").
Duración: 35–50 s.

### Paso 5. Construir (Python + Pycairo + FFmpeg)
Revisa las dependencias: `python3 -c "import cairo"`; si falta, `pip install --break-system-packages pycairo`. Busca la fuente con `fc-list | grep -i narrow` (Liberation Sans Narrow Bold es la de respaldo; también sirven Bebas Neue u Oswald si están). Escribe un solo `film.py` con los comandos `stills <dir> t1 t2 ...` y `render out.mp4 [inicio fin]`.

**Estilo fijo**
- Fondo `#050508`. Monitos `#F5F6FA`, con los miembros del lado lejano más oscuros (`#969AA6`).
- Colores: blanco = normal; dorado = premio y meta; rojo = obsesión o el ganador (brillo rojo); gris = se rindió. Ámbar cálido solo para lámparas o ambiente.
- Cuerpo: cabeza circular sin cara, torso en V (hombros anchos, cadera angosta), miembros que se adelgazan con articulaciones redondas, pies cortos y sombra elíptica en el suelo. Las proporciones no cambian en todo el video.
- Tipografía condensada y gruesa en mayúsculas. Título arriba a unos 90 px. HUD con columnas por personaje: etiqueta y contador grande ("25 M"); la etiqueta del ganador en rojo.
- Burbujas de diálogo: 4 palabras como máximo, MAYÚSCULAS, una palabra clave en rojo, aparecen con un pequeño rebote.
- Brillos con gradientes radiales suaves, nunca discos sólidos. Ambiente según la historia (polvo, lluvia, chispas, luz dorada), sin abusar.

**Técnicas obligatorias**
- IK de 2 huesos para brazos y piernas: rodilla hacia adelante (signo `-facing`), codo hacia abajo y atrás (signo `+facing`).
- Pasos sin deslizamiento: cada pie queda fijo en el mundo durante el apoyo. Con `d` = distancia recorrida en px, `u = d/ciclo + o` (o = 0 y 0.5 para cada pie), `n = floor(u)`, `F = (n - o)*ciclo + c`. En apoyo (fracción < 0.62) el pie está en `F`; en el vuelo va de `F` a `F+ciclo` con easeInOutSine y se levanta con `sin(pi*s)`. La elevación se escala con la velocidad para que no flote al detenerse.
- Las poses son diccionarios de parámetros (cadera, inclinación, objetivos de manos y pies, giro de cabeza). Las transiciones mezclan parámetros con easing; nada de interpolación lineal pura.
- Las manos se clavan en puntos del objeto, transformados por su rotación (vagoneta, cuerda, barra). Al empujar, el cuerpo se inclina hacia la fuerza; con peso, se dobla.
- Cámara por plano con `(cx, cy, zoom, rot)`, con transform `translate(W/2,H/2) rotate scale translate(-cx,-cy)`. Sacudida solo en los impactos.
- Orden de dibujo: lo que pasa por detrás de un objeto se dibuja antes que el objeto.

**Trampas ya conocidas**
- Las burbujas se salen del cuadro en los acercamientos: limita su posición en coordenadas de pantalla con `ctx.user_to_device`.
- Las etiquetas en español son más largas ("TRABAJO PROFUNDO"): mide el texto y limítalo al ancho de pantalla.
- Las etiquetas de carril dibujadas en el mundo se ven enormes y cortadas en los acercamientos: atenúalas según el zoom.
- Por encima de unos 1500 px de alto está la zona segura; abajo la tapa la interfaz de Shorts y Reels.

### Paso 6. Revisión visual (antes del render final)
Renderiza por lo menos 8 fotogramas (apertura, acción inicial, mitad, el que se rinde, el giro, el clímax, la llegada, el cierre). Júntalos en una hoja de contactos y MÍRALA. Revisa proporciones, que las manos toquen los objetos, rodillas y codos doblados hacia el lado correcto, textos cortados o encimados, y encuadre. Corrige y vuelve a revisar (dos rondas es normal).

### Paso 7. Render
Manda los fotogramas en crudo a FFmpeg: superficie Cairo `FORMAT_RGB24` → `-f rawvideo -pix_fmt bgra -s 1080x1920 -r 60 -i -`, con `-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p`. Renderiza dos mitades en paralelo y únelas con `ffmpeg -f concat -c copy`. Luego verifica con ffprobe (h264, 1080x1920, 60/1, duración, número de fotogramas). Decodifica completo (`ffmpeg -v error -i x.mp4 -f null -`). Saca fotogramas del MP4 codificado y míralos. Mide la diferencia media entre fotogramas: los picos solo deben caer en cortes planeados o sacudidas.

### Paso 8. Audio (solo si el usuario lo pidió)
Escribe `audio.py`, que importa `film.py` para usar los MISMOS tiempos, y sintetiza todo con numpy y scipy a 48 kHz. Nada de muestras ni música.
- Ambiente según el lugar (zumbido grave y ruido café; gotas en una mina; viento que crece con la tormenta, etc.).
- Pasos: genera uno cada vez que cambia `floor(d/ciclo + o)` en la misma marcha del dibujo.
- Elementos rodantes: ruido filtrado cuyo nivel sigue la velocidad del perfil.
- Un sonido por cada beat de la lista de planos: pop en cada burbuja, golpes (thump), madera o metal (parciales inarmónicos), whoosh en cortes y saltos, explosión (boom con barrido grave y ruido), campanitas al lograr algo, monedas (muchas campanitas agudas cortas) en la meta, golpe grave en la palabra clave del cierre. Un toque cómico para el que fracasa (trombón triste o silbido de caída).
- Reverb corta del lugar (respuesta de ruido que decae) y un poco de estéreo.
- Cuidado: `np.sin(...)**1.5` da NaN cuando el seno es negativo; usa `np.abs`. Antes de sumar señales de distinto largo, rellena con ceros.
- Mezcla: loudnorm en dos pasadas a -15 LUFS (TP -1.5, linear=true). En el mux agrega `alimiter=limit=0.82:level=false`. Une sin tocar el video: `-map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart`.
- Verifica: ebur128 (I ≈ -15, pico ≤ -1 dBFS). Encuentra los 7 momentos más fuertes y confirma que coinciden con los beats clave (rendición, giro, clímax, cierre); si no, rebalancea.
- Di con honestidad que no puedes escuchar la mezcla: la mediste, y el usuario debe oírla.
Si el usuario eligió mudo, el video sale sin pista de audio.

### Paso 9. Entrega (dos archivos, siempre)
1. `<proyecto>_60fps.mp4`
2. `<proyecto>_bundle.zip` con: el MP4, `film.py`, `audio.py` (si hubo audio), `sfx.wav` (si hubo audio), `README.txt` (cómo se hizo, dependencias, cómo volver a renderizar, escena por escena, puntos sugeridos para la música), `timing.txt` (planos con segundos y fotogramas + eventos clave y beat drops) y `render_settings.txt`, más los fotogramas de revisión.
Envía los dos con la herramienta de archivos. Confirma que existen antes de entregarlos. Nunca inventes enlaces. Resume en pocas líneas la historia, lo que verificaste y un siguiente paso posible. Si algo falla, dilo y sigue corrigiendo; nunca finjas que está listo.

## Código que trae el usuario
Si el usuario pega un script de este estilo (OpenCV/Pillow, etc.), explícale qué genera y qué le falta. Si pide ejecutarlo: cópialo a una carpeta propia, cambia solo lo pedido (traducción, por ejemplo), revisa fotogramas, renderiza a H.264 con FFmpeg (nunca entregues `mp4v`) y aplica el Paso 8 si quiere audio. Señala los defectos que vienen del original (brillos sólidos, letreros pequeños, pies que patinan) y ofrece arreglarlos.

## Originalidad
Los videos de referencia sirven solo como guía de formato y ritmo. Cada video tiene su propia historia, personajes y textos. No hay personajes con marca ni música con derechos.