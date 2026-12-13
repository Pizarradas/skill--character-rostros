# Comprobación de mandíbula, cuello con punto de giro y pelo sobre cabezas del reparto (hojas jpg).
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/pruebas/mejora_comprobacion.py [-- <carpeta de salida>]
#   ->  _salidas/pruebas/<fecha>_comprobacion-mejoras/   (no guarda BASE-ESTILIZADA-REFINADA.blend)
import bpy, math, os, sys
import numpy as np
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rutas as RU      # «R» es, más abajo, la raíz del montaje de cada cabeza
D = bpy.data; sc = bpy.context.scene; cam = D.objects['CAM_orto']; dest = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else RU.prueba('comprobacion-mejoras')
CT = ('alegre', 'enfado', 'sorpresa', 'triste', 'parpadeo', 'guino_izq', 'guino_der', 'ceja_izq', 'ceja_der', 'boca_lado', 'mirada_x', 'mirada_z', 'mandibula', 'pelo_x', 'pelo_y')
def dgraph(): bpy.context.view_layer.update(); return bpy.context.evaluated_depsgraph_get()
def raiz_de(o): return o.parent.parent if o.parent else o
def pon(o, rot=(0, 0, 0), **kw):
    for e in CT: o['expr_' + e] = float(kw.get(e, 0))
    o.parent.rotation_euler = [math.radians(v) for v in rot]; o.update_tag(); o.data.update_tag()
    for c in raiz_de(o).children_recursive: c.update_tag()
    return dgraph()
def vw(ob, dg): m = ob.matrix_world; return [m @ v.co for v in ob.evaluated_get(dg).data.vertices]
def firmado(bvh, p):
    loc, nor, idx, d = bvh.find_nearest(p); return d if (p - loc).dot(nor) >= 0 else -d
def solo(F):
    for c in D.collections: c.hide_render = False
    for x in D.objects: x.hide_render = x not in F and x is not cam
def camara(c, grados, ancho, elev=0):
    an = math.radians(grados); el = math.radians(elev); cam.location = c + Vector((math.sin(an) * math.cos(el) * 3, -math.cos(an) * math.cos(el) * 3, math.sin(el) * 3)); cam.rotation_euler = Euler((math.pi / 2 - el, 0, an)); cam.data.ortho_scale = ancho
def render(nombre): sc.render.filepath = os.path.join(RU.tmp(), nombre); bpy.ops.render.render(write_still=True); return nombre
def alfa(nombre):
    im = D.images.load(os.path.join(RU.tmp(), nombre)); a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[:, :, 3] > .5; D.images.remove(im); return a
def hoja(nombres, cols, salida, W, H):
    filas = (len(nombres) + cols - 1) // cols; big = np.ones((H * filas, W * cols, 4), dtype=np.float32)
    for i, n in enumerate(nombres):
        im = D.images.load(os.path.join(RU.tmp(), n)); a = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4); r, c = divmod(i, cols)
        big[(filas - 1 - r) * H:(filas - r) * H, c * W:(c + 1) * W] = a; D.images.remove(im)
    im = D.images.new('hoja', W * cols, H * filas); im.pixels = big.ravel(); im.filepath_raw = os.path.join(dest, salida); im.file_format = 'JPEG'; im.save()
CAB = [o for o in D.objects if o.get('est_base') and o.name.startswith(('REP_', 'EJ_'))]
print('MEJ montaje', all(o.parent and o.parent.name == o.name + '_giro' and D.objects[o.name + '_cuello'].parent == raiz_de(o) for o in CAB), 'claves cabeza', [k.name for k in CAB[0].data.shape_keys.key_blocks][-3:])
# --- sondas: boca contra mentón y piel con la mandíbula, cuello al girar, silueta
peor = {}
def anota(k, v, q, mayor=True):
    if k not in peor or (v > peor[k][0] if mayor else v < peor[k][0]): peor[k] = (v, q)
for o in CAB:
    N = o.name
    for pose, kw in (('mandibula 1', dict(mandibula=1)), ('sorpresa 1', dict(sorpresa=1)), ('sorpresa 2', dict(sorpresa=2)), ('sorpresa 2 + mandibula 1', dict(sorpresa=2, mandibula=1)), ('alegre 2 + mandibula .6', dict(alegre=2, mandibula=.6))):
        dg = pon(o, **kw); q = (N, pose); piel = BVHTree.FromObject(o, dg); hv = [v.co.copy() for v in o.evaluated_get(dg).data.vertices]; zc = min(v.z for v in hv if abs(v.x) < .01 and v.y < -.08)
        bv = [v.co.copy() for v in D.objects[N + '_boca'].evaluated_get(dg).data.vertices]; d = [firmado(piel, p) for p in bv]
        anota('boca: parte mas hundida bajo la piel (mm)', -1000 * min(d), q); anota('boca: separacion maxima de la piel (mm)', 1000 * max(d), q); anota('boca: margen hasta el borde del menton (mm)', 1000 * (min(p.z for p in bv) - zc), q, False)
        if pose == 'mandibula 1': anota('menton: bajada minima con mandibula 1 (mm)', 0, q)
    dg = pon(o); z0 = min(v.co.z for v in o.evaluated_get(dg).data.vertices if abs(v.co.x) < .01 and v.co.y < -.08); dg = pon(o, mandibula=1)
    z1 = min(v.co.z for v in o.evaluated_get(dg).data.vertices if abs(v.co.x) < .01 and v.co.y < -.08); anota('menton: bajada con mandibula 1, la menor (mm)', 1000 * (z0 - z1), (N, ''), False); anota('menton: bajada con mandibula 1, la mayor (mm)', 1000 * (z0 - z1), (N, ''))
    cu = D.objects[N + '_cuello']
    for nm, rot in (('cabeceo +25', (25, 0, 0)), ('cabeceo -25', (-25, 0, 0)), ('giro 50', (0, 0, 50)), ('ladeo 20', (0, 20, 0))):
        dg = pon(o, rot); piel = BVHTree.FromObject(o, dg); mi = o.matrix_world.inverted(); cv = vw(cu, dg); zt = max(p.z for p in cv)
        tapa = [mi @ p for p in cv if p.z > zt - .012]; anota('cuello: la boveda asoma al girar (mm)', 1000 * max(0, max(firmado(piel, p) for p in tapa)), (N, nm))
    pon(o)
