# Cómo instalar el Estudio de Animación

Tranquilo, no necesitas saber programar. Si sabes copiar y pegar, ya la hiciste.

## Antes de empezar

1. **Una cuenta de GitHub** (gratis): https://github.com/signup. Mándame tu nombre de usuario para darte acceso. Te va a llegar una invitación por correo: **acéptala**, porque sin eso no funciona nada.
2. **Claude Code instalado.** Funciona en Mac, Windows y Linux. Las instrucciones oficiales están aquí: https://docs.claude.com/en/docs/claude-code/setup

## Paso 1. Conectar GitHub en tu computadora

El estudio vive en un repositorio privado, así que tu computadora tiene que saber que eres tú.

**Opción fácil:** abre Claude Code y escribe:

> Instala GitHub CLI y ayúdame a iniciar sesión con gh auth login

Claude lo instala y te guía. Cuando se abra el navegador, inicia sesión con tu cuenta de GitHub y acepta.

## Paso 2. Agregar el catálogo de Betty

En Claude Code, escribe:

```
/plugin marketplace add bettyromerito/betty-skills
```

## Paso 3. Instalar el estudio

```
/plugin install estudio-de-animacion@betty-skills
```

Cierra y vuelve a abrir Claude Code para que cargue.

## Paso 4. A animar

```
/estudio-de-animacion:estudio
```

O simplemente escribe "quiero hacer un video animado". La primera vez el estudio revisa tu computadora y te dice qué le falta. Lo instala por ti, pero **siempre te pregunta antes**.

## Si algo sale mal

- **"Repository not found" o error de acceso:** no aceptaste la invitación de GitHub o no hiciste el paso 1. Revisa tu correo.
- **Te pide una contraseña:** es la de tu computadora. Escríbela tú en la terminal; las letras no se ven mientras escribes, eso es normal.
- **En Windows, después de instalar algo, "no se encuentra":** cierra y vuelve a abrir Claude Code.
- **Nada de lo anterior:** pregunta en la comunidad: https://www.skool.com/make-money-online-club-2322/about
