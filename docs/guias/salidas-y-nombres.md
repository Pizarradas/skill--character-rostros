# Salidas y nombres

> **Cuándo usar esta guía:** norma de carpetas y nombres de archivo del proyecto, qué se sube a GitHub y qué no, y cómo limpiar. Úsala al escribir un guion nuevo que guarde archivos, al guardar un .blend o una imagen, al ordenar o borrar salidas, antes de un commit, o cuando el usuario pregunte dónde está o cómo se llama algo.

## Dónde va cada cosa

```
BASE-MAESTRA.blend  BASE-ESTILIZADA-REFINADA.blend      raíz: SOLO las dos bases
scripts/  texturas/  docs/  AGENTS.md         versionado
_salidas/                                      todo lo generado (local, regenerable)
  bases/<BASE>/                                vistas y láminas de una base
  tipos/                                       catálogo de tipos
  personajes/<personaje>/                      .blend, etapas y vistas del personaje
  web/<personaje>/                             página three.js, GLB y captura de frente
  web/PERSONAJES.html                          índice de las páginas three.js
  pruebas/<AAAA-MM-DD>_<tema>/                 pruebas con fecha
  tmp/                                         intermedios; se puede vaciar siempre
_base/      paquete de Blender Studio (se descarga)
_ref/       referencias de terceros
_sketch/    bocetos de trabajo
_archivo/   material apartado: <AAAA-MM-DD>_<motivo>/
```

**Regla única de Git: las carpetas que empiezan por `_` no se suben.** Lo demás, sí.

## Nombre de archivo

```
<sujeto>[__<contenido>].<ext>
```

| Parte | Forma | Ejemplos |
|---|---|---|
| sujeto, base o catálogo | MAYÚSCULAS-CON-GUION | `BASE-MAESTRA` `BASE-ESTILIZADA-REFINADA` `TIPOS-MAESTRA` |
| sujeto, personaje | minusculas_con_guion_bajo | `chica_gato` `personaje_24` `variante_referencia` |
| separador | doble guion bajo | `__` |
| contenido | minusculas-con-guiones | `esculpida` `frente` `tres-cuartos` `lamina-tipos` `peinados-frente` |

- El archivo principal de un sujeto no lleva contenido: `chica_gato.blend`.
- Vocabulario de vistas: `frente`, `tres-cuartos`, `perfil`, `detras`, `cara`, `ojos`, `boca`, `detalle`. Una imagen con varias vistas es una `lamina`. Con tema y vista: `<tema>-<vista>`.
- Etapas de un personaje: `esculpida` (y las que vengan: `retopo`, `texturizada`…), siempre como contenido del mismo sujeto.
- **Sin versiones (`_v2`, `_final`, `_nuevo`) ni fechas en el nombre.** Una salida se regenera y se sobrescribe. La fecha solo va en carpetas de `pruebas/` y `_archivo/`, en formato `AAAA-MM-DD`.
- Sin espacios, acentos ni eñes en nombres de archivo y carpeta.

Dentro de las carpetas de `pruebas/` los archivos son libres (hojas `mandibula_REP_Priya.jpg`…), porque la carpeta ya dice qué son.

## En código

Un guion nunca compone una ruta de salida: se la pide a `scripts/rutas.py`.

```python
import rutas as R
R.base_blend(R.BASE_ESTILIZADA)                 # <raíz>/BASE-ESTILIZADA-REFINADA.blend
R.base(R.BASE_ESTILIZADA, 'reparto-perfil')     # _salidas/bases/BASE-ESTILIZADA-REFINADA/BASE-ESTILIZADA-REFINADA__reparto-perfil.png
R.tipos('TIPOS-MAESTRA', None, 'blend')         # _salidas/tipos/TIPOS-MAESTRA.blend
R.personaje('chica_gato', None, 'blend')        # _salidas/personajes/chica_gato/chica_gato.blend
R.personaje('chica_gato', 'esculpida-lamina')   # .../chica_gato__esculpida-lamina.png
R.web('priya')                                  # _salidas/web/priya/priya.html
R.web_indice()                                  # _salidas/web/PERSONAJES.html
R.prueba('12-principios')                       # _salidas/pruebas/<hoy>_12-principios/   (carpeta)
R.tmp('algo.png')                               # _salidas/tmp/algo.png
R.slug('Chica Gato')                            # 'chica_gato'
```

