# Modo código: el short dibujado por Claude

Para shorts sencillos (hasta ~60 s). Claude dibuja los monitos con Python y entrega un MP4. Sin créditos, sin generador externo. Animación más simple que la de Seedance: poses, caminar, correr, saltar, texto grande, zoom y temblor.

## Pasos

1. Con el guion aprobado, divide la narración en escenas de 2 a 4 s, una frase corta de texto en pantalla por escena (máximo 8 palabras).
2. Escribe el JSON (formato abajo) en la carpeta de trabajo. Parte de `assets/ejemplo_short.json`.
3. Vista previa: `python3 SKILL/scripts/render_stickman.py escenas.json salida.mp4 --preview previas/` genera un PNG por escena (y también el MP4). Une las previas en una hoja y enséñasela.
4. Ajusta lo que pida y vuelve a renderizar. Si sube una locución o música: `--audio voz.mp3`. La voz manda y los efectos bajan solos a un volumen de fondo (si la voz es más larga que el video, se corta: ajusta las duraciones de las escenas).
5. Entrega el MP4 con la herramienta de enviar archivos y di la duración.

Tarda aprox. 2–3 s de proceso por segundo de video en vertical.

## Efectos de sonido (integrados)

El MP4 sale con efectos de sonido automáticos, sintetizados por el propio script (sin descargas ni derechos de terceros):

| Qué pasa en la escena | Sonido |
|---|---|
| Aparece texto | pop |
| `correr` o efecto `velocidad` | whoosh + pasos rápidos |
| `caminar` | pasos suaves |
| `saltar` | boing en cada salto |
| efecto `temblor` | boom grave |
| efecto `flash` u objeto `rayo` | impacto |
| efecto `zoom_in` | subida de tensión hasta el final de la escena |
| efecto `zoom_out` | whoosh |
| objeto `reloj` | tic-tac |
| `asustado` o expresión `miedo` | acorde de tensión |
| `celebrar` u objeto `estrella` | brillo |

- Sin voz, los efectos suenan a volumen completo. Con `--audio`, bajan a 0.35 por debajo de la locución. Se cambia con `--volumen-efectos 0.5`.
- Para quitar todos: `--sin-efectos` o `"sonido": false` en el JSON. Para quitar los automáticos de una escena: `"sonido_auto": false`.
- Para añadir uno a mano en una escena: `"sonidos": [{"tipo": "boom", "en": 1.5, "volumen": 0.8}]`. Tipos: `pop`, `whoosh`, `boom`, `impacto`, `tic`, `boing`, `subida`, `tension`, `brillo`.
- Revisa que no haya silencios largos: si una escena queda callada, añade un sonido a mano.

## Formato del JSON

```json
{
  "formato": "9:16",            // "9:16", "16:9" o "1:1"
  "fps": 24,
  "fondo": "#F4EFE6",            // fondo por defecto
  "personajes": {
    "tu":   {"accesorio": "gorra",  "acento": "#C0392B"},
    "jefe": {"accesorio": "lentes", "acento": "#2E86C1"}
  },
  "escenas": [
    {
      "duracion": 3,
      "texto": "¿Y si fueras 10 veces más rápido?",
      "color_texto": "#FFD23F",   // opcional
      "texto_y": 0.12,            // opcional, 0 = arriba, 1 = abajo
      "fondo": "#1B1F3B",         // opcional, cambia el fondo de esta escena
      "vineta": true,             // opcional, oscurece los bordes
      "efecto": "zoom_in",        // zoom_in | zoom_out | temblor | velocidad | flash
      "sonidos": [ {"tipo": "brillo", "en": 1.0} ],   // opcional, efectos a mano
      "objetos": [ {"tipo": "reloj", "x": 0.8, "y": 0.42, "tam": 0.06, "velocidad": 0.1} ],
      "acciones": [
        {"personaje": "tu", "pose": "correr", "x": 0.1, "hacia_x": 0.7, "expresion": "feliz", "escala": 1.0}
      ]
    }
  ]
}
```

(Los comentarios `//` son solo explicación; el JSON real no los lleva.)

**Personajes:** cada uno admite:
- `pelo`: `corto`, `punta`, `rizos`, `melena`, `largo`, `coleta`, `dos_coletas`, `moño` o vacío (sin pelo). `color_pelo`: nombre (`castaño`, `rubio`, `pelirrojo`, `negro`, `rosa`, `azul`...) o hex.
- `ojos`: color del iris (`verde`, `azul`, `marrón`, `morado`, `dorado`... o hex); sin él, ojos blancos de serie. `pestañas`: `true` o `false`.
- `ropa`: `camiseta`, `falda`, `vestido`, `bata` o `capa`; `color_ropa`: su color.
- `accesorio`: uno o una lista: `gorra`, `lentes`, `lazo`, `bufanda`, `corona`, `auriculares`, `capa`.
- `acento`: color del accesorio y de las líneas de velocidad.

Ejemplo: `"chica": {"pelo": "coleta", "color_pelo": "castaño", "ojos": "verde", "pestañas": true, "ropa": "falda", "color_ropa": "morado", "acento": "morado"}`. En `assets/personajes_muestra.json` hay seis personajes listos para copiar.

**Acciones:** `x` y `hacia_x` van de 0 (izquierda) a 1 (derecha); si son distintos, el personaje se desplaza durante la escena. `mira` = 1 (derecha) o -1 (izquierda), opcional. `escala` agranda o achica.

**Poses:** `parado`, `caminar`, `correr`, `saltar`, `flotar`, `saludar`, `celebrar`, `pensar`, `asustado`, `señalar`, `agachado`, `sentado`, `caido`.

**Expresiones:** `normal`, `sorpresa`, `miedo`, `feliz`, `triste`, `enojado`, `decidido`. Los ojos parpadean solos.

**Objetos:** `reloj` (con `velocidad`), `edificio` (`ancho`, `alto`, `color`), `arbol`, `estrella`, `rayo`, `caja`, `circulo`. Posición con `x`, `y` y tamaño con `tam` (fracción de la altura).

**Efectos:** `velocidad` dibuja líneas de movimiento detrás de quien corre; `temblor` agita la cámara; `flash` destello blanco al entrar.

## Consejos

- Una idea por escena y texto grande: en Shorts se ve en el móvil.
- Alterna fondos claros y oscuros para marcar el giro de la historia.
- Termina con una pregunta en pantalla para provocar comentarios.
- No pongas objetos donde va el texto (parte superior) ni encima de la cabeza del personaje.
