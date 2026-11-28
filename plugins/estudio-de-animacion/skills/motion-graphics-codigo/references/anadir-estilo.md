# Añadir un estilo nuevo (para quien mantiene la skill)

Los estilos viven en `scripts/engine.js`, en el objeto `MG.styles`. Copia uno existente y cambia:
`pal` (paleta), `bg()` (fondo), `wordFont()` y `textColor()`, `enterLine()` (cómo entra el texto), `panel()` (cómo se dibuja una tarjeta), `trans.clip()` / `trans.overlay()` (transición) y `cueKey` (sonido de la palabra clave).
Si el estilo necesita una tipografía nueva, copia el .ttf (licencia abierta) a `assets/fonts/`, declara su `@font-face` en `scripts/engine.html` y añade su carga en la lista `FONTS` de `render.py`.
Después: crea `estilos/<nombre>.md`, añade el nombre a `STYLES` en `make_samples.py` y a la tabla de `SKILL.md`, y prueba con `make_samples.py --styles <nombre>`.
