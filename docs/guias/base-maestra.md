# BASE-MAESTRA (base realista para esculpir)

> **Cuándo usar esta guía:** trabajar con BASE-MAESTRA.blend, la base realista para esculpir rostros (cabeza de planos de Blender Studio con Multires, deslizadores de proporción y zonas). Úsala para regenerarla, añadir o cambiar deslizadores y zonas, generar el catálogo de tipos o entender por qué un rostro sale deformado.

El usuario la quiere como **punto de partida para esculpir él**: proporciones por deslizadores, el trabajo artístico a mano. No entregues rostros «terminados» generados por código salvo que lo pida.

## Qué contiene

- `BASE_cabeza`: «Head - Planar» de las Human Base Meshes de Blender Studio (CC0). 318 vértices, todo quads, Multires de 5 niveles (la anatomía de planos —párpados, labios, fosas— vive en el desplazamiento del Multires). Mentón en z = 0, frente en −Y, ojo en z ≈ 0,107. No tiene cuello propio.
- `BASE_busto`: cuello + hombros paramétrico, objeto aparte que entra en la cabeza. Claves `cuello_grueso`, `cuello_largo`, `hombros_anchos`.
- `REF_proceso`: imagen de referencia al lado (solo si existe `_ref/proceso_busto.png`).
- Colección `COL_BASE-MAESTRA`. Material `MAT_Zonas` con `texturas/zonas_cabeza.png`.

## Deslizadores de `BASE_cabeza` (63 claves de forma, rango −2…2)

| Grupo | Claves |
|---|---|
| Proporción (23) | `craneo_ancho` `craneo_alto` `frente_inclinada` `ceja_marcada` `cara_larga` `cara_ancha` `pomulos` `mejillas` `mandibula_ancha` `menton_ancho` `menton_largo` `menton_proyectado` `nariz_ancha` `nariz_larga` `nariz_proyectada` `nariz_respingona` `puente_alto` `ojos_grandes` `ojos_separados` `ojos_rasgados` `labios_gruesos` `boca_ancha` `orejas_grandes` |
| Compuestos | `femenino` (mezcla de varias), `suave` (alisa la cara) |
| Gestos globales | `G_triangulo` `G_inclinar` `G_alargar` `G_perfil_convexo` `G_cara_plana` |
| Por zona (11 × 3) | `Z_<zona>_volumen` / `_tamano` / `_altura`, con zona = `frente` `sien` `ceja` `ojo` `nariz` `pomulo` `mejilla` `boca` `menton` `mandibula` `oreja` |

Los deslizadores **se suman**. Para rostros creíbles: ±0,2 a ±0,6, y `femenino` / `suave` ≤ 1. Con muchos a ±1 o más el rostro sale alienígena mientras el Multires esté puesto.

## Cómo está hecho (`scripts/base_maestra.py`)

- `MORFOS`: cada deslizador es una lista de **campos de deformación por coordenadas** (`utilidades.campo`: centro `c`, radios `r`, meseta `pl`, `par` simétrico, traslación `t`, escala `s`, giros `inc` / `rz`). Como dependen de la posición y no de la topología, valen para cualquier malla en el mismo marco; BASE-ESTILIZADA-REFINADA los reutiliza.
- `zona_de(s, y, z)` clasifica cada cara por la posición de su centro; `zonas()` crea face sets y las claves `Z_*`; `textura_zonas()` pinta el mapa UV.
- `TIPOS`: los 5 tipos de la lámina de la base.
- Nuevo deslizador: añadir una entrada a `MORFOS` y regenerar. Las coordenadas se miden sobre la malla (ojo en `OJO`, boca en `BOCA`), no se inventan.

## Regenerar

```
blender -b _base/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend -P scripts/base_maestra.py
```

Escribe `BASE-MAESTRA.blend`, `texturas/zonas_cabeza.png` y `_salidas/bases/BASE-MAESTRA/BASE-MAESTRA__lamina-tipos.png`. Debe terminar con `OK BASE-MAESTRA 318 verts ['MULTIRES'] [(5, 5, 5)]`. Necesita el paquete en `_base/` (descarga en el README).

La base está **aprobada por el usuario**: no la regeneres por rutina, solo cuando cambie su guion, y enseña la lámina antes y después. BASE-ESTILIZADA-REFINADA importa `MORFOS` y `FEMENINO` de este guion: si los cambias, regenera también la estilizada y revisa su reparto.

## Catálogo de tipos

```
blender -b BASE-MAESTRA.blend -P scripts/generar_tipos.py
```

→ `_salidas/tipos/TIPOS-MAESTRA.blend` (12 cabezas con deslizadores vivos, ~53 MB) y `TIPOS-MAESTRA__lamina.png`. Los tipos están en la tabla `TIPOS` de `generar_tipos.py`: (nombre, grosor de cuello, valores).

## De la base a un rostro

Ver la guía [`personajes`](personajes.md). Resumen: fijar deslizadores (por guion o a mano) → opcionalmente `esculpir_suave.py` para redondear → esculpir a mano.

Para un resultado **cartoon** no fuerces esta base: quitar el Multires deja un maniquí liso, pero para eso existe BASE-ESTILIZADA.

## Límites conocidos

- No hay base femenina propia: los rostros femeninos salen de la cabeza masculina con `femenino`.
- Cabeza y busto son objetos separados; se unen (Ctrl+J + remallado) al esculpir.
- El archivo guarda dos rutas relativas: `//texturas/zonas_cabeza.png` y `//_ref/proceso_busto.png`. No renombres esas carpetas sin regenerar.
