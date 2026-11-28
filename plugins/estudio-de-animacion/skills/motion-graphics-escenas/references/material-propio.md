# Material propio: fondos y personajes que sube la persona

Cualquiera puede usar sus propios fondos y personajes en la etapa 3 (fondo) o en la etapa 4 (personaje). Funciona de dos formas y siempre termina en una **ficha**, igual que las de serie.

## A. Subir una imagen o un pack en el chat

La persona adjunta lo que tiene:
- una **imagen de fondo** (opción 8 de la biblioteca: fondo propio),
- una **hoja de personaje** (varias vistas, poses, rostros o detalles) o una sola imagen del personaje,
- o un **pack** de una sesión anterior (`ficha.md` + `referencia.jpg`, o el ZIP `pack-...zip` descomprimido; si solo hay ficha.md, pide también la imagen cuando el pack la mencione).

No digas que no puedes ver un archivo sin intentarlo antes: léelo con Read (o con la skill `file-reading` si está en `/mnt/user-data/uploads/`).

### A1. Pack ya hecho (`tipo: fondo` o `tipo: personaje` en la cabecera)
Léelo como una opción de serie: usa su bloque LOCKED ... PROFILE y su imagen. Confírmale a la persona qué cargaste (nombre y una línea) y sigue el flujo.

### A2. Imagen nueva de fondo → ficha de fondo
Analiza y registra, en este orden:
1. Colores dominantes (con hexadecimales aproximados).
2. Dirección de la luz.
3. Rejilla, textura, degradado o patrón geométrico existentes (y su perspectiva).
4. Colores de tipografía con mejor contraste.
5. Colores de acento compatibles.
6. Materiales y luz de los objetos héroe que encajan.
7. Características definitorias que hay que conservar durante todo el video.
No rediseñes el fondo subido salvo que la persona lo pida. Escribe la ficha con `references/fondos/_plantilla-fondo.md` (cabecera + LOCKED BACKGROUND PROFILE en inglés) y enséñasela antes de bloquearla.

### A3. Imagen nueva de personaje → ficha de personaje
La imagen subida es la **autoridad visual máxima**: nunca rediseñes desde cero. Registra: nombre, cabeza o rostro (o sin rostro), peinado, tono de piel solo si se ve en la referencia, ropa, proporciones, materiales y texturas, colores firma, iluminación, estilo de render, comportamientos que encajan y **modificaciones prohibidas**. Describe lo que se VE; no inventes rasgos. Escribe la ficha con `references/personajes/_plantilla-personaje.md` (con LOCKED CHARACTER PROFILE en inglés) y enséñasela antes de bloquearla. Si el fondo elegido choca con la luz del personaje, adapta la luz del entorno, no el personaje.

Si la persona sube una imagen de personaje sin que haya hoja de poses, avisa en una frase de que la consistencia entre prompts depende de esa única imagen y sugiere subir también vista frontal, de perfil y de espaldas si las tiene. No frenes el flujo por eso.

## B. Guardar el material para la próxima vez (pack)

Una skill instalada no puede guardar archivos nuevos dentro de sí misma. Por eso, al terminar de crear una ficha nueva, ofrece (una sola vez) empaquetarla:

```
python3 SKILL/scripts/empaquetar_pack.py --tipo personaje|fondo --ficha ficha.md [--imagen imagen_subida.png] --out PROYECTO/packs
```
Entrega `pack-<tipo>-<id>/` (ficha.md + referencia.jpg) y su ZIP. La persona lo guarda y lo vuelve a subir en cualquier chat futuro (caso A1). Los packs son de quien los sube: no se mezclan entre personas.

## C. Hacerlo permanente para todo el equipo (quien mantiene la skill)

1. Copia `ficha.md` a `references/fondos/` o `references/personajes/` con el nombre `NN-id.md` (se ordenan por prefijo).
2. Copia la imagen a `assets/personajes/NN-id.jpg` (o `assets/fondos/`) y deja `imagen:` apuntando a ella en la cabecera.
3. Vuelve a empaquetar la skill en ZIP y súbela otra vez (Personalizar → Skills).
No hay que tocar `SKILL.md`: la skill lee las carpetas con `scripts/listar_opciones.py`, así que cada archivo nuevo aparece solo como opción.
