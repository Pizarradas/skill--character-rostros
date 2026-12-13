# Personajes y variantes

> **Cuándo usar esta guía:** crear un personaje, una variante o un rostro concreto a partir de BASE-MAESTRA (realista, para esculpir) o de BASE-ESTILIZADA-REFINADA (cartoon, animable), por guion o a mano, incluido el parecido a una imagen de referencia. Úsala cuando el usuario pida un personaje nuevo, una variante, un rostro «como esta referencia» o redondear un personaje para ilustración.

## Elegir base

| El usuario quiere… | Base | Guion |
|---|---|---|
| Un rostro para **esculpir** él, anatomía realista o semirrealista | BASE-MAESTRA | `scripts/generar_personaje.py` (+ `esculpir_suave.py`) |
| Un personaje **estilizado / cartoon**, con ojos, cejas, boca, pelo y expresiones, para animar o llevar a web | BASE-ESTILIZADA-REFINADA | copia de `scripts/variante_referencia.py` |

Si dice «base maestra» pero pide ojos, cejas, boca o pelo con controles, es la estilizada: la realista no tiene deslizadores de esas piezas. Dilo al elegir.

Las bases **no se modifican**: cada guion carga la base, trabaja en memoria y guarda en `_salidas/personajes/<nombre>/`. El nombre va en `minusculas_con_guion_bajo` (`rutas.slug('Chica Gato')` → `chica_gato`).

## Sobre BASE-MAESTRA

1. Añadir una entrada a `PERSONAJES` en `scripts/generar_personaje.py`: `nombre: (claves de la cabeza, claves del busto, giro de la vista 3/4, elevación)`.
2. Generar:
   ```
   blender -b BASE-MAESTRA.blend -P scripts/generar_personaje.py -- <nombre>
   ```
   → `<nombre>.blend` (objetos `<nombre>_cabeza`, `<nombre>_busto`, colección `COL_<nombre>`) y `<nombre>__lamina.png` (frente, 3/4, perfil y 3/4 con zonas).
3. Opcional, para ilustración o anime — redondear los planos protegiendo ojos, nariz, boca y orejas:
   ```
   blender -b _salidas/personajes/<nombre>/<nombre>.blend -P scripts/esculpir_suave.py -- <nombre> [iteraciones]
   ```
   → `<nombre>__esculpida.blend` (malla real de ~81 000 vértices, sin deslizadores) y `<nombre>__esculpida-lamina.png` (antes / después). 60 iteraciones por defecto borran los planos y dejan una cabeza lisa.
4. El usuario esculpe a mano sobre el resultado.

Valores: ±0,2 a ±0,6 dan rostros creíbles; `femenino` y `suave` ≤ 1. Los deslizadores se suman. Lista completa en la guía [`base-maestra`](base-maestra.md). El guion falla si una clave no existe (`assert not falta`).

## Sobre BASE-ESTILIZADA-REFINADA

1. Copiar `scripts/variante_referencia.py` a `scripts/variante_<nombre>.py` y cambiar:
   - `NOMBRE` (objeto en Blender, `VAR_<Nombre>`) y `SALIDA` (nombre de archivos, `<nombre>`).
   - `TITULO`: el **nombre propio** del personaje (Bruno, Vera, Lucía, Noa, Teo…), no una descripción («Luchador de la cinta»). Es el que sale en su página y en el índice web; se guarda en la cabeza (`titulo`, y `salida` con la carpeta) y `exportar_web.py` lo lee de ahí. No repitas un nombre del reparto de la base (Amara, Hiro, Ingrid, Kofi, Mateo, Omar, Priya).
   - `FORMA`: claves de forma de la cabeza.
   - `PIEZAS`: propiedades `est_*` sin el prefijo.
   - `COLORES`: `Piel`, `Pelo`, `Labio`, `Iris`, **en lineal**.
   - Quitar `aros()` si no lleva pendientes. Un accesorio propio es un objeto hijo de la cabeza con `bloqueado = 1`.
   - Otro ejemplo completo: `scripts/variante_luchador.py` (rasgos duros, peinado 13 y una cinta en la frente con nudo y colas).
