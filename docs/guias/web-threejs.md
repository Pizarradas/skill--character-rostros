# Página three.js de una cabeza estilizada

> **Cuándo usar esta guía:** exportar una cabeza de BASE-ESTILIZADA-REFINADA a una página three.js suelta (GLB y visor dentro de un HTML) con sus expresiones, gestos y pruebas de animación; cambiar el visor; capturar la página sin ventana para comprobarla. Úsala cuando el usuario pida ver un personaje en el navegador, en web o en three.js, o llevarlo a otro motor.

## Generar

```
blender -b <archivo.blend> -P scripts/web/exportar_web.py -- <objeto> [título] [nombre_de_salida]
```

```
blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/web/exportar_web.py -- REP_Priya Priya
blender -b _salidas/personajes/variante_referencia/variante_referencia.blend -P scripts/web/exportar_web.py -- VAR_Referencia "Variante de referencia" variante_referencia
```

→ `_salidas/web/<nombre>/<nombre>.html` (se abre con doble clic, 7–13 MB), `<nombre>.glb`, la captura `<nombre>__web-frente.png` y el índice `_salidas/web/PERSONAJES.html`, con una ficha por personaje. `<objeto>` es una cabeza con `est_base` y montaje; si no existe, el guion lista las que hay. No guarda el `.blend`. No hace falta Node.

## Cómo funciona

- El exportador glTF **no aplica modificadores en mallas con claves de forma**. Por eso `exportar_web.py` evalúa cada malla y hornea cada clave animable a 1 sobre la malla evaluada. De la cabeza solo viajan `mandibula_abre`, `mandibula_sorpresa` y las claves de piel (`piel_*`); su forma va horneada.
- `pagina.py` monta las páginas y no necesita Blender ni Node. Rellena `plantilla.html` (marcas `__TITULO__`, `__OBJETO__`, `__CARAS__`, `__GLB__` en base64, `__JS__`, `__SYX__` y `__CSS__`) y `plantilla_indice.html`. Suelto rehace las páginas desde los GLB que ya existen, sin exportar de nuevo: `python scripts/web/pagina.py [personaje] [--capturas]`.
- `main.js` es el visor: carga el GLB, reproduce los drivers de Blender en JavaScript y trae las pruebas de animación (bote, sobresalto, giro, cabeceo, habla). Lee el nombre de la cabeza de `window.PERSONAJE`.
- `visor.min.js` es `main.js` compilado con three.js dentro; `syx.min.css` es el tema de SYX y `fuentes.min.css`, las fuentes de la identidad incrustadas. **Los tres están en el repositorio**: tras cambiar `main.js`, la versión de SYX o las fuentes hay que recompilar y subirlos.
  ```
  cd scripts/web && npm install && npm run build
  ```

## Diseño: SYX y la identidad «Arcilla»

