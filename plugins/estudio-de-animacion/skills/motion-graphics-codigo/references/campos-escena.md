# Campos de cada escena en `scenes.json`

Una entrada por escena, en el mismo orden que el guion. Los tiempos los pone `make_spec.py` (no los escribas).

| Campo | Obligatorio | Qué es |
|---|---|---|
| `text` | sí | Lista de líneas, p. ej. `["Los canales sin cara","viven de tres cosas."]`. Máximo 6 palabras por línea. |
| `key` | sí | La palabra clave (una sola), tal como aparece en `text`. |
| `visual` | no | `auto` (por defecto, según el estilo), `card`, `feed`, `counter`, `bars`, `icons`, `tiles`, `none`. |
| `icons` | no | Para `icons`/`tiles`: nombres de `play, check, x, clock, eye, eyeClosed, star, bolt, heart, arrow, cursor, search, chat, bell, chart`. |
| `labels` | no | Etiquetas bajo cada icono. Deben salir del guion. |
| `value` | no | Para `counter`: `{"to": 3, "label": "cosas", "prefix": "", "suffix": ""}`. Solo cifras que la persona dio. |
| `bars` | no | Para `bars`: `[{"v":0.4,"label":"Lun"}, ...]` con v entre 0 y 1. Sin esto el gráfico es decorativo y sin etiquetas. |
| `visualText` | no | Texto corto sobre la pieza de `card`. |
| `hero` | no | Para `feed`: índice (0-8) de la pieza protagonista. |
| `fullFrame` | no | Con `feed`, la rejilla llena todo el cuadro y el texto va sobre una placa. |
| `allowExtra` | no | `true` si una etiqueta no está en el guion a propósito; el autochequeo no la marcará. Úsalo con cuidado. |

Ejemplo de la escena en la que "el feed llena todo el cuadro":
`{"text":["Un feed","sin fin."],"key":"sin","visual":"feed","fullFrame":true,"hero":4}`