2. Generar:
   ```
   blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/variante_<nombre>.py
   ```
   → `<nombre>.blend` (solo el personaje y la cámara, con `EST_reajustar.py` dentro) y vistas `__frente`, `__tres-cuartos`, `__perfil`, `__cara`.
3. Para probarlo animado en el navegador: guía [`web-threejs`](web-threejs.md).

Un punto de partida más rápido que la cabeza neutra: copiar los valores de un personaje parecido de `REPARTO` o `EJEMPLOS` en `scripts/base_estilizada.py`.

Para añadirlo **dentro de la base** (reparto permanente) en lugar de como archivo aparte: entrada en `REPARTO` y regenerar la base (guía [`base-estilizada`](base-estilizada.md)).

## Parecido a una referencia

1. Guardar la imagen en `_ref/` (no se sube: es obra de otro autor).
2. **Describir antes de tocar nada**: forma de cara, proporción de ojos, cejas, nariz, boca, cuello, pelo. Escribirlo como comentario al principio del guion.
3. Traducir a claves y propiedades, generar, y comparar la vista `__cara` y el perfil con la referencia. Iterar de lo grande a lo pequeño: silueta y proporciones → ojos → boca y nariz → pelo → color.
4. Decir al usuario qué no se ha conseguido en vez de darlo por bueno.

Recetas que ya funcionaron:
- Mirada felina: `ojos_rasgados` 1,2 + `ojo_alto` .76 + `rabillo` 1 + ceja exterior más alta que la interior.
- Cejas «salvajes»: `ceja_int` −.0055, `ceja_ext` +.0045, `ceja_arco` .0036, `ceja_largo` 1,38.
- Cara redonda y plana de ilustración (base realista): `G_cara_plana` .35, `mejillas` .9, `menton_ancho` −.7, `ojos_grandes` .7, `boca_ancha` −.9.
- Rasgos duros de luchador: `mandibula_ancha` 1 + `mandibula_angulo` 1,2 + `menton_punta` −.8 + `menton_ancho` .9 + `ceja_marcada` 1,2; ojos grandes y juntos (`ojo_radio` .0235, `ojos_grandes` 1,3, `ojos_separados` −1,2 y `ojo_dx` −.0055; ojo redondeado: `ojo_alto` .84, `parpado` 50, `iris` 1.85, `pliegue` 9, `lagrimal` 1, `ojos_rasgados` −.25, sin rabillo); nariz afilada (`nariz_ancha` −.6, `nariz_alas` .78, `nariz_puente` .72, `nariz_bulbo` −.7); cejas gruesas (`ceja_grosor` .008) bajas por dentro.
- Prenda que rodea la cabeza (cinta, diadema): medir el radio de la superficie por rayos a cada altura y tender la tela **recta entre el borde de abajo y el de arriba**, separada lo justo para no atravesar. Si se usa el radio máximo de todas las alturas, la cinta queda flotando delante de la frente, porque la frente se inclina hacia atrás.
- Niña de boceto, cabeza grande y ojos enormes (`scripts/variante_chica_mono.py`): `cara_corazon` 1,3 + `menton_punta` .8 + `menton_ancho` −.9 + `frente_abombada` .7; ojo grande (`ojo_radio` .0255, `ojo_alto` .95, `iris` 1.9) **hundido para que no salga como un globo de perfil** (`cuencas` .8 y `ojo_fondo` .48) y con `ojos_separados` negativo, porque un ojo de ese tamaño separado acaba pegado a la oreja; nariz pequeña **de malla, no de bola** (el usuario rechazó la bola): `nariz_raiz` .65 baja la raíz y quita el palo del puente, con `nariz_tamano` .62, `nariz_larga` −1,2, `nariz_arco` −1 y `nariz_bulbo` .9; boca de morritos estrecha (`boca_ancho` .44, `labio` .0023, volúmenes 1,2 y 1,3: con más, de perfil es un pico); cuello fino (`cuello_radio` .024); moño (peinado 5) con `pelo_nuca` −.028 y `pelo_lados` −.009 para que el pelo llegue a la oreja y a la nuca (sin eso, con un recogido parece rapada) y `pelo_grosor` .020 para que el cráneo ancho no asome por el casquete.
- Melena lisa con raya en medio: `pelo` 11 (o 12 con flequillo), `pelo_largo` 2,5.

## Diversidad

