# BASE-ESTILIZADA-REFINADA

> **Cuándo usar esta guía:** trabajar con BASE-ESTILIZADA-REFINADA.blend, la base de personajes estilizados o cartoon (cabeza lisa de 770 vértices más piezas regenerables, expresiones y piel animables, mapa anatómico de parches, peinados y montaje). Úsala para regenerarla, cambiar piezas (ojos, párpados, cejas, boca, nariz, orejas, pelo, cuello), añadir propiedades est_*, gestos expr_*, peinados o deslizadores de forma, y para diagnosticar piezas que flotan, atraviesan o salen dentadas.

## Cuatro archivos, un guion embebido

BASE-ESTILIZADA-REFINADA.blend es **la única base estilizada y la referencia** para todo personaje estilizado. La antigua `BASE-ESTILIZADA.blend` (jaula de 194 vértices, sin capa de refinado) se retiró el 2026-12-13: no la recrees.

- `scripts/base_refinada.py` — **generador**. Es lo único que se ejecuta: carga `base_estilizada.py`, instala encima `refinado.py` y guarda el `.blend` y sus vistas.
- `scripts/base_estilizada.py` — **primera capa del generador** (no se ejecuta suelto). Dibuja la jaula de la cabeza (`jaula()`, tablas `ANILLOS` y `CONTORNO`, calcada sobre la referencia del usuario), crea los deslizadores, y construye `EST_cabeza`, los ejemplos (`EJEMPLOS`), el reparto (`REPARTO`) y el catálogo de peinados.
- `scripts/estilizado.py` — **piezas y comportamiento**: `construir(o)`, `montar(o)`, tablas `PROPS`, `EXPR`, `EXAG`, `GESTOS`, `FORMAS`, `PIEZAS`, `NARIZ`, `PEINADOS`.
- `scripts/refinado.py` — **capa de refinado**: se ejecuta después de `estilizado.py` en el mismo espacio de nombres y redefine lo que refina (ver [Capa de refinado](#capa-de-refinado)).

El generador mete `estilizado.py` seguido de `refinado.py` en el `.blend` como texto **`EST_reajustar.py`**: es lo que el usuario ejecuta dentro de Blender. Edita siempre los `.py` y regenera. Nunca edites el texto embebido: se pierde.

## Regenerar

```
blender -b --factory-startup -P scripts/base_refinada.py
```

Debe terminar con `OK jaula 770 vertices 768 caras 768 quads aristas abiertas 0 113 claves 362 objetos` y `OK BASE-ESTILIZADA-REFINADA 770 vertices 113 claves (11 de piel) 27 cabezas con estirar 362 objetos`. Escribe `BASE-ESTILIZADA-REFINADA.blend` y 14 vistas en `_salidas/bases/BASE-ESTILIZADA-REFINADA/` (`__frente`, `__tres-cuartos`, `__perfil`, `__sin-pelo`, `__ojos`, `__boca`, `__detalle`, `__fila`, `__peinados-*`, `__reparto-*`). Mira `__ojos`, `__boca`, `__detalle` y un perfil antes de dar un cambio por bueno. Con `-- ensayo` al final no toca la base: escribe `_salidas/tmp/ENSAYO-REFINADA.blend` y sus vistas.

**Antes de regenerar, pregunta si el usuario tiene el archivo abierto.** Si después guarda su sesión (Ctrl+S), la versión antigua pisa la nueva: una cabeza con otro número de vértices que 770 es la señal. Si cambia la jaula, una sesión abierta no se puede actualizar en el sitio: tiene que recargar desde disco (Archivo → Revertir) y eso lo hace él.

## Qué hay dentro

| Colección | Contenido |
|---|---|
| `COL_BASE-ESTILIZADA` | `EST_cabeza` con todas sus piezas y placas (`est_piezas = 1`), y `CAM_orto` |
| `COL_Ejemplos` | `EJ_Peque`, `EJ_Forzudo`, `EJ_Villano`, `EJ_Bonachon`, `EJ_Chica` |
| `COL_Reparto` | `REP_Amara`, `REP_Hiro`, `REP_Priya`, `REP_Mateo`, `REP_Ingrid`, `REP_Omar`, `REP_Kofi` (y = −0,5) |
| `COL_Peinados` | `PEI_<n>_<nombre>`, la cabeza base con cada peinado (y = 0,45) |

Una **cabeza** es cualquier malla con la propiedad `est_base`. Sus piezas son hijas suyas, `<cabeza>_<pieza>`: `_ojos`, `_parpados`, `_cejas`, `_boca`, `_nariz`, `_orejas`, `_pelo`, `_cuero`, `_mechones`, `_pelo_extra` (bigote/perilla), y con `est_piezas = 1` las placas `_antifaz`, `_cuencas`, `_pomulos`, `_mandibula`, `_hocico`, `_menton`, `_patillas`.

Montaje (`montar(o)`): `<N>_raiz` (mover/escalar el personaje) → `<N>_cuello`, y → `<N>_giro` (punto de giro de la cabeza) → cabeza → piezas. **Para mover un personaje se mueve la raíz.** `raiz_de(o)` la devuelve.

## Los tres tipos de control de una cabeza

**1. Claves de forma (62 + 2), rango −2…2.** Cambian la jaula; después hay que regenerar las piezas.
- Las 23 de proporción y `femenino`: las mismas de BASE-MAESTRA (se importan de `base_maestra.MORFOS`).
- Por masa: `M_<masa>_volumen` / `_tamano` / `_altura`, con masa = `Craneo` `Antifaz` `Ojo` `Nariz` `Mandibula` `Hocico` `Frente` `Pomulo` `Menton`.
- De forma (tabla `FORMAS`): `menton_punta` `menton_redondo` `mandibula_angulo` `papada` `pomulos_altos` `pomulos_marcados` `mejillas_llenas` `frente_ancha` `frente_alta` `frente_abombada` `sienes`.
- Animables, no de diseño: `mandibula_abre`, `mandibula_sorpresa` (las gobiernan `expr_mandibula` y `expr_sorpresa`).

**2. Propiedades `est_*` (tabla `PROPS`: valor, mínimo, máximo, descripción).** Definen las piezas; después hay que regenerar.
- Vista: `ver_zonas` (colores de masas / piel), `planos` (facetado / Subsurf), `piezas` (placas sí / no).
- Ojos: `ojo_radio` `ojo_fondo` `ojo_alto` `ojo_dx` (separación fina: el deslizador `ojos_separados` solo da 4 mm por unidad) `lagrimal` (0–1: afila y baja el rincón del ojo hacia la nariz y crea la carúncula, pieza `_lagrimal`: un parche rosado plano sobre el globo que los párpados recortan; como bolita o huso encima parece un grano pegado y el usuario lo rechazó) `pliegue` (surco del párpado superior, en grados sobre el borde; 0 = párpado liso; crea la pieza `_pliegue`) `pupila` `iris` `mirada_x` `mirada_z` `parpado` `pestanas` `rabillo`.
- Cejas: `ceja_int` `ceja_ext` `ceja_grosor` `ceja_largo` `ceja_arco`.
- Boca: `sonrisa` `boca_abierta` `boca_ancho` `labio` `labio_inf` `arco_cupido` `dientes`.
- Nariz: `nariz_tamano` `nariz_alas` `nariz_puente` `nariz_arco` `nariz_punta` `nariz_bulbo` `nariz_bola`.
- Pelo: `pelo` (0–14) `pelo_largo` `pelo_frente` `pelo_grosor` `patillas` (0–1,5: cuña de pelo delante de la oreja, pieza `_patillas`; 0 = sin patillas) `bigote` `perilla`.
- Otros: `oreja` `oreja_ancho` `oreja_angulo` `cuello_radio` `cuello_largo` `arrugas` (0–3).
- `est_giro` (punto de giro de la cabeza sobre el cuello) lo calcula `construir`; no se toca a mano.

**3. Propiedades `expr_*`, en vivo y animables** (drivers sin Python; no hay que regenerar).
- Expresiones 0–2: `alegre` `enfado` `sorpresa` `triste`. El tramo 0–1 es la pose normal (`EXPR`); el 1–2 es una pose exagerada **diseñada aparte** (`EXAG`), no el doble.
- Gestos (`GESTOS`): `parpadeo` `guino_izq` `guino_der` (0–1), `ceja_izq` `ceja_der` `boca_lado` `mirada_x` `mirada_z` (−1…1), `mandibula` `boca_o` `boca_e` (0–1), `pelo_x` `pelo_y` (−1…1).
- Izquierda y derecha son **las del personaje** (izquierda = x > 0).

Colores: `color('MAT_<Piel|Pelo|Labio|Iris>_<cabeza>', (r, g, b))`. Son lineales: un tono visto en pantalla hay que pasarlo de sRGB a lineal (piel melocotón = (.85, .36, .20)).

Peinados (`est_pelo`): 0 calvo, 1 corto, 2 tupé, 3 melena, 4 flequillo, 5 moño, 6 punta, 7 raya, 8 afro, 9 rapado, 10 trenzas, 11 raya en medio, 12 raya en medio con flequillo, 13 pincho corto, 14 capas con flequillo de picos.

## Regenerar las piezas

Dentro de Blender: seleccionar la cabeza (o una pieza suya) y ejecutar `EST_reajustar.py` (Alt+P). Sin selección, reajusta todas. Una pieza con `bloqueado = 1` no se regenera.

Desde un guion, sin ejecutar su final:

```python
E = {}
exec(compile(bpy.data.texts['EST_reajustar.py'].as_string().replace("if __name__ == '__main__': reajustar_seleccion()", ''), 'EST_reajustar.py', 'exec'), E)
E['construir'](o); E['montar'](o)
```

## Cambios habituales

- **Propiedad nueva:** entrada en `PROPS` + usarla en `construir`. `preparar(o)` la crea en las cabezas que no la tienen.
- **Gesto nuevo:** entrada en `GESTOS` + claves en la pieza con los ayudantes `_clave` / `_expr` (driver SUM, remapeo con los puntos de la curva; hay que vaciar `keyframe_points` antes de insertar).
- **Deslizador de forma nuevo:** función `_f_<nombre>` + entrada en `FORMAS`; `claves_forma(o)` lo añade al regenerar.
- **Peinado nuevo:** entrada en `PEINADOS` con `nombre`, `linea` (nacimiento: lista de (ángulo, altura z); 0 frente, 90 lado, 180 nuca) y `mechones` (camino de (ángulo, t, despegue); t 0 coronilla, 1 nacimiento, >1 cuelga; `w` ancho, `g` grosor, `par`, `punta`, `llama`, `fino`, `recoge`). Subir el máximo de `pelo` en `PROPS`.
- **Personaje del reparto:** entrada en `REPARTO` de `base_estilizada.py` (`s` claves, `p` propiedades sin el prefijo `est_`, `piel`, `pelo`, `labio`, `iris`).

## Reglas aprendidas (cada una costó un rechazo)

- **Medir antes de construir.** La jaula está calcada de `_ref/estilizada_planos.png` (rejilla de 10 px; ojo a z = .107, mentón a z = 0). No inventes proporciones.
- **Las piezas son objetos con contorno propio**, no colores sobre una rejilla. Las placas se rellenan con parche de Coons (quads, sin triángulos) y llevan Shrinkwrap «Apoyo» + Solidify + Bevel «Canto».
- **Mide la inclinación de la superficie antes de apoyar piezas simétricas.** La cara está girada ~30° hacia fuera en el ojo: el ojo se construye en un marco girado (`giro` = 0,65 × inclinación) y el iris solo sigue un 30 % (`gm`); con el 100 % la cara queda bizca.
- **Párpados:** un solo anillo de quads por ojo, tendido desde el borde libre hasta un contorno escondido en la cuenca. Bandas que giran sobre el eje del ojo dejan cuña de perfil y enseñan el globo por los lados.
- **Parpadeo en tres tramos** (`parpadeo_a_`, `parpadeo_b_`, `parpadeo_`): con una sola clave lineal el iris atraviesa el párpado a medio cerrar.
- **Enfado y tristeza llevan párpado oblicuo** (`sesgo` en `EXPR` / `EXAG`); solo cerrar el párpado se lee como sueño.
- **Factores sobre el globo:** iris 1,045 · pupila 1,055 · brillo 1,065 · párpado 1,115. Con menos margen el iris asoma al parpadear.
- **Un flequillo se hace desviando un mechón del peinado**, no sumando otro encima («pegote»). Dos mechones que caen por el mismo ángulo se atraviesan: uno por sitio. En `_mechon` el ancho `w` va perpendicular al recorrido.
- **Iris pegado al lagrimal (`mirada_abre`):** con ojos juntos la piel de la nariz tapa el lado interior del globo y la abertura del párpado queda descentrada hacia la sien (en el luchador va de −35° a +64°); el iris, en el centro del globo, cae junto al lagrimal y la cara parece bizca. `est_mirada_abre` (grados, −15…25) lleva cada iris hacia su sien; el luchador usa 11. El parche del lagrimal mide 6 + 7·`lagrimal` grados de ancho.
- **Aro del párpado:** sin cuenca el párpado es una cúpula posada en la cara. El modificador `Fundido` (Data Transfer de normales desde la cabeza, grupo `contorno`) funde el sombreado del borde con la piel; queda una línea fina de silueta, que solo se quita modelando la cuenca.
- **Fundido y parpadeo:** las claves del GLB traen normales calculadas de la geometría, así que al parpadear el aro recuperaba su canto duro. El peso del grupo `contorno` viaja como UV `contorno` y `scripts/web/main.js` anula con él la normal de las claves en el borde. Tras tocar `main.js` hay que recompilar `visor.min.js` (`npm install && npm run build` en `scripts/web`).
- **Orejas con relieve (`oreja_detalle`):** 0 = pabellón liso de siempre (los personajes anteriores no cambian); 1 = hélix, antihélix, concha, trago y lóbulo redondo, con malla de 14×14. El luchador lo lleva a 1.
- **Pliegue del párpado:** `plg()` lo calcula desde el mismo borde que `parp()`, así que va paralelo a la pestaña y tiene claves de parpadeo y de gesto.
- **Peinado 14, capas (`_capas`):** mechones anchos en hoja (`llama`), tumbados, en tres capas solapadas desde la coronilla; la de abajo rebasa la línea de nacimiento (flequillo de picos sobre la frente o la cinta) y a los lados la punta se despega. Con despegues de .010–.020 queda plano y fino: hacen falta .022–.040 y anchos de .040–.050 para que tenga cuerpo.
- **Peinado 14, efecto casco:** si todos los mechones llevan el mismo despegue forman una cáscara lisa y la silueta de arriba es una cúpula; el usuario lo vio como «un casco». Remedio: altura propia por mechón (×.7–1.3), uno de cada tres levanta la punta, menos bulto en las sienes y una docena de mechones cortos casi de pie en lo alto.
- **Peinado 14, parte de atrás:** detrás (ángulo > 105°) las capas van al doble de densidad, más estrechas y más cortas (escalonadas) y acaban encima de la cinta; debajo va una fila propia de mechones finos pegados a la nuca, más largos en el centro. Si las capas de atrás son iguales que las de delante salen conchas lisas que se tragan la cinta.
- **Pinchos de la nuca:** un pincho perpendicular al cráneo en la nuca sale horizontal y desde atrás solo enseña la base (escamas). Detrás la punta debe subir hacia la coronilla (t de la punta ≈ t de la raíz − .15). Los pinchos van con sección `g = .5·w` y perfil `llama` afilado.
- **Pelo de punta corto (peinado 13, estado actual):** pinchos triangulares cortos (alza ≈ .04–.056), de base ancha (sin `fino`), casi perpendiculares al cráneo y densos; las bases se funden y la silueta queda dentada. Es lo que pidió el usuario al dar una referencia concreta; la versión anterior de mechones largos barridos está descrita debajo.
- **Pelo de punta: que no se vean dos niveles** (casco liso + pinchos encima; el usuario lo rechazó). Todo el pelo son mechones: la primera fila **nace en la línea de nacimiento** (t ≈ .985) y sube, y cada fila tapa la raíz de la de detrás; el casquete se deja fino (`grosor` .3) y solo cierra huecos y hace las sienes (peinado 13, función `_pinchos`). Mechones `llama=True` + `fino=True` (planos, raíz estrecha, afilados de forma continua), estrechos (w ≈ .02), muchos, cada uno algo torcido y con largo y altura propios. Con `punta=True` y pocos mechones gordos salen bultos con un botón en la punta; anchos parecen hojas; todos iguales, un peine. Por detrás y en la coronilla, lo mismo que delante (mechones estrechos y densos, en capas): pocos y anchos dejan ver el casquete liso entre ellos y se leen como calvas; el casquete no baja de `grosor` .5 o asoma la piel. Revisar siempre desde atrás y desde arriba. La fila de la frente va solo sobre la frente (±48°): en las sienes la línea de nacimiento baja y los mechones atravesarían una cinta o unas gafas.
- **Línea de nacimiento del pelo:** cada peinado trae la suya (`_linea`); `est_pelo_nuca` la sube o baja de detrás de la oreja a la nuca y `est_pelo_lados`, sobre la oreja y la sien. Con recogidos (moño) y orejas pequeñas hay que bajarlas o queda piel a la vista y parece rapado.
- **Nariz pequeña:** `est_nariz_raiz` (0…1) baja la raíz de la nariz hacia la punta. Sin ella, una nariz corta sigue naciendo entre los ojos y deja un palo estrecho en el puente.
- **Con ojos grandes**, comprueba que el pelo no entra en el ojo ni la ceja, y que la ceja no queda corta (`est_ceja_largo`).
- **La boca habla con labios, cavidad oscura y dientes de arriba; sin lengua** (decisión del usuario, 2026-12-13). La boca es un relieve de 1–2 mm por delante de la piel, no un hueco: la lengua no tiene fondo, queda casi coplanaria con el interior y a aberturas pequeñas se pelea con él (moteado en el visor). `est_lengua` vale 0 por defecto; ponlo a 1 solo en un personaje de boca muy abierta. `est_dientes` 1 (arriba) en todo personaje que hable; los de abajo (2) vuelven a dar una banda clara junto al labio inferior. `est_dientes_alto` regula cuánto asoman.
- **Si se activa, la lengua es una pieza con contorno propio** dentro de la malla de la boca (una rejilla de 8 × 4 quads con el material `MAT_EST_Lengua`): un montículo de borde en arco que nace tras el labio de abajo, mide como mucho media abertura y tiene alto cero con la boca cerrada. Antes eran caras del interior pintadas de rosa y salía una banda de esquinas cuadradas pegada al labio, que al hablar se confundía con encía o dientes de abajo (el usuario lo señaló). Con `est_dientes = 2` la lengua se queda por detrás de los dientes de abajo. No asoma hasta que la boca abre 3 mm, y tanto ella como el interior (`MAT_EST_BocaInterior`) son muy oscuros a propósito: las luces del visor three.js aclaran mucho los colores y, con un interior granate medio y una lengua rosa, la boca entreabierta era todo del color del labio. **Juzga la boca en el visor web, no solo en Blender.** La rejilla de la lengua baja 2 mm por detrás del labio de abajo para que sus caras nunca tengan área cero: aplastada en una línea con la boca cerrada, sus normales eran basura y en el visor salía moteada.
- **La boca va por delante de la piel**: la cabeza no tiene agujero de boca. Interior, dientes y lengua son geometría apoyada en la superficie.
- **Nunca recorras `bpy.data.objects` mientras `construir()` crea y borra objetos**: cierra Blender. Reúne antes las cabezas en una lista (`reajustar_seleccion` ya lo hace).
- En una sesión abierta del usuario, regenera las cabezas **de una en una**, no todas en una sola llamada.

## Límites conocidos (sin resolver)

- Todas las narices parten del mismo prisma; `nariz_larga` muy negativa no baja de un palo estrecho.
- El afro es un casco liso (no hay textura de rizo); bigote y perilla son elipsoides.
- Sin cuenca, un ojo grande se lee como globo saliente con aro (haría falta hundir la cuenca en la jaula).
- Mechones que entran en cuello y oreja al inclinar; cuellos gruesos cuya bóveda abulta en la nuca al cabecear 25°.
- La edad solo se expresa con líneas (`est_arrugas`), canas y proporciones.

## Capa de refinado

`scripts/refinado.py` redefine `construir` y `montar` y varias funciones sueltas de `estilizado.py`. Las piezas, los ejemplos, el reparto y los peinados son los de `estilizado.py` y `base_estilizada.py`; la jaula que dibuja el generador (194 vértices) se subdivide una vez (770).

Lo que añade a cualquier cabeza:

- **Piel animable (tabla `PIEL`, claves `piel_*` de la cabeza).** La piel se mueve con los controles que ya existían, sin controles nuevos: `alegre` sube y abomba las mejillas, `enfado` baja y junta el ceño, `sorpresa` sube la frente y estira las mejillas, `triste` sube el extremo interior de la ceja y deja caer las mejillas; `guino_izq/der` y `boca_lado` suben la mejilla de su lado y `ceja_izq/der` mueven la piel de la ceja. Las piezas de `SIGUEN` (`_boca`, `_nariz`, `_arrugas`, `_pelo_extra`, `_patillas`) reciben una clave con el mismo nombre y acompañan a la piel; las placas la siguen solas. Ojos, párpados y cejas no la siguen a propósito.
- **`expr_estirar` (−1…1).** Estira o encoge la cabeza conservando el volumen (alto ×1,38 con +1; `ESTIRA`). Son tres drivers en la escala de `<N>_giro`, así que estira a lo largo de la cabeza aunque esté girada y el cuello no se deforma. **No escales `<N>_giro` a mano**: lo gobierna este control.
- **`expr_mofletes` (−1…1).** Hincha o chupa las mejillas.
- **Siete deslizadores de forma más** (en `FORMAS`, rango −2…2): `cuencas`, `cara_corazon` (negativo = cara de pera), `occipital`, `carrillos`, `perfil_convexo` (negativo = cara plana), `hocico`, `asimetria`.

### Mapa anatómico de parches (`est_parches = 1`, con `est_piezas = 1`)

Las siete placas de la base se parten por líneas anatómicas **sin mover su contorno exterior**, que sigue siendo el de la referencia (tabla `PIEZAS_ANAT` en `refinado.py`; `est_parches = 0` vuelve a las siete). Cada parche es una unidad con hueso, grasa o músculo propio, y por eso sirve a la vez para modelar y para animar. No busca realismo: la anatomía decide **dónde se corta**, no cuánto detalle hay.

| Parche (pieza) | Sale de | Qué es | Modela | Lo mueven |
|---|---|---|---|---|
| `frente` | nuevo | hueso frontal, músculo frontal | frente plana o abombada | `sorpresa`, `ceja_*` |
| `sien` | nuevo | fosa temporal | sien hundida o llena | casi nada (zona rígida) |
| `entrecejo` | antifaz | glabela y raíz de la nariz (prócer, corrugador) | entrecejo saliente, raíz nasal | `enfado` |
| `arco` | antifaz | arco superciliar | ceño marcado, ojo hundido | `enfado`, `triste`, `ceja_*` |
| `cuencas` | base | órbita y párpados (orbicular) | ojo hundido o a ras | `parpadeo`, `guino_*` |
| `ojera` | antifaz | párpado inferior y surco de la ojera | bolsas, ojo cansado | `alegre`, `guino_*` |
| `pomulos` | base | hueso cigomático y grasa malar | pómulo alto, marcado | `alegre`, `boca_lado` |
| `mejilla` | mandíbula | mejilla blanda (bucinador, grasa bucal) | mejilla llena o chupada | `mofletes`, `alegre`, `triste` |
| `masetero` | mandíbula | rama de la mandíbula y masetero | mandíbula ancha, ángulo | `mandibula` (zona dura) |
| `carrillo` | mandíbula | borde de la mandíbula junto al mentón | carrillos, edad | `mandibula`, `triste` |
| `labio_sup` | hocico | labio superior y filtrum (orbicular de la boca) | hocico, labio largo | `boca_o`, `boca_e` |
| `labio_inf` | hocico | labio inferior y surco mentolabial | labio saliente | `mandibula`, `boca_o` |
| `comisura` | nuevo | modiolo: nudo donde se cruzan los músculos que tiran de la boca | — (es un punto de referencia) | `alegre`, `triste`, `boca_lado` |
| `menton` | base | mentón (músculo mentoniano) | mentón saliente o huidizo | `mandibula` |

Fuentes del reparto: las unidades estéticas de la cara (González-Ulloa), los compartimentos de grasa facial (Rohrich y Pessa, 2007), las unidades de acción del FACS (Ekman y Friesen) y los planos de cabeza de los manuales de dibujo (Loomis, Bridgman, Asaro). Se toman como criterio de corte; las medidas siguen saliendo de la referencia del usuario.

- **Deslizadores por parche:** `P_<parche>_volumen` (sale o entra) y `P_<parche>_altura` (sube o baja), rango −1…2, 3 mm por unidad en el centro (`claves_parche`). El peso es 1 dentro del contorno. Medido sobre la superficie suavizada: con la jaula densa todos llegan a 2,1–3,0 mm (antes `comisura` 1,5, `cuencas` 1,9 y `patillas` 1,0) y el efecto queda más ceñido al parche. El peso cae en 4 mm fuera del contorno.
- **Límite:** por debajo de −1 las placas vecinas se rompen (el contorno se traza con rayos y la abolladura los desvía); por eso el mínimo es −1. A −1 la placa del pómulo todavía se alarga hacia la oreja con `P_mejilla_volumen` o `P_masetero_volumen`. Es un defecto de la vista de placas, no de la piel.
- Prueba: `blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/pruebas/prueba_parches.py` → `_salidas/pruebas/<fecha>_parches/` (`mapa.png`, `deslizadores.png`).
- **Subunidades de la nariz** (`subunidades_nariz`, materiales `MAT_EST_Nariz<Dorso|Pared|Punta|Ala|Base>`): la nariz sigue siendo una sola malla lisa y sus caras se reparten por color. Cada subunidad es la zona que gobierna una propiedad: dorso → `nariz_puente` y `nariz_arco`; punta → `nariz_punta` y `nariz_bulbo`; alas → `nariz_alas`. Los bordes entre subunidades salen escalonados porque la rejilla de la nariz es de 7 × 8 caras.
- Pendiente: no hay parche bajo el mentón (las placas se proyectan desde el eje hacia fuera y no llegan a esa cara).

### Párpado, pestaña y oreja

`estilizado.py` construye estas piezas con funciones sueltas (`_asentar_parpado`, `_parpado_abajo`, `_pestana`, `_oreja`, `_labio_anillos`, `_labio_volumen`) y la tabla `OJO`, que `construir()` busca por nombre. `refinado.py` las redefine: la versión que cuenta es la suya.

- **Párpado.** El parpadeo cierra a media altura del ojo (`OJO['cierre']` = 100°, antes 112°, en el borde de abajo) y el párpado inferior sube a su encuentro a partir de 70° (`PARPADO['sube']`). El casquete ya no se posa sobre la cara como una burbuja: donde queda a menos de 1,2 mm de la piel se funde con ella (`PARPADO['filete']`) y lo que quedaba escondido se tiende justo bajo ella. Solo sin placas (`est_piezas = 0`); con placas el párpado sigue dentro de su cuenca.
- **El aro fino que rodea el ojo en el visor y en las vistas** es el contorno de objeto de Workbench (`show_object_outline`), no la malla: sin ese contorno, y en three.js, no se ve.
- **Pestañas**, arriba y abajo, colgadas del borde libre de cada párpado: se recalculan en cada pose, así que parpadeo, guiños y gestos las llevan. Resueltas como en `_ref/pestanas_grafica.png`: una banda gráfica, oscura y plana, tendida sobre el párpado (y sobre la piel donde el párpado se acaba), que termina en punta hacia la nariz y en rabillo hacia la sien; abajo, una línea fina; y, si se piden, púas triangulares en la esquina exterior.

| Propiedad | Rango | Qué hace |
|---|---|---|
| `est_pestanas` | 0…0,004 | ancho de la banda de arriba (0 = sin ella) |
| `est_pestanas_inf` | 0…0,003 (0) | ancho de la línea de abajo |
| `est_pestanas_estilo` | −1…1 (0) | masculinas (−: banda fina y pareja, casi sin puntas) o femeninas (+: gruesa, cargada hacia la comisura, con punta interior y rabillo) |
| `est_pestanas_largo` | 0,3…2,5 (1) | largo de las puntas: rabillo, punta interior y púas |
| `est_pestanas_mechones` | 0…9 (0) | púas por ojo en la esquina exterior de abajo; arriba, la mitad |
| `est_rabillo` | 0…1 | alarga y levanta el rabillo |

  Puntos de partida: masculinas `pestanas` .0014, `estilo` −1, `inf` .0004; neutras .0020, 0, `inf` .0006, `rabillo` .2; femeninas .0028, `estilo` 1, `inf` .0008, `mechones` 3, `rabillo` .7. Sonda: `scripts/pruebas/prueba_pestanas.py`.
  La pestaña **no lleva Subsurf**: su sección es un triángulo plano y la subdivisión la encoge hasta dejarla en un hilo. Con banda ancha conviene `est_pliegue = 0`: el pliegue queda debajo y asoma como una segunda línea.
- **Oreja por partes**: hélix, antihélix con sus dos ramas, raíz del hélix, concha, trago, antitrago y lóbulo. Controles nuevos:

| Propiedad | Rango | Qué hace |
|---|---|---|
| `est_oreja_helix` | 0…1,6 (1) | grosor del reborde enrollado |
| `est_oreja_lobulo` | −1…1,5 (0,5) | lóbulo grande y colgante (+) o pequeño y pegado (−) |
| `est_oreja_punta` | 0…1 (0) | oreja en punta, hacia arriba y atrás |
| `est_oreja_giro` | −15…30° (8) | inclinación hacia atrás |
| `est_oreja_altura` | ±0,02 m (0) | sube o baja la oreja |

  `est_oreja_detalle` sigue mandando sobre el relieve interior (0 = pabellón liso con su reborde). La malla es radial (un polo en el conducto, 9 anillos y 24 radios): cada parte es una banda de anillos o un sector de radios, así que en el mapa de parches los colores (`MAT_EST_Oreja<Helix|Antihelix|Concha|Trago|Lobulo>`) tienen el borde limpio.
- **Volúmenes de ojo y labios** (como en `_ref/sistema_volumenes.png`: cada rasgo es una masa limpia con su color).
  - Párpado: `est_parpado_grosor` (0,0002…0,003; 0,0004) lo lleva de lámina fina a aro grueso con canto. En el mapa de parches nunca baja de 1,8 mm y lleva color propio (`MAT_EST_ParpadoAro`). La pestaña se apoya encima, sea cual sea el grosor.
  - Labios: el perfil tiene dos anillos más (hombro y bajada), así que cada labio es una masa redonda y no una arista. `est_labio_volumen_sup` y `est_labio_volumen_inf` (0,2…2,5; 1) regulan cuánto sale cada uno. En el mapa de parches el de abajo lleva su color (`MAT_EST_LabioAbajo`).
- **La pestaña es mate** (rugosidad 1, sin brillo; lo pone `_retocar_piezas`): con brillo, el lomo de la banda se lee como una goma gris con dos filos. Valores de `est_pestanas` heredados de cuando la pestaña era un tubo (eran radios) hay que revisarlos: como banda, 0,0026 con estilo −1 da una línea masculina firme y 0,0030 con estilo 1 y `pestanas_inf` 0,0008, una femenina; las púas (`pestanas_mechones`) en un ojo grande se leen como espinas.
- **Aros en las orejas: `colgar_aros(o, radio, hilo)`** devuelve la malla de dos aros colgados del punto más bajo de cada oreja, en el espacio de la cabeza. Mide contra la piel, el pelo y el cuello: prueba el aro a plomo y, si toca algo, lo inclina hacia fuera de 4° en 4° (hasta 40°) y prueba cuatro giros; devuelve también la inclinación y los puntos que siguen tocando. El guion del personaje crea el objeto (hijo de la cabeza, `bloqueado = 1`) y su material. No coloques un aro a ojo: al cambiar la oreja o el pelo acaba atravesando un mechón.
- Límites vistos: con `oreja_lobulo = −1` el lóbulo acaba en gancho; en `sorpresa` y `triste` asoman trazos finos del contorno junto al ojo.

### Jaula densa

`densificar(o)` subdivide una vez la jaula (Catmull-Clark, 194 → 770 vértices, 768 quads) conservando todas las claves, y el suavizado de la cabeza baja de 2 niveles a 1: **la superficie final es la misma**. Lo que cambia es que los campos de forma, de piel y de parche se calculan sobre cuatro veces más puntos. Se ejecuta sola dentro de `tapas_quads`, así que una cabeza traída de BASE-ESTILIZADA se densifica al regenerarla (propiedad `est_densa` de la malla). No se puede deshacer en el sitio.

- Con `est_planos = 1` las facetas son las de la jaula densa, más pequeñas y redondeadas que las de la base.
- Los puntos de referencia (`est_punto`) pasan al vértice nuevo más cercano; las piezas se desplazan menos de 1 mm.
- Los gobiernos de las claves animables se pierden al densificar y `construir` los repone: no llames a `densificar` suelto sobre una cabeza montada.

Cambios habituales: una clave de piel nueva es un campo `_p_<nombre>(p)` más su entrada en `PIEL` (campo, control, mínimo, máximo, puntos del remapeo); una pieza nueva que deba acompañar a la piel se añade a `SIGUEN`.

Reglas y límites medidos (2026-12-13):

- Las mejillas se frenan al llegar al borde inferior del ojo (`_bajo_ojo`). Sin ese freno, `alegre 2` + `mofletes 1` tapaba el ojo en una cabeza de ojos pequeños (iris a la vista 16 %); con el freno y la jaula densa queda en el 51 % (54 % sin mofletes), pero la comisura de la boca se hunde hasta 4,8 mm en la mejilla (2,1 mm con `alegre 2` solo). Es la combinación más floja: úsala con medida.
- De frente la silueta sigue cambiando poco con las expresiones (0,1–0,6 %); lo que sí la cambia son `mofletes` (1,7–2,2 %) y `estirar`. Con melena que tapa las mejillas, nada.
- Una cabeza cuesta unos 9 ms por fotograma en la prueba (85 000 caras evaluadas, peinado de melena).
- Siguen pendientes los límites de la base: nariz en prisma, bigote y perilla de elipsoides, ojo sin cuenca modelada.

