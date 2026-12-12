# Página three.js de una cabeza estilizada

> **Cuándo usar esta guía:** exportar una cabeza de BASE-ESTILIZADA a una página three.js suelta (GLB y visor dentro de un HTML) con sus expresiones, gestos y pruebas de animación; cambiar el visor; capturar la página sin ventana para comprobarla. Úsala cuando el usuario pida ver un personaje en el navegador, en web o en three.js, o llevarlo a otro motor.

## Generar

```
blender -b <archivo.blend> -P scripts/web/exportar_web.py -- <objeto> [título] [nombre_de_salida]
```

```
blender -b BASE-ESTILIZADA.blend -P scripts/web/exportar_web.py -- REP_Priya Priya
blender -b _salidas/personajes/variante_referencia/variante_referencia.blend -P scripts/web/exportar_web.py -- VAR_Referencia "Variante de referencia" variante_referencia
```

→ `_salidas/web/<nombre>/<nombre>.html` (se abre con doble clic, 7–13 MB) y `<nombre>.glb`. `<objeto>` es una cabeza con `est_base` y montaje; si no existe, el guion lista las que hay. No guarda el `.blend`. No hace falta Node.

## Cómo funciona

- El exportador glTF **no aplica modificadores en mallas con claves de forma**. Por eso `exportar_web.py` evalúa cada malla y hornea cada clave animable a 1 sobre la malla evaluada. De la cabeza solo viajan `mandibula_abre` y `mandibula_sorpresa`; su forma va horneada.
- `plantilla.html` tiene las marcas `__TITULO__`, `__OBJETO__`, `__GLB__` (base64) y `__JS__`.
- `main.js` es el visor: carga el GLB, reproduce los drivers de Blender en JavaScript y trae las pruebas de animación (bote, sobresalto, giro, cabeceo, habla). Lee el nombre de la cabeza de `window.PERSONAJE`.
- `visor.min.js` es `main.js` compilado con three.js dentro. **Está en el repositorio**: tras cambiar `main.js` hay que recompilar y subir los dos.
  ```
  cd scripts/web && npm install && npm run build
  ```

## Reglas que el visor añade a lo exportado

Quien lleve la cabeza a otro motor tiene que reproducirlas, porque no están en el GLB:

- Parpadeo en tres tramos (claves `parpadeo_a_`, `parpadeo_b_`, `parpadeo_`).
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

- `seq=<bote|sobresalto|giro|cabeceo|habla|todo>&t=<segundos>` congela un instante; `cam=tres|frente|perfil|atras|abajo`; `ui=0` quita el panel.
- Primer plano de una pose: `t=0&ui=0&pose=<json>&ojo=x,y,z&mira=x,y,z&fov=n`.
- `prueba=1` ejecuta las sondas.

Captura con Chrome sin ventana:

```
chrome --headless=new --window-size=1100,700 --virtual-time-budget=6000 --screenshot=<salida.png> "file:///<ruta>/<nombre>.html#seq=habla&t=1.2&cam=tres"
```

En WSL el Chromium propio no arranca: usa el `chrome.exe` de Windows. En un bucle `while read`, añade `</dev/null` a la llamada o el bucle se corta tras la primera. Las capturas de comprobación van a `_salidas/web/<nombre>/<nombre>__<contenido>.png` o a una carpeta de `_salidas/pruebas/`.

## Límites conocidos

- 60 000–170 000 triángulos y 19–20 llamadas de dibujo por cabeza: es una prueba, no un modelo optimizado para producción.
- El interior de la boca no es una cavidad; el pelo hacia delante entra algo en el cuello.
