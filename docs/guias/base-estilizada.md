# BASE-ESTILIZADA

> **Cuándo usar esta guía:** trabajar con BASE-ESTILIZADA.blend, la base de personajes estilizados o cartoon (cabeza lisa de 194 vértices más piezas regenerables, expresiones animables, peinados y montaje). Úsala para regenerarla, cambiar piezas (ojos, párpados, cejas, boca, nariz, orejas, pelo, cuello), añadir propiedades est_*, gestos expr_*, peinados o deslizadores de forma, y para diagnosticar piezas que flotan, atraviesan o salen dentadas.

## Dos archivos, un guion

- `scripts/base_estilizada.py` — **generador**. Dibuja la jaula de la cabeza (`jaula()`, tablas `ANILLOS` y `CONTORNO`, calcada sobre la referencia del usuario), crea los deslizadores, y construye `EST_cabeza`, los ejemplos (`EJEMPLOS`), el reparto (`REPARTO`) y el catálogo de peinados. Guarda el `.blend` y sus vistas.
- `scripts/estilizado.py` — **piezas y comportamiento**: `construir(o)`, `montar(o)`, tablas `PROPS`, `EXPR`, `EXAG`, `GESTOS`, `FORMAS`, `PIEZAS`, `NARIZ`, `PEINADOS`. El generador lo lee y además lo mete en el `.blend` como texto **`EST_reajustar.py`**: es lo que el usuario ejecuta dentro de Blender.

Edita siempre `scripts/estilizado.py` y regenera. Nunca edites el texto embebido: se pierde.

## Regenerar

```
blender -b --factory-startup -P scripts/base_estilizada.py
```

Tarda unos 12 s. Debe terminar con `OK BASE-ESTILIZADA 194 vertices 192 caras 192 quads aristas abiertas 0 65 claves 342 objetos`. Escribe `BASE-ESTILIZADA.blend` y 14 vistas en `_salidas/bases/BASE-ESTILIZADA/` (`__frente`, `__tres-cuartos`, `__perfil`, `__sin-pelo`, `__ojos`, `__boca`, `__detalle`, `__fila`, `__peinados-*`, `__reparto-*`). Mira `__ojos`, `__boca`, `__detalle` y un perfil antes de dar un cambio por bueno.

**Antes de regenerar, pregunta si el usuario tiene el archivo abierto.** Si después guarda su sesión (Ctrl+S), la versión antigua pisa la nueva: una cabeza de 178 vértices en vez de 194 es la señal. Si cambia la jaula, una sesión abierta no se puede actualizar en el sitio: tiene que recargar desde disco (Archivo → Revertir) y eso lo hace él.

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
- **Con ojos grandes**, comprueba que el pelo no entra en el ojo ni la ceja, y que la ceja no queda corta (`est_ceja_largo`).
- **La boca va por delante de la piel**: la cabeza no tiene agujero de boca. Interior, dientes y lengua son geometría apoyada en la superficie.
- **Nunca recorras `bpy.data.objects` mientras `construir()` crea y borra objetos**: cierra Blender. Reúne antes las cabezas en una lista (`reajustar_seleccion` ya lo hace).
- En una sesión abierta del usuario, regenera las cabezas **de una en una**, no todas en una sola llamada.

## Límites conocidos (sin resolver)

- Todas las narices parten del mismo prisma; `nariz_larga` muy negativa no baja de un palo estrecho.
- El afro es un casco liso (no hay textura de rizo); bigote y perilla son elipsoides.
- Sin cuenca, un ojo grande se lee como globo saliente con aro (haría falta hundir la cuenca en la jaula).
- Las expresiones no deforman la piel: de frente la silueta no cambia (solo mandíbula y sorpresa).
- Mechones que entran en cuello y oreja al inclinar; cuellos gruesos cuya bóveda abulta en la nuca al cabecear 25°.
- La edad solo se expresa con líneas (`est_arrugas`), canas y proporciones.