Las funciones crean la carpeta y **dan error si el nombre no cumple la norma**. Los guiones que usan `utilidades` lo tienen como `PR.R`. Una categoría nueva de salida se añade como función en `rutas.py`, no como ruta suelta en un guion.

## Nombres dentro de Blender

| Prefijo | Qué |
|---|---|
| `BASE_` | objetos de la base realista (`BASE_cabeza`, `BASE_busto`) |
| `EST_` | base estilizada (`EST_cabeza`) |
| `EJ_` `REP_` `PEI_` `VAR_` | ejemplos, reparto, catálogo de peinados, variantes |
| `<cabeza>_<pieza>` | piezas y montaje (`REP_Priya_ojos`, `REP_Priya_raiz`, `REP_Priya_giro`) |
| `COL_` `MAT_` `CAM_` `REF_` | colecciones, materiales, cámaras, referencias |
| `MAT_<Piel\|Pelo\|Labio\|Iris>_<cabeza>` | colores propios de una cabeza |

Claves de forma en `minusculas_con_guion_bajo`; por zona `Z_<zona>_<volumen|tamano|altura>` (realista) y por masa `M_<Masa>_<…>` (estilizada). Propiedades `est_*` (diseño, hay que regenerar) y `expr_*` (animables en vivo).

## Antes de un commit

0. Ejecutar la comprobación; tiene que terminar en `COMPROBADO`:
   ```
   blender -b BASE-ESTILIZADA-REFINADA.blend --python-exit-code 1 -P scripts/comprobar.py
   ```
   Cubre los puntos 2, 3 y 5 y avisa del 4.
1. `git status` no debe enseñar nada dentro de carpetas `_*/`, ni `*.blend1`, ni `__pycache__`.
2. En la raíz, solo `BASE-MAESTRA.blend` y `BASE-ESTILIZADA-REFINADA.blend` como `.blend`.
3. Si cambió `scripts/estilizado.py` o `scripts/base_estilizada.py`: la base está regenerada con `scripts/base_refinada.py` (el texto `EST_reajustar.py` de dentro coincide con `estilizado.py` + `refinado.py`) y tiene 770 vértices.
4. Si cambió `scripts/web/main.js`: `visor.min.js` está recompilado. Si cambió el HTML o el CSS de las páginas: `npm run scan` en `scripts/web` sin hallazgos altos ni medios.
5. Las imágenes del README viven en `docs/img/` (copias reducidas en JPG); no se enlaza a `_salidas/`.
6. Nada de `_ref/` en carpetas versionadas: son imágenes de otros autores.

El repositorio vive fuera de Google Drive (`git init --separate-git-dir`, ver README): en la carpeta de trabajo `.git` es un archivo de una línea, no una carpeta. No lo conviertas en carpeta ni hagas `git init` normal dentro de Drive.

Cada regeneración de una base cambia el `.blend` entero en Git (2–4 MB): regenera y sube la base solo cuando cambie de verdad.

## Limpieza

- Se puede borrar sin preguntar: `_salidas/tmp/`, `__pycache__/`, `*.blend1`.
- Se puede borrar y regenerar: todo `_salidas/bases/`, `_salidas/tipos/`, `_salidas/web/` y los personajes que salen de un guion.
- **No se borra sin preguntar:** un `.blend` de personaje esculpido o retocado a mano, `_sketch/`, `_ref/`, `_archivo/`. Lo que estorba pero no se puede regenerar se mueve a `_archivo/<AAAA-MM-DD>_<motivo>/` con una nota de qué es.
