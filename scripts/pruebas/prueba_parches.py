# Prueba del mapa anatómico de parches de BASE-ESTILIZADA-REFINADA: el mapa sin pelo desde tres vistas y, por cada parche,
# cuánto mueve la superficie su deslizador P_<parche>_volumen (medido en mm sobre la malla suavizada) con el deslizador en su mínimo (-1) y en su máximo (+2).
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/pruebas/prueba_parches.py [-- <carpeta de salida>]
#   ->  _salidas/pruebas/<fecha>_parches/   mapa.png, deslizadores.png. No guarda la base. Las medidas salen con el prefijo PAR.
import bpy, math, os, sys
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rutas as RU
import utilidades as PR
D = bpy.data; sc = bpy.context.scene; cam = D.objects['CAM_orto']; dest = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else RU.prueba('parches')
E = {}
exec(compile(D.texts['EST_reajustar.py'].as_string().replace("if __name__ == '__main__': reajustar_seleccion()", ''), 'EST_reajustar.py', 'exec'), E)
assert 'PIEZAS_ANAT' in E, 'este archivo no lleva el mapa de parches: abre BASE-ESTILIZADA-REFINADA.blend'
o = D.objects['EST_cabeza']; kb = o.data.shape_keys.key_blocks; raiz = E['raiz_de'](o)
PELO = ('_pelo', '_mechones', '_pelo_extra', '_cuero')
def visibles():
    F = [raiz] + list(raiz.children_recursive)
    for c in D.collections: c.hide_render = False
    for x in D.objects: x.hide_render = (x not in F and x is not cam) or x.name.endswith(PELO)
def foto(nombre, grados, ancho, res, dz=.085):
    an = math.radians(grados); c = Vector((0, -.05, dz)); cam.location = c + Vector((math.sin(an) * 3, -math.cos(an) * 3, 0)); cam.rotation_euler = Euler((math.pi / 2, 0, an)); cam.data.ortho_scale = ancho
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = RU.tmp(nombre); bpy.ops.render.render(write_still=True); return sc.render.filepath
def evaluada():
    o.update_tag(); o.data.update_tag(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); return [v.co.copy() for v in o.evaluated_get(dg).data.vertices]
visibles(); PR.hoja([foto('par_mapa_%d.png' % g, g, .26, (700, 700)) for g in (0, -40, -90)], 3, os.path.join(dest, 'mapa.png'))
E0 = evaluada(); hojas = []
for nombre in E['PIEZAS_ANAT']:
    k = kb['P_%s_volumen' % nombre]; ka = kb['P_%s_altura' % nombre]; k.value = 1; E1 = evaluada(); k.value = 0; ka.value = 1; E2 = evaluada(); ka.value = 0
    d = [(b - a).length for a, b in zip(E0, E1)]; d2 = [(b - a).length for a, b in zip(E0, E2)]
    print('PAR %-10s volumen: mueve hasta %.1f mm por unidad, %d %% de la superficie más de 0,5 mm · altura: hasta %.1f mm' % (nombre, 1000 * max(d), 100 * sum(1 for x in d if x > .0005) / len(d), 1000 * max(d2)))
    for v in (k.slider_min, k.slider_max):
        k.value = v; E['construir'](o); visibles(); hojas.append(foto('par_des_%s_%d.png' % (nombre, int(v)), -40, .26, (360, 360)))
    k.value = 0
E['construir'](o); PR.hoja(hojas, 8, os.path.join(dest, 'deslizadores.png'))
print('PAR fin', dest, '· orden de la hoja (cada parche en su mínimo y en su máximo):', ', '.join(E['PIEZAS_ANAT']))
