# character-rostros

Dos bases de cabeza para Blender 5.2 y los guiones que las generan y sacan personajes de ellas.

| Base | Para qué | Cómo se trabaja |
|---|---|---|
| **`BASE-MAESTRA.blend`** (realista) | Punto de partida para **esculpir** rostros. Cabeza de planos de Blender Studio con Multires y 63 deslizadores de proporción. | Mover deslizadores → fijar → esculpir a mano. |
| **`BASE-ESTILIZADA-REFINADA.blend`** (estilizada) | Personajes **estilizados / cartoon** listos para animar. Cabeza lisa + piezas regenerables (ojos, párpados, pestañas, cejas, boca, nariz, orejas, pelo, cuello), expresiones, montaje, piel que se deforma con las expresiones, estirar y encoger (`expr_estirar`) y mapa anatómico de parches. | Mover deslizadores y propiedades → ejecutar `EST_reajustar.py`. |

![BASE-MAESTRA: tipos de rostro](docs/img/base-maestra__lamina-tipos.jpg)
![BASE-ESTILIZADA-REFINADA: reparto](docs/img/base-estilizada-refinada__reparto-tres-cuartos.jpg)
![BASE-ESTILIZADA-REFINADA: peinados](docs/img/base-estilizada-refinada__peinados-tres-cuartos.jpg)

## Qué hay en el repositorio

```
BASE-MAESTRA.blend          base realista para esculpir
BASE-ESTILIZADA-REFINADA.blend   base estilizada (lleva dentro el guion EST_reajustar.py)
texturas/zonas_cabeza.png   mapa de zonas de BASE-MAESTRA
scripts/
  rutas.py                  dónde se guarda cada salida y cómo se llama (única fuente de rutas)
  utilidades.py             campos de deformación y láminas
  base_maestra.py           genera BASE-MAESTRA.blend
  base_refinada.py          genera BASE-ESTILIZADA-REFINADA.blend
  base_estilizada.py        primera capa del generador: jaula, deslizadores, ejemplos, reparto y peinados (no se ejecuta suelto)
  estilizado.py             piezas, expresiones, peinados y montaje
  refinado.py               capa de refinado sobre estilizado.py: piel animable, estirar y encoger, párpado, pestañas, oreja, labios y parches;
                            los dos viajan seguidos dentro del .blend como EST_reajustar.py
  generar_tipos.py          12 tipos de rostro sobre BASE-MAESTRA
  generar_personaje.py      un personaje sobre BASE-MAESTRA
  esculpir_suave.py         redondeo automático de un personaje de BASE-MAESTRA
  variante_referencia.py    Lucía: un personaje estilizado con parecido a una referencia
  variante_luchador.py      Bruno: otro, con accesorio (cinta en la frente)
  variante_rubia_macarra.py Vera: otro, con pelo largo y pendientes
  variante_teo.py           Teo: otro sin referencia, con hoja de expresiones y mapa de parches
  variante_chica_mono.py    Noa: otro a partir de bocetos a lápiz: cabeza grande, ojos enormes, nariz de botón y moño
  comprobar.py              comprueba que las bases y la raíz están en orden antes de subir cambios
  web/                      página three.js de una cabeza estilizada
  pruebas/                  sondas de animación (12 principios)
docs/img/                   imágenes de este README
docs/guias/                 guías de trabajo, una por tarea (para personas y para cualquier agente)
AGENTS.md                   reglas del proyecto para agentes de programación (Codex, Cursor, Copilot, Claude Code…)
CLAUDE.md  .claude/skills/  adaptadores de Claude Code: solo remiten a AGENTS.md y a las guías
GEMINI.md                   adaptador de Gemini CLI: solo remite a AGENTS.md
```

Las carpetas que empiezan por `_` son **locales** y no se suben (`.gitignore`):

| Carpeta | Contenido |
|---|---|
| `_salidas/` | Todo lo que escriben los guiones. Se puede borrar y regenerar. |
| `_base/` | Paquete *Human Base Meshes* de Blender Studio (solo hace falta para regenerar BASE-MAESTRA). |
| `_ref/` | Imágenes de referencia de otros autores. No se publican. |
| `_sketch/` | Bocetos de trabajo. |
| `_archivo/` | Material apartado que no forma parte del proyecto. |

## Requisitos

