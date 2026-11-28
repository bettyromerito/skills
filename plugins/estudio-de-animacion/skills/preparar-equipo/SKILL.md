---
name: preparar-equipo
description: Revisa la computadora de la persona (Mac, Windows o Linux), le dice qué falta para el Estudio de Animación (Python, FFmpeg, Chromium, Cairo y paquetes de Python) y lo instala por ella pidiendo permiso. Úsala cuando la mande la skill estudio, cuando digan "prepara mi equipo", "instala lo que falta", "revisa mi computadora" o cuando un video falle por algo no instalado.
---

# Preparar el equipo del estudio

Revisas la computadora, dices en lenguaje sencillo qué falta y lo instalas. La persona suele ser principiante: nada de jerga. Di "programa" en vez de "dependencia" y "instalar" en vez de "provisionar".

**Idioma:** español neutro y estándar, tono cercano y con algo de humor. Nunca voseo ni jerga regional. Lenguaje masculino genérico.

`SKILL` es la carpeta donde vive este archivo. El script de revisión está en `SKILL/scripts/revisar_equipo.py`.

## Reglas de seguridad

- **Pide permiso antes de instalar.** Primero muestra la lista de lo que vas a instalar y espera un "sí". Un solo sí vale para toda la lista que mostraste.
- **Nunca escribas contraseñas.** Si un instalador pide la contraseña de la computadora (por ejemplo Homebrew o `sudo`), dile a la persona que la escriba ella en la terminal. Explícale que las letras no se ven mientras escribe y que eso es normal.
- Instala solo lo que está en esta skill, desde los instaladores oficiales (Homebrew, winget, apt, pip). Nada de descargas de páginas raras.
- Si algo falla dos veces, para. Explica qué pasó en una frase y da la alternativa manual que está al final de esta skill.

## Paso 1. Saber qué computadora es

Ejecuta `uname -s 2>/dev/null || echo Windows`. Si sale `Darwin` es Mac, si sale `Linux` es Linux y si sale otra cosa (`MINGW`, `MSYS`, `CYGWIN` o `Windows`) es Windows.

## Paso 2. Encontrar Python

Prueba en este orden y quédate con el primero que responda con Python 3.9 o más nuevo: `python3 --version`, `python --version` y `py -3 --version` (este último solo en Windows). A ese comando lo llamamos `PY`.

Si ninguno funciona, falta Python. Instálalo con el permiso de la persona:

- **Mac:** si está Homebrew (`brew --version`), ejecuta `brew install python`. Si no hay Homebrew, ejecuta `xcode-select --install` y avisa: "Te va a salir una ventana de Apple; dale a Instalar y avísame cuando termine." Ese paquete trae Python 3.
- **Windows:** ejecuta `winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements`. Al terminar, la persona tiene que **cerrar y volver a abrir Claude Code** para que se reconozca. Díselo claro y explícale que después escriba "sigue preparando mi equipo".
- **Linux:** ejecuta `sudo apt-get install -y python3 python3-pip` (la persona escribe su contraseña).

## Paso 3. Revisar

Ejecuta `PY SKILL/scripts/revisar_equipo.py --revisar`. Imprime una tabla con ✅ y ❌ y al final un bloque JSON con lo que falta y los comandos sugeridos para esta computadora.

Traduce el resultado para la persona en este formato:

> **Tu computadora:** Mac
> ✅ Python 3.12
> ❌ FFmpeg (el programa que arma el video)
> ❌ Chromium (el navegador invisible que dibuja cada fotograma)
> ✅ Paquetes de Python
>
> **Voy a instalar:** FFmpeg y Chromium. Tarda unos 5 minutos. ¿Le doy?

Qué es cada cosa, en palabras sencillas:

- **FFmpeg:** junta los fotogramas y el sonido en un MP4.
- **Chromium (para Playwright):** un navegador invisible que dibuja cada fotograma. Lo usan el stickman cinemático y los motion graphics con código.
- **Cairo:** la librería de dibujo del Stickman VS.
- **Paquetes de Python** (numpy, Pillow, scipy, imageio): las herramientas de cálculo e imagen.
- **Voz gratis Kokoro (opcional):** pesa unos 350 MB y solo sirve para la voz en off del stickman cinemático. Pregunta aparte si la quiere.

## Paso 4. Instalar (después del sí)

Haz las instalaciones en este orden. Usa los comandos que trae el JSON en `comandos_sistema`, que ya vienen adaptados a esa computadora:

1. **FFmpeg**, si falta:
   - Mac: `brew install ffmpeg` (si no hay Homebrew, ve a la nota de Homebrew más abajo).
   - Windows: `winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements`. Después hay que reiniciar Claude Code.
   - Linux: `sudo apt-get install -y ffmpeg`.
2. **Cairo del sistema**, solo en Mac y Linux y solo si falla pycairo: Mac `brew install cairo pkg-config`, Linux `sudo apt-get install -y libcairo2-dev pkg-config python3-dev`. En Windows pycairo se instala solo con pip.
3. **Paquetes de Python y Chromium:** `PY SKILL/scripts/revisar_equipo.py --instalar`. Instala con pip lo que falte, descarga Chromium para Playwright y vuelve a revisar.
4. **Voz Kokoro** (solo si la persona dijo que sí): `PY SKILL/scripts/revisar_equipo.py --instalar --con-voz`.

**Nota de Homebrew (Mac sin Homebrew):** pregunta si quiere instalar Homebrew, que es el instalador de programas más usado en Mac. Si dice que sí, dale este comando para que **ella lo pegue en la app Terminal**, porque pide su contraseña:

```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Al terminar, Homebrew muestra 2 o 3 líneas "Next steps" para copiar y pegar. Dile que las pegue también y que después te avise.

## Paso 5. Confirmar

Ejecuta otra vez `PY SKILL/scripts/revisar_equipo.py --revisar`. Si todo sale en ✅, el script guarda `~/.estudio-de-animacion/listo.json` con las opciones del menú que ya funcionan. Dile a la persona: "Listo, tu computadora ya es oficialmente un estudio de animación. 🎬" y vuelve a la skill `estudio`, o a la que la haya mandado.

Si algo sigue en ❌, di cuáles opciones del menú sí puede usar ya (el JSON trae `opciones_listas`) y cuál es el problema que queda.

## Si nada funciona (alternativa manual)

- Las opciones 5 y 6 del menú (prompts) no necesitan instalar nada.
- El stickman cinemático tiene un plan B sin Chromium: `scripts/bundle_player.py` de la skill `stickman` genera un reproductor que se abre en el navegador normal.
- Si FFmpeg no se deja instalar, el FFmpeg que trae el paquete `imageio-ffmpeg` sirve para las opciones 1 y 2 del menú. Las opciones 3 y 4 necesitan el FFmpeg del sistema.