Las páginas usan el sistema de diseño [SYX](https://pizarradas.github.io/syx/docs.html) (`syx-design-system`, tema `syx-sketch`). Antes de tocar el HTML o el CSS, lee `scripts/web/node_modules/syx-design-system/CONSUMING.md`: es el contrato de quien consume SYX.

- **El HTML solo usa clases de SYX que existen** (`org-app-shell`, `atom-btn`, `atom-switch`, `atom-title`, `atom-pill`, `mol-card`, `layout-stack`, `layout-grid`…). Un nombre que no está en el vocabulario no pinta nada y el navegador no avisa. Para consultar una pieza: `node -e "console.log(require('syx-design-system').getComponent({ name: 'btn' }))"` desde `scripts/web`.
- **El índice (`PERSONAJES.html`)** lleva una ficha por personaje: captura de frente en 4:3 (una en claro y otra en oscuro, `__web-frente` y `__web-frente-oscuro`, servidas con `<picture>` según el modo del sistema), nombre, objeto de Blender y una lista de datos: «Actualizado» (fecha y hora del GLB, es decir, de la última exportación, más «hace…» calculado al abrir la página), caras y peso del modelo. La cabecera dice la última exportación de todas. Rehacer solo las páginas con `pagina.py` no cambia esa fecha; exportar de nuevo, sí.
- **Lo que SYX no trae va en `rostros.css`** con el prefijo `rostros-` y dentro de `@layer syx.app`: la escena (`rostros-escena`), el botón de prueba (`rostros-prueba`), el deslizador (`rostros-deslizador`) y el marco de la ficha (`rostros-ficha`). Cada pieza nueva lleva encima su línea `/* syx-reuse: … */` con lo que se miró en SYX antes de crearla. Nunca se redefine una clase de SYX.
- **La identidad es solo tokens.** «Arcilla» (papel cálido, tinta casi negra, un acento de barro cocido, Bricolage Grotesque + Instrument Sans + DM Mono, radio suave) son tokens `--semantic-*` de SYX sobrescritos al principio de `rostros.css`, en claro y en oscuro. Cambiar la identidad es cambiar ese bloque, no el HTML. Criterios de [taste-skill](https://www.tasteskill.dev/): interfaz 90–95 % neutra, un solo acento, sin violeta, pesos 400 y 500, nada por debajo de 13 px.
- **Los colores de la escena salen de los tokens.** `main.js` pide `--rostros-escena-fondo` y `--rostros-escena-suelo` con `resolveColor` de SYX (three.js no entiende `oklch()`) y los vuelve a pedir al cambiar de modo.
- **Comprobar:** `cd scripts/web && npm run scan` no debe dar hallazgos altos ni medios. El único bajo admitido es `position` en crudo en el lienzo (CSS sin Sass, no hay mixins).

## Reglas que el visor añade a lo exportado

Quien lleve la cabeza a otro motor tiene que reproducirlas, porque no están en el GLB:

- Parpadeo en tres tramos (claves `parpadeo_a_`, `parpadeo_b_`, `parpadeo_`).
- Piel animable: las claves `piel_*` de la cabeza y de las piezas apoyadas en ella siguen a los controles como en la tabla `PIEL` de `refinado.py` (`piel_alegre`, `piel_enfado`, `piel_sorpresa` y `piel_triste` valen 0,6 con el control a 1 y 1 con el control a 2; `piel_mofletes` sigue al control «Mofletes»; las de guiño, ladeo y ceja, a los suyos). Sin ellas la cara se mueve pero la piel no.
- Expresiones de 0 a 2 con pose exagerada aparte (`<nombre>_max`).
- Gravedad del pelo: se suma a `pelo_x` / `pelo_y` según la inclinación de la cabeza.
- «Estirar cabeza» escala `_giro`, no la raíz (en la raíz, con la cabeza girada, da cizalla).
- Los materiales cuyo nombre contiene «Oro» se muestran metálicos.
- Los colores salen más claros que en el visor sólido de Blender porque los `diffuse_color` son lineales.

## Animación en el visor

- Poses clave a 24 fotogramas por segundo en `SEQS`; lo que no se nombra vuelve al reposo.
- Secuencias con `suave: true` usan `curva()` (Hermite, velocidad continua) y dos capas sin claves compartidas: `k` = boca por sílabas, `k2` = cabeza, cejas y gesto por frases, algo retrasada. Parar en cada clave cada 2–3 fotogramas es lo que daba saltos.
- El criterio del usuario para juzgar la animación son **los 12 principios** (guía [`pruebas-animacion`](pruebas-animacion.md)).

## Comprobar sin abrir el navegador

La página admite parámetros tras `#`:

- `seq=<bote|sobresalto|giro|cabeceo|habla|todo>&t=<segundos>` congela un instante; `cam=tres|frente|perfil|atras|abajo`; `ui=0` quita el panel y la cabecera; `tema=claro|oscuro` fija el modo (sin él, el del sistema).
- Primer plano de una pose: `t=0&ui=0&pose=<json>&ojo=x,y,z&mira=x,y,z&fov=n`.
- `prueba=1` ejecuta las sondas.

Captura con Chrome sin ventana:

```
chrome --headless=new --window-size=1100,700 --virtual-time-budget=6000 --screenshot=<salida.png> "file:///<ruta>/<nombre>.html#seq=habla&t=1.2&cam=tres"
```

En WSL el Chromium propio no arranca: usa el `chrome.exe` de Windows. En un bucle `while read`, añade `</dev/null` a la llamada o el bucle se corta tras la primera. Las capturas de comprobación van a `_salidas/web/<nombre>/<nombre>__<contenido>.png` o a una carpeta de `_salidas/pruebas/`.

## Publicar en GitHub Pages

```
python scripts/web/publicar.py            # prepara la rama gh-pages en local y enseña qué lleva; no sube nada
python scripts/web/publicar.py --subir    # la sube: esto es lo que publica la web
```

→ `https://pizarradas.github.io/skill--character-rostros/` (el índice; cada personaje en `<nombre>/<nombre>.html`).

- La web vive en la rama **`gh-pages`**, que no comparte historia con `main` y tiene siempre un solo commit: cada publicación la sustituye entera con un push forzado de esa rama y de ninguna otra. Así las páginas (10–60 MB cada una) no engordan la historia de `main` y `_salidas/` sigue sin subirse.
- El guion no cambia de rama ni toca la carpeta de trabajo. No hagas `git checkout gh-pages` ni commits a mano en ella: se pisan en la siguiente publicación.
- Van el índice (también como `index.html`) y, de cada personaje, la página, la captura y el GLB, más un `README.md`: quien descarga la rama se lleva los personajes. Cada ficha del índice tiene su botón «Descargar GLB».
- **Publicar es subir a un repositorio público: solo con `--subir` y solo cuando el usuario lo pida**, igual que cualquier push. Antes, comprueba que ningún personaje publicado sale de material de `_ref/` que no se pueda enseñar.
- GitHub avisa con archivos de más de 50 MB y rechaza los de 100 MB o más; el guion deja fuera los segundos y lo dice.
- Una sola vez, en GitHub: *Settings → Pages → Build and deployment → Deploy from a branch → `gh-pages` / `(root)`*.

## Límites conocidos

- 60 000–170 000 triángulos y 19–20 llamadas de dibujo por cabeza: es una prueba, no un modelo optimizado para producción.
- El interior de la boca no es una cavidad; el pelo hacia delante entra algo en el cuello.
