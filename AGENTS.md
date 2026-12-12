# character-rostros

Dos bases de cabeza para Blender 5.2 (`BASE-MAESTRA.blend`, realista para esculpir; `BASE-ESTILIZADA.blend`, estilizada con piezas y expresiones) y los guiones que las generan. Visión general y comandos: `README.md`.

Este archivo es la entrada para **cualquier agente de programación** (y para quien llegue nuevo al proyecto). No depende de ninguna herramienta concreta: las reglas están aquí y el detalle de cada tarea, en las guías de `docs/guias/`.

## Reglas

- **En la raíz solo viven las dos bases.** Cualquier otro `.blend`, imagen, GLB o página va a `_salidas/` con el nombre que da `scripts/rutas.py`. No compongas rutas a mano en un guion nuevo.
- **Nombres:** `<sujeto>[__<contenido>].<ext>`; sujeto de base en MAYÚSCULAS-CON-GUION, personaje en `minusculas_con_guion_bajo`, contenido en `minusculas-con-guiones`. Sin versiones ni fechas en el nombre. Detalle en `docs/guias/salidas-y-nombres.md`.
- **Las carpetas `_*/` no se suben** (`_salidas`, `_base`, `_ref`, `_sketch`, `_archivo`). `_ref/` contiene obra de terceros: no la copies a carpetas versionadas.
- **Las bases se regeneran, no se editan a mano.** Un cambio en una base se hace en su guion y se regenera. Después de regenerar BASE-ESTILIZADA comprueba la línea `OK BASE-ESTILIZADA`: 194 vértices, 192 quads, 0 aristas abiertas.
- **`scripts/estilizado.py` y el texto `EST_reajustar.py` de BASE-ESTILIZADA.blend son el mismo guion.** Edita el `.py` y regenera la base; no edites el texto embebido.
- **No guardes una sesión de Blender abierta por el usuario** sin que lo pida, y no regeneres una base mientras él la tiene abierta sin avisarle: si guarda después (Ctrl+S), su sesión antigua pisa el archivo nuevo. Ha pasado tres veces.
- **Comprueba lo que cambies con una imagen de cerca y otra de perfil** antes de darlo por bueno; las vistas lejanas esconden bordes dentados, piezas que flotan y globos oculares que asoman.
- **Mide sobre la referencia del usuario antes de construir.** No inventes proporciones ni mallas por coordenadas.
- **Antes de subir cambios**, `blender -b BASE-ESTILIZADA.blend --python-exit-code 1 -P scripts/comprobar.py` tiene que terminar en `COMPROBADO`.
- **Commits y push solo cuando el usuario los pida.** El repositorio está fuera de Google Drive (`--separate-git-dir`); en la carpeta de trabajo `.git` es un archivo puntero.
- Todo el proyecto (código, nombres, documentación) está en español.

## Guías por tarea

Antes de empezar una tarea, lee entera la guía que le corresponde. Son Markdown normal, sin formato propio de ninguna herramienta.

| Guía | Cuándo |
|---|---|
| [`docs/guias/base-maestra.md`](docs/guias/base-maestra.md) | Para regenerarla, añadir o cambiar deslizadores y zonas, generar el catálogo de tipos o entender por qué un rostro sale deformado. |
| [`docs/guias/base-estilizada.md`](docs/guias/base-estilizada.md) | Para regenerarla, cambiar piezas (ojos, párpados, cejas, boca, nariz, orejas, pelo, cuello), añadir propiedades est_*, gestos expr_*, peinados o deslizadores de forma, y para diagnosticar piezas que flotan, atraviesan o salen dentadas. |
| [`docs/guias/personajes.md`](docs/guias/personajes.md) | Cuando el usuario pida un personaje nuevo, una variante, un rostro «como esta referencia» o redondear un personaje para ilustración. |
| [`docs/guias/web-threejs.md`](docs/guias/web-threejs.md) | Cuando el usuario pida ver un personaje en el navegador, en web o en three.js, o llevarlo a otro motor. |
| [`docs/guias/pruebas-animacion.md`](docs/guias/pruebas-animacion.md) | Antes y después de cambiar expresiones, gestos, párpados, boca, mandíbula, cuello, pelo o montaje. |
| [`docs/guias/salidas-y-nombres.md`](docs/guias/salidas-y-nombres.md) | Al escribir un guion nuevo que guarde archivos, al guardar un .blend o una imagen, al ordenar o borrar salidas, antes de un commit, o cuando el usuario pregunte dónde está o cómo se llama algo. |

## Adaptadores por herramienta

La fuente única son este archivo y `docs/guias/`. Lo específico de una herramienta es solo un puntero hacia ellos y no contiene reglas propias:

| Herramienta | Qué lee | Qué hay |
|---|---|---|
| Las que siguen la convención `AGENTS.md` (Codex, Cursor, Copilot, Aider, Zed…) | `AGENTS.md` | este archivo |
| Gemini CLI | `GEMINI.md` | importa `AGENTS.md` |
| Claude Code | `CLAUDE.md` y `.claude/skills/` | `CLAUDE.md` importa `AGENTS.md`; cada skill es un puntero de una línea a su guía |

Para otra herramienta con archivo propio, crea ese archivo con una sola línea que remita a `AGENTS.md`. **Nunca copies reglas a un adaptador:** si hay que cambiar algo, se cambia aquí o en la guía. Una guía nueva se añade en `docs/guias/`, en la tabla de arriba y, para Claude Code, con su puntero en `.claude/skills/<nombre>/SKILL.md`; `scripts/comprobar.py` avisa si falta alguno.

## Ejecutar Blender

Desde la raíz del proyecto, con Blender 5.2: `blender -b <archivo.blend> -P scripts/<guion>.py -- <argumentos>`. Desde WSL con el Blender de Windows (`/mnt/c/Program Files/Blender Foundation/Blender 5.2/blender.exe`) hay que pasar rutas de Windows; si la unidad del proyecto no está montada en WSL, usa directamente las rutas `X:\...`.

Tropiezos de Blender 5.2 ya vistos: `shape_key_add` crea la clave con valor 1.0 (poner `value = 0`); la interfaz puede estar en español, así que los nodos de material se buscan por `type == 'BSDF_PRINCIPLED'`, no por nombre; recorrer `bpy.data.objects` mientras se crean o borran objetos cierra Blender (reunir antes los objetos en una lista); los `diffuse_color` son lineales (un tono visto en pantalla hay que pasarlo de sRGB a lineal).
