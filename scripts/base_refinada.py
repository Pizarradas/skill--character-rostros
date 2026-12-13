# BASE-ESTILIZADA-REFINADA, la base estilizada del proyecto: jaula, piezas, ejemplos, reparto y peinados de base_estilizada.py con la capa de
# refinado de refinado.py: piel que se deforma con las expresiones, estirar y encoger integrado, mofletes y siete deslizadores de forma más.
# Uso (desde la raíz del proyecto):  blender -b --factory-startup -P scripts/base_refinada.py
# Con `-- ensayo` al final no toca la base: escribe _salidas/tmp/ENSAYO-REFINADA.blend y sus vistas (úsalo si la base está abierta en Blender).
# Escribe BASE-ESTILIZADA-REFINADA.blend y sus vistas en _salidas/bases/BASE-ESTILIZADA-REFINADA/; no toca ningún otro archivo.
import bpy, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import base_estilizada as BE

FIN = "if __name__ == '__main__': reajustar_seleccion()"
REFINADO = open(os.path.join(AQUI, 'refinado.py'), encoding='utf-8').read()
assert BE.FUENTE.rstrip().endswith(FIN), 'estilizado.py ya no acaba en la línea esperada'
exec(compile(REFINADO, 'refinado.py', 'exec'), BE.E)                # la capa de refinado se instala sobre las funciones de estilizado.py
BE.FUENTE = BE.FUENTE.rstrip()[:-len(FIN)] + '\n' + REFINADO         # el texto EST_reajustar.py de dentro lleva los dos guiones seguidos
ENSAYO = 'ensayo' in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else False
if ENSAYO:      # ensayo: no toca la base de la raíz (por ejemplo, porque está abierta en Blender); archivo y vistas van a _salidas/tmp/
    _R = BE.PR.R; _R.base_blend = lambda sujeto: _R.tmp('ENSAYO-REFINADA.blend'); _R.base = lambda sujeto, contenido, ext='png': _R.tmp(_R.nombre('ENSAYO-REFINADA', contenido, ext))

if __name__ == '__main__':
    BE.main()
    D = bpy.data; cab = D.objects['EST_cabeza']; kb = cab.data.shape_keys.key_blocks; cabezas = [o for o in D.objects if o.get('est_base')]
    faltan = [k for k in list(BE.E['PIEL']) + [k for k in BE.E['FORMAS']] if k not in kb]
    sin_estirar = [o.name for o in cabezas if not (o.parent and o.parent.animation_data and len(o.parent.animation_data.drivers) == 3)]
    assert not faltan and not sin_estirar, 'refinado incompleto: %s %s' % (faltan, sin_estirar)
    print('OK BASE-ESTILIZADA-REFINADA', len(cab.data.vertices), 'vertices', len(kb), 'claves (%d de piel)' % len(BE.E['PIEL']), len(cabezas), 'cabezas con estirar', len(D.objects), 'objetos')