for k, (v, q) in peor.items(): print('MEJ sonda %-48s %7.2f  en %s · %s' % (k, v, q[0], q[1]))
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 400
for N in ('REP_Mateo', 'REP_Omar'):
    o = D.objects[N]; solo({raiz_de(o)} | set(raiz_de(o).children_recursive)); c = o.matrix_world.translation + Vector((0, -.05, .075)); r = []
    for vista, g in (('frente', 0), ('perfil', -90)):
        camara(c, g, .30); pon(o); a0 = alfa(render('sil.png'))
        for pose, kw in (('sorpresa 2', dict(sorpresa=2)), ('mandibula 1', dict(mandibula=1))):
            pon(o, **kw); a = alfa(render('sil.png')); r.append('%s %s %.2f %%' % (vista, pose, 100 * np.logical_xor(a, a0).sum() / a0.sum()))
    pon(o); print('MEJ silueta', N, ' | '.join(r))
sc.render.film_transparent = False; sc.render.image_settings.color_mode = 'RGB'
# --- hojas
W = 420; sc.render.resolution_x = sc.render.resolution_y = W
POS = [('neutra', {}, (0, 0, 0)), ('mandibula .5', dict(mandibula=.5), (0, 0, 0)), ('mandibula 1', dict(mandibula=1), (0, 0, 0)), ('sorpresa 1', dict(sorpresa=1), (0, 0, 0)), ('sorpresa 2', dict(sorpresa=2), (0, 0, 0)),
       ('alegre 1.5 + mandibula .5', dict(alegre=1.5, mandibula=.5), (0, 0, 0)), ('enfado 1.5 + mandibula .7', dict(enfado=1.5, mandibula=.7), (0, 0, 0)), ('triste 1 + mandibula .3', dict(triste=1, mandibula=.3), (0, 0, 0))]
for N in ('REP_Mateo', 'REP_Priya', 'EJ_Villano', 'EJ_Bonachon', 'REP_Omar'):
    o = D.objects[N]; R = raiz_de(o); solo({R} | set(R.children_recursive)); c = R.matrix_world.translation + Vector((0, -.05, .06)); fr = []; pf = []
    for i, (nm, kw, rot) in enumerate(POS):
        pon(o, rot, **kw); camara(c, -25, .28); fr.append(render('m_%s_%d_f.png' % (N, i))); camara(c, -90, .28); pf.append(render('m_%s_%d_p.png' % (N, i)))
    pon(o); hoja(fr + pf, len(POS), 'mandibula_%s.jpg' % N, W, W)
GIR = [('reposo', (0, 0, 0)), ('cabeceo +25', (25, 0, 0)), ('cabeceo -25', (-25, 0, 0)), ('ladeo 20', (0, 20, 0)), ('giro 50', (0, 0, 50)), ('cabeceo 20 + giro 40', (20, 0, 40))]
for N in ('REP_Priya', 'EJ_Forzudo', 'REP_Mateo'):
    o = D.objects[N]; R = raiz_de(o); solo({R} | set(R.children_recursive)); c = R.matrix_world.translation + Vector((0, -.04, .04)); a = []; b = []; d = []
    for i, (nm, rot) in enumerate(GIR):
        pon(o, rot); camara(c, -90, .34); a.append(render('g_%s_%d_p.png' % (N, i))); camara(c, 160, .34, -15); b.append(render('g_%s_%d_d.png' % (N, i))); camara(c, -20, .34, -30); d.append(render('g_%s_%d_b.png' % (N, i)))
    pon(o); hoja(a + b + d, len(GIR), 'cuello_%s.jpg' % N, W, W)
PEL = [dict(), dict(pelo_y=1), dict(pelo_y=-1), dict(pelo_x=1), dict(pelo_x=-1), dict(pelo_x=.7, pelo_y=.7)]
for N in ('REP_Priya', 'EJ_Chica', 'EJ_Peque', 'REP_Ingrid'):
    o = D.objects[N]; R = raiz_de(o); solo({R} | set(R.children_recursive)); c = R.matrix_world.translation + Vector((0, -.03, .09)); a = []; b = []
    for i, kw in enumerate(PEL):
        pon(o, **kw); camara(c, -90, .36); a.append(render('p_%s_%d_p.png' % (N, i))); camara(c, 0, .36); b.append(render('p_%s_%d_f.png' % (N, i)))
    pon(o); hoja(a + b, len(PEL), 'pelo_%s.jpg' % N, W, W)
# cuero cabelludo: el casquete girado 10 grados
o = D.objects['REP_Mateo']; R = raiz_de(o); solo({R} | set(R.children_recursive)); pon(o); c = R.matrix_world.translation + Vector((0, -.03, .11)); a = []
for rx in (0, 10, -10):
    for nm in ('_pelo', '_mechones'): D.objects[o.name + nm].rotation_euler = (math.radians(rx), 0, 0)
    dgraph(); camara(c, -90, .30); a.append(render('q_%d_p.png' % rx)); camara(c, -20, .30, 20); a.append(render('q_%d_f.png' % rx))
hoja(a, 6, 'cuero.jpg', W, W)
print('MEJ fin')