- **Blender 5.2** con `blender` en el PATH (o sustituye `blender` por la ruta al ejecutable).
- Todos los comandos se lanzan **desde la raíz del proyecto**.
- Solo para regenerar BASE-MAESTRA: descargar [human-base-meshes-bundle-v1.4.1.zip](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip) (Blender Studio, CC0) y descomprimirlo en `_base/`, de modo que exista `_base/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend`.
- Solo para recompilar el visor web tras cambiar `scripts/web/main.js`: Node.js.

Desde WSL con el Blender de Windows hay que pasar rutas de Windows (`wslpath -w`).

## Comandos

| Quiero… | Comando | Escribe |
|---|---|---|
| Regenerar la base estilizada | `blender -b --factory-startup -P scripts/base_refinada.py` | `BASE-ESTILIZADA-REFINADA.blend`, `_salidas/bases/BASE-ESTILIZADA-REFINADA/` |
| Regenerar la base realista | `blender -b _base/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend -P scripts/base_maestra.py` | `BASE-MAESTRA.blend`, `texturas/`, `_salidas/bases/BASE-MAESTRA/` |
| Catálogo de 12 tipos (realista) | `blender -b BASE-MAESTRA.blend -P scripts/generar_tipos.py` | `_salidas/tipos/` |
| Personaje sobre la base realista | `blender -b BASE-MAESTRA.blend -P scripts/generar_personaje.py -- chica_gato` | `_salidas/personajes/chica_gato/` |
| Redondear ese personaje | `blender -b _salidas/personajes/chica_gato/chica_gato.blend -P scripts/esculpir_suave.py -- chica_gato` | `chica_gato__esculpida.blend` y lámina |
| Personaje sobre la base estilizada | `blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/variante_referencia.py` | `_salidas/personajes/variante_referencia/` |
| Página three.js de una cabeza | `blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/web/exportar_web.py -- REP_Priya Priya` | `_salidas/web/priya/priya.html` |
| Sondas de animación (variantes y 12 principios) | `blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/pruebas/prueba_refinada.py` | `_salidas/pruebas/<fecha>_refinada-12-principios/` |
| Comprobar el proyecto antes de subir | `blender -b BASE-ESTILIZADA-REFINADA.blend --python-exit-code 1 -P scripts/comprobar.py` | nada; termina en `COMPROBADO` o lista los fallos |

Ningún guion de personaje, web o prueba modifica las bases: cargan la base, trabajan en memoria y guardan en `_salidas/`.

## Trabajar a mano en Blender

**BASE-MAESTRA.** Abrir, *Guardar como* en `_salidas/personajes/<nombre>/<nombre>.blend`, mover los deslizadores (Propiedades → Datos → Claves de forma) de `BASE_cabeza` y `BASE_busto`, y cuando la proporción esté, aplicar las claves y esculpir sobre el Multires. Valores entre ±0,2 y ±0,6 dan rostros creíbles; los deslizadores se suman y muchos a ±1 deforman demasiado.

**BASE-ESTILIZADA-REFINADA.** Abrir, *Guardar como* igual que arriba, seleccionar una cabeza (`EST_cabeza`, o una de `COL_Reparto` / `COL_Ejemplos` como punto de partida), cambiar sus claves de forma y sus propiedades personalizadas `est_*`, y ejecutar el texto `EST_reajustar.py` (editor de texto, Alt+P): regenera las piezas de las cabezas seleccionadas. Las piezas no siguen solas a los deslizadores. Una pieza con la propiedad `bloqueado = 1` no se regenera (para conservar retoques a mano). Las propiedades `expr_*` (expresiones y gestos) sí son en vivo y animables. Para mover un personaje entero se mueve su objeto `<nombre>_raiz`.

No guardes encima de `BASE-MAESTRA.blend` ni de `BASE-ESTILIZADA-REFINADA.blend`: se regeneran desde los guiones y un guardado manual se pierde en la siguiente regeneración.

## Nombres de las salidas

```
<sujeto>[__<contenido>].<ext>
```

- **sujeto**: una base o catálogo en MAYÚSCULAS-CON-GUION (`BASE-MAESTRA`, `BASE-ESTILIZADA-REFINADA`, `TIPOS-MAESTRA`) o un personaje en `minusculas_con_guion_bajo` (`chica_gato`).
- **`__`** (doble guion bajo) separa el sujeto del contenido. El archivo principal de un sujeto no lleva contenido (`chica_gato.blend`).
- **contenido** en `minusculas-con-guiones`: una etapa (`esculpida`), una vista (`frente`, `tres-cuartos`, `perfil`, `detras`, `cara`, `ojos`, `boca`, `detalle`) o una lámina (`lamina`, `lamina-tipos`). Si hacen falta tema y vista, `tema-vista` (`peinados-frente`, `esculpida-lamina`).
- Sin números de versión ni fechas en el nombre: una salida se regenera y se sobrescribe. Las fechas van solo en las carpetas de pruebas (`AAAA-MM-DD_tema`). Para conservar un estado, copiarlo a `_archivo/AAAA-MM-DD_motivo/`.

