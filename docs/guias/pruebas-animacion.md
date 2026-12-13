# Pruebas de animación

> **Cuándo usar esta guía:** probar y medir la animación de las cabezas de BASE-ESTILIZADA-REFINADA con los 12 principios de la animación como criterio, usando sondas de geometría (piezas que atraviesan la piel, iris contra párpado, boca contra mentón, silueta) y hojas de fotogramas. Úsala antes y después de cambiar expresiones, gestos, párpados, boca, mandíbula, cuello, pelo o montaje.

El usuario juzga la animación con **los 12 principios** (estirar y encoger, anticipación, puesta en escena, acción directa y pose a pose, acción continuada y solapada, aceleración y frenado, arcos, acción secundaria, tiempos, exageración, dibujo sólido, atractivo). Una prueba vale si mide algo y enseña fotogramas; «se ve bien» no es un resultado.

## Guiones

```
blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/pruebas/prueba_refinada.py
blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/pruebas/mejora_comprobacion.py
```

| Guion | Qué hace | Salida en `_salidas/pruebas/<fecha>_<tema>/` |
|---|---|---|
| `prueba_refinada.py` (`-- sin-video` omite el vídeo) | Cuatro variantes nuevas hechas solo con deslizadores, sondas con la capa de refinado apagada y encendida, y los 12 principios animados sobre una variante con los controles de la base | `variantes.png`, `expresiones.png`, `principios.png` (una fila por principio), `principios.mp4`, `PRUEBA-REFINADA.blend`; medidas con el prefijo `REF` |
| `prueba_parches.py` | El mapa anatómico de parches sin pelo desde tres vistas y cada deslizador `P_<parche>_volumen` en su mínimo y su máximo | `mapa.png`, `deslizadores.png`; medidas con el prefijo `PAR` |
| `prueba_pestanas.py` | Pestañas masculinas, neutras y femeninas, arriba y abajo, con el ojo abierto, entornado, cerrado, sonriendo y de perfil; comprueba que el número de vértices no cambia con la pose | `pestanas.png` |
| `mejora_comprobacion.py` | Mandíbula, cuello con punto de giro y pelo sobre varias cabezas | `mandibula_<cabeza>.jpg`, `cuello_<cabeza>.jpg`, `pelo_<cabeza>.jpg`, `cuero.jpg` |

No guardan la base. Los renders intermedios van a `_salidas/tmp/`. Con `-- <carpeta>` se elige otra carpeta de salida. Las medidas salen por consola: guárdalas en un `.txt` junto a las hojas si hay que comparar después.

Son sondas escritas para un estado concreto de la base: si cambian nombres de piezas, claves o el montaje, hay que ponerlas al día antes de fiarse de sus números.

## Qué se mide

- **Piezas contra la piel:** distancia con signo de cada pieza a la cabeza (`BVHTree`, `firmado`); positivo flota, negativo atraviesa.
- **Iris contra párpado** en parpadeo a medias y miradas diagonales; **porcentaje de iris visible** en enfado y tristeza.
- **Boca contra mentón** en sorpresa y con mandíbula abierta.
- **Silueta:** porcentaje de píxeles que cambian respecto a la pose neutra, de frente y de perfil. Si una expresión no cambia la silueta, no se lee de lejos.
- **Cuello:** cuánto asoma la tapa por la nuca al cabecear y ladear.
- **Pelo:** porcentaje de coronilla al aire con arrastre; vértices dentro de la piel.
- **Rendimiento:** milisegundos por fotograma evaluado.

## Cómo probar un cambio

1. Ejecutar la sonda **antes** del cambio y guardar los números.
2. Hacer el cambio en `scripts/estilizado.py`, regenerar la base.
3. Ejecutar la sonda **después**, en otra carpeta (`-- <carpeta>` o cambiando el tema), y comparar.
4. Mirar las hojas de cerca y de perfil. Dar al usuario los números de antes y después, y lo que sigue fallando.

Para ver el movimiento de verdad, la página three.js (guía [`web-threejs`](web-threejs.md)) trae las mismas pruebas animadas.

Una prueba nueva es un guion en `scripts/pruebas/` que pide su carpeta con `rutas.prueba('<tema>')` (tema en minúsculas-con-guiones; la fecha la pone `rutas`).

## Referencias medidas (2026-12-12)

- Mandíbula: el mentón baja 14–15 mm; la silueta cambia 0,6–2,8 %.
- Parpadeo en tres tramos: el iris ya no atraviesa el párpado a medias (antes 1,5 mm).
- Enfado 2 deja el iris al 60 % visible; tristeza 2, al 58 %.
- Habla suavizada, cambio de velocidad entre fotogramas: mandíbula 1,55 · cabeceo 11,0 · ladeo 2,0.
- Una cabeza: 0,6–0,9 ms por fotograma (11 objetos, ~49 000 caras evaluadas).

## Pendiente conocido

Ceja que flota con sorpresa 2 + cejas +1; mancha en el interior de la boca con alegre + boca ladeada; arrugas que no siguen a la mandíbula; mechones que atraviesan oreja y cuello; plano bajo la mandíbula visto desde abajo; las expresiones de la cara no cambian la silueta de frente.
