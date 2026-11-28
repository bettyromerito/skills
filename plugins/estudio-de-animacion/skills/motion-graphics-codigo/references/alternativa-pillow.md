# Si Chromium no está disponible

Avisa a la persona de que el resultado será más sencillo y continúa así:
1. Escribe un `render_pillow.py` que dibuje con Pillow cada fotograma con las mismas paletas de `estilos/*.md` (fondo, panel, texto con la palabra clave resaltada, entrada con curva cúbica).
2. Guarda los fotogramas en una carpeta y codifica con `ffmpeg -framerate 30 -i f_%05d.png -c:v libx264 -pix_fmt yuv420p`.
3. El resto del flujo (tiempos, storyboard, versiones `_v1`, autochequeo, `cues.md`) es idéntico.