Rasgos **por individuo**, no por plantilla de origen; valores moderados en las claves ligadas al origen; color de iris propio en cada personaje. Exagerar con respeto: se exagera lo que hace único a ese personaje, no un rasgo de grupo.

## Trabajo a mano en Blender

Abrir la base → **Guardar como** `_salidas/personajes/<nombre>/<nombre>.blend` antes de tocar nada → trabajar. Nunca guardar encima de una base.

## Forma del ojo: almendrado o redondeado

Un ojo bajo y ancho (`ojo_alto` < .75), con el párpado recto tapando el iris (`parpado` > 55), sin pliegue, inclinado hacia arriba (`ojos_rasgados` > 0) y con rabillo se lee almendrado y de párpado liso. Para un ojo redondeado: `ojo_alto` ≈ .84, `parpado` ≈ 50, `pliegue` ≈ 9, `ojos_rasgados` ≤ 0, `rabillo` 0, pestaña fina. Al abrir el ojo hay que agrandar el iris (`iris` ≈ 1.85) o queda blanco alrededor y cara de susto. Bajar solo `ojos_rasgados` no basta (el usuario lo rechazó así).

El luchador acabó con ojo estrecho a petición del usuario, siguiendo su segunda referencia (`_ref/luchador_cinta_2.png`): `ojo_radio` .021, `ojo_alto` .60, `parpado` 63, `iris` 1.45, `pupila` .40, pestaña gruesa (`pestanas` .0019) con `rabillo` .25, `pliegue` 7, `lagrimal` .7 y cejas bajas en ceño (`ceja_int` −.010, `ceja_ext` .002). Los valores vigentes son los de `scripts/variante_luchador.py`.

Después pidió separar el iris del lagrimal: `mirada_abre` 11, `iris` 1.35, `lagrimal` .6 y ceja algo más fina (`ceja_grosor` .0066).

Con una tercera referencia (`_ref/luchador_cinta_3.png`) pidió la mandíbula «más gentil» y las cejas más gordas: `mandibula_ancha` y `mandibula_angulo` .45, `menton_ancho` .35, `menton_punta` −.15, `pomulos_marcados` .3, `mejillas` −.15, `cara_ancha` .35 y `ceja_grosor` .0105 (el máximo de `ceja_grosor` subió a .013).

Luego pidió los ojos «un poco más grandes»: `ojo_radio` .0235 y `ojo_alto` .63.

Con una cuarta referencia (`_ref/luchador_cinta_4.png`) pidió un semblante «más noble»: cara más corta y frente más ancha, nariz más corta y con más base (ya no un palo), boca más recogida, mentón firme, cuello grueso (`cuello_radio` .063), ojos menos juntos (`ojo_dx` −.0035) y ceño menos cerrado. Valores en `scripts/variante_luchador.py`.

Después pidió el cuello más estrecho (`cuello_radio` .054: el cuello grueso de la referencia no le gustó) y los ojos otro poco más grandes (`ojo_radio` .026).

Últimos ajustes: ojos algo más juntos (`ojo_dx` −.005, `mirada_abre` 11), párpados más abiertos (`parpado` 56) y orejas con relieve (`oreja_detalle` 1, `oreja` .031, `oreja_angulo` 20).

Para cerrar pidió una estructura facial «un poco más occidental»: cara más estrecha y larga (`cara_ancha` .15, `cara_larga` .15), pómulos menos anchos (`pomulos` .2), arco de la ceja más marcado (`ceja_marcada` 1.5), nariz con más puente y proyección (`puente_alto` 1.1, `nariz_proyectada` .85, `nariz_larga` 0), mentón algo más adelantado, ojo sin rasgar ni rabillo (`ojos_rasgados` −.05, `rabillo` 0), más alto (`ojo_alto` .67) y con el pliegue más alto (`pliegue` 9).

Con una quinta referencia (`_ref/luchador_cinta_5.png`) pidió el peinado y las cejas como en ella: peinado 14 (capas con flequillo de picos sobre la cinta) en lugar del 13, y cejas en cuña, rectas, gruesas y muy bajas por dentro (`ceja_int` −.012, `ceja_ext` .006, `ceja_grosor` .0115, `ceja_arco` 0, `ceja_largo` 1.6).

El luchador lleva patillas (`patillas` 1).
