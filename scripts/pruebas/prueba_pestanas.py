# Sonda de las pestañas de BASE-ESTILIZADA-REFINADA: la misma cabeza con tres ajustes (masculinas, neutras, femeninas), arriba y abajo,
# con el ojo abierto, entornado, cerrado y de perfil. Comprueba que el número de vértices no cambia con la pose.
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/pruebas/prueba_pestanas.py
#   ->  _salidas/pruebas/<fecha>_pestanas/pestanas.png   (no guarda el .blend)
import bpy, os, sys, math
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rutas as R, utilidades as PR
D = bpy.data; sc = bpy.context.scene; cam = D.objects['CAM_orto']; o = D.objects['EST_cabeza']; N = o.name; DIR = R.prueba('pestanas')
E = {}; exec(compile(D.texts['EST_reajustar.py'].as_string().replace("if __name__ == '__main__': reajustar_seleccion()", ''), 'EST_reajustar.py', 'exec'), E)
AJUSTES = [('masculinas', dict(pestanas=.0014, pestanas_estilo=-1., pestanas_inf=.0004, pestanas_mechones=0, rabillo=0., pestanas_largo=1.)),
           ('neutras', dict(pestanas=.0020, pestanas_estilo=0., pestanas_inf=.0006, pestanas_mechones=0, rabillo=.2, pestanas_largo=1.)),
           ('femeninas', dict(pestanas=.0028, pestanas_estilo=1., pestanas_inf=.0008, pestanas_mechones=3, rabillo=.7, pestanas_largo=1.))]
POSES = [(dict(), -12), (dict(), -45), (dict(parpadeo=.6), -12), (dict(parpadeo=1), -12), (dict(alegre=2), -12), (dict(), -80)]
def foto(ruta, centro, ancho, grados, res=(420, 420)):
    an = math.radians(grados); c = Vector(centro)
    cam.location = c + Vector((math.sin(an) * 3, -math.cos(an) * 3, 0)); cam.rotation_euler = Euler((math.pi / 2, 0, an)); cam.data.ortho_scale = ancho
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = ruta; bpy.ops.render.render(write_still=True); return ruta
def pon(**kw):
    for k in [k for k in o.keys() if k.startswith('expr_')]: o[k] = float(kw.get(k[5:], 0))
    for x in D.objects: x.update_tag()
    bpy.context.view_layer.update()
o['est_piezas'] = 0; o['est_pelo'] = 0; hs = []; i = 0
def solo():      # en la escena están también los ejemplos y el reparto: solo se fotografía la cabeza de la prueba
    for x in D.objects: x.hide_render = not (x is o or x.name.startswith(N + '_') or x.type in ('CAMERA', 'LIGHT'))
for nombre, kw in AJUSTES:
    for k, v in kw.items(): o['est_' + k] = v
    E['construir'](o); solo(); bpy.context.view_layer.update(); oj = D.objects[N + '_ojos']; M = oj.matrix_world
    P = [M @ v.co for v in oj.data.vertices if v.co.x > 0]
    c = sum(P, Vector()) / len(P); ps = D.objects[N + '_pestanas']; kb = ps.data.shape_keys.key_blocks
    print('PES %-10s %d vértices, %d caras, %d claves (parpadeo, guiños y gestos)' % (nombre, len(ps.data.vertices), len(ps.data.polygons), len(kb) - 1))
    for pose, gr in POSES: pon(**pose); hs.append(foto(os.path.join(DIR, 'p_%d.png' % i), c, .062, gr)); i += 1
pon(); PR.hoja(hs, len(POSES), os.path.join(DIR, 'pestanas.png'))
for h in hs: os.remove(h)