```
_salidas/
  bases/BASE-ESTILIZADA-REFINADA/BASE-ESTILIZADA-REFINADA__reparto-perfil.png
  bases/BASE-MAESTRA/BASE-MAESTRA__lamina-tipos.png
  tipos/TIPOS-MAESTRA.blend
  tipos/TIPOS-MAESTRA__lamina.png
  personajes/chica_gato/chica_gato.blend
  personajes/chica_gato/chica_gato__lamina.png
  personajes/chica_gato/chica_gato__esculpida.blend
  personajes/chica_gato/chica_gato__esculpida-lamina.png
  web/priya/priya.html
  web/priya/priya.glb
  pruebas/2026-12-12_12-principios/
  tmp/
```

La norma está escrita en código en `scripts/rutas.py` (`nombre()`, `personaje()`, `base()`, `web()`, `prueba()`…): un guion nuevo pide ahí la ruta y no la compone por su cuenta. Un nombre que no cumple la norma da error.

Dentro de Blender, los objetos llevan prefijo de familia: `BASE_` (base realista), `EST_` (base estilizada), `EJ_` (ejemplos), `REP_` (reparto), `PEI_` (catálogo de peinados), `VAR_` (variantes), `COL_` (colecciones), `MAT_` (materiales), `CAM_` (cámaras). Las piezas de una cabeza estilizada son `<cabeza>_<pieza>` (`REP_Priya_ojos`).

## Guías de trabajo y agentes

El conocimiento del proyecto no depende de ninguna herramienta. Está en dos sitios, en Markdown normal:

- **`AGENTS.md`**: reglas generales. Es la convención que leen la mayoría de los agentes de programación.
- **`docs/guias/`**: una guía por tarea, con comandos, tablas de controles, reglas aprendidas y límites conocidos. Sirven igual para una persona.

Lo específico de una herramienta son solo punteros: `CLAUDE.md` y `GEMINI.md` importan `AGENTS.md`, y cada skill de `.claude/skills/` remite a su guía. Para otra herramienta, basta un archivo que apunte a `AGENTS.md`.

| Guía | Cuándo |
|---|---|
| [`base-maestra`](docs/guias/base-maestra.md) | Regenerar o cambiar la base realista, sus deslizadores y zonas. |
| [`base-estilizada`](docs/guias/base-estilizada.md) | Regenerar o cambiar la base estilizada: piezas, propiedades `est_*`, expresiones, peinados, montaje. |
| [`personajes`](docs/guias/personajes.md) | Crear un personaje o una variante sobre cualquiera de las dos bases. |
| [`web-threejs`](docs/guias/web-threejs.md) | Exportar una cabeza estilizada a una página three.js. |
| [`pruebas-animacion`](docs/guias/pruebas-animacion.md) | Probar la animación (12 principios) y medir con sondas. |
| [`salidas-y-nombres`](docs/guias/salidas-y-nombres.md) | Dónde se guarda cada cosa, cómo se nombra, qué se sube y limpieza. |

## Git y Google Drive

La carpeta de trabajo está en Google Drive, y Drive puede corromper un repositorio si sincroniza su carpeta `.git` mientras Git escribe en ella. Por eso el repositorio se guarda **fuera de Drive**: en la carpeta de trabajo solo hay un archivo `.git` de una línea que apunta a él.

```
git init --separate-git-dir "C:/GITHUBS/character-rostros.git"
```

Se usa igual que cualquier repositorio (`git status`, `git add`, `git commit`, `git push`) desde la carpeta de trabajo. En otro ordenador: clonar fuera de Drive, o repetir el `git init --separate-git-dir` y traer el remoto.

Antes de subir cambios, ejecutar `scripts/comprobar.py`. El archivo `BASE-MAESTRA.blend` enlaza una imagen de referencia de `_ref/` que no se publica: quien clone el repositorio verá ese objeto (`REF_proceso`) vacío, sin más efecto.

## Créditos y licencias

- `BASE-MAESTRA.blend` deriva de «Head - Planar» de las [Human Base Meshes](https://www.blender.org/download/demo-files/) de Blender Studio (CC0).
- El visor web incluye [three.js](https://threejs.org/) (MIT) dentro de `scripts/web/visor.min.js`.
