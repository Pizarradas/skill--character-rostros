# Sondas de geometría y animación de los 12 principios sobre una cabeza del reparto (hojas jpg, vídeo y un .blend de la prueba).
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA.blend -P scripts/pruebas/prueba_12_principios.py [-- <carpeta de salida>]
#   ->  _salidas/pruebas/<fecha>_12-principios/   (no guarda BASE-ESTILIZADA.blend)
import bpy, math, os, sys, time
import numpy as np
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rutas as R
D = bpy.data; sc = bpy.context.scene; cam = D.objects['CAM_orto']; dest = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else R.prueba('12-principios')
EX = ('alegre', 'enfado', 'sorpresa', 'triste'); GE = ('parpadeo', 'guino_izq', 'guino_der', 'ceja_izq', 'ceja_der', 'boca_lado', 'mirada_x', 'mirada_z')
def dgraph(): bpy.context.view_layer.update(); return bpy.context.evaluated_depsgraph_get()
def pon(o, **kw):
    for e in EX + GE: o['expr_' + e] = float(kw.get(e, 0))
    o.update_tag()
    for c in o.children: c.update_tag()
    return dgraph()
def vloc(ob, dg): return [v.co.copy() for v in ob.evaluated_get(dg).data.vertices]
def firmado(bvh, p):
    loc, nor, idx, d = bvh.find_nearest(p); return d if (p - loc).dot(nor) >= 0 else -d
def esfera(P):
    A = np.array([[2 * p.x, 2 * p.y, 2 * p.z, 1] for p in P]); b = np.array([p.length_squared for p in P]); s = np.linalg.lstsq(A, b, rcond=None)[0]
    return Vector(s[:3]), math.sqrt(s[3] + s[0] ** 2 + s[1] ** 2 + s[2] ** 2)
CAB = [o for o in D.objects if o.get('est_base') and o.name.startswith(('REP_', 'EJ_'))]
POSES = [('neutra', {})] + [(e + ' 1', {e: 1}) for e in EX] + [(e + ' 2', {e: 2}) for e in EX] + [('parpadeo', dict(parpadeo=1)), ('cejas +1', dict(ceja_izq=1, ceja_der=1)), ('cejas -1', dict(ceja_izq=-1, ceja_der=-1)),
         ('mirada izq', dict(mirada_x=1)), ('mirada arriba', dict(mirada_z=1)), ('mirada abajo', dict(mirada_z=-1)), ('mirada diagonal', dict(mirada_x=-1, mirada_z=1)),
         ('sorpresa 2 + mirada arriba', dict(sorpresa=2, mirada_z=1)), ('enfado 2 + mirada abajo', dict(enfado=2, mirada_z=-1)), ('enfado 2 + cejas -1', dict(enfado=2, ceja_izq=-1, ceja_der=-1)),
         ('sorpresa 2 + cejas +1', dict(sorpresa=2, ceja_izq=1, ceja_der=1)), ('alegre 2 + parpadeo .5', dict(alegre=2, parpadeo=.5)), ('triste 2 + boca ladeada', dict(triste=2, boca_lado=1))]
# ---------- A. sondas de geometría en cada pose: piezas contra la piel, ojo contra párpado, boca contra mentón
peor = {}
def anota(k, v, quien, mayor=True):
    if k not in peor or (v > peor[k][0] if mayor else v < peor[k][0]): peor[k] = (v, quien)
tabla = {}
for o in CAB:
    N = o.name; dg = pon(o); piel = BVHTree.FromObject(o, dg); hv = vloc(o, dg); zc = min(v.z for v in hv if abs(v.x) < .01 and v.y < -.08)
    ojos = D.objects[N + '_ojos']; me = ojos.data; mats = [m.name for m in me.materials]
    vm = {}
    for p in me.polygons:
        for vi in p.vertices: vm.setdefault(vi, mats[p.material_index])
    for pose, kw in POSES:
        dg = pon(o, **kw); q = (N, pose)
        ce = vloc(D.objects[N + '_cejas'], dg); d = [firmado(piel, p) for p in ce]; anota('ceja hundida (mm)', -1000 * min(d), q); anota('ceja flotando (mm)', 1000 * max(d), q)
        bo = D.objects[N + '_boca']; bv = vloc(bo, dg); d = [firmado(piel, p) for p in bv]
        anota('boca: parte mas hundida bajo la piel (mm)', -1000 * min(d), q); anota('boca: separacion maxima de la piel (mm)', 1000 * max(d), q)
        anota('boca: margen hasta el borde del menton (mm)', 1000 * (min(p.z for p in bv) - zc), q, False)
        anota('boca: ancho respecto a la cara (%)', 100 * max(abs(p.x) for p in bv) / max(abs(v.x) for v in hv if abs(v.z - bv[0].z) < .01 and v.y < -.08), q)
        lid = BVHTree.FromObject(D.objects[N + '_parpados'], dg); ev = vloc(ojos, dg)
        for sg in (1, -1):
            W = [ev[i] for i in vm if vm[i] == 'MAT_EST_OjoBlanco' and ev[i].x * sg > 0]; c, R = esfera(W); cub = tot = 0
            for i, m in vm.items():
                p = ev[i]
                if p.x * sg <= 0: continue
                r = (p - c).length; hit = lid.ray_cast(c, (p - c).normalized())
                if m != 'MAT_EST_OjoBlanco':
                    tot += 1; cub += hit[0] is not None
                    if hit[0] is not None: anota('iris o pupila atraviesa el parpado (mm)', 1000 * (r - hit[3]), q)
                elif hit[0] is not None and p.y < c.y: anota('globo atraviesa el parpado (mm)', 1000 * (r - hit[3]), q)
            if pose == 'parpadeo': anota('parpadeo: iris tapado (%)', 100 * cub / tot, q, False)
            if pose == 'neutra': tabla.setdefault(N, {})['iris visible neutra %'] = round(100 - 100 * cub / tot)
            if pose == 'sorpresa 2': tabla[N]['iris visible sorpresa2 %'] = round(100 - 100 * cub / tot)
            if pose == 'enfado 2': tabla[N]['iris visible enfado2 %'] = round(100 - 100 * cub / tot)
    pon(o)
for k, (v, q) in peor.items(): print('A12 sonda %-46s %7.2f  en %s · %s' % (k, v, q[0], q[1]))
print('A12 iris visible', tabla)
# ---------- B. cuello: la cabeza gira sobre la base del cráneo con el cuello quieto (como en un cuerpo)
for o in CAB:
    N = o.name; dg = pon(o); piel = BVHTree.FromObject(o, dg); cu = vloc(D.objects[N + '_cuello'], dg); zt = max(p.z for p in cu); hv = vloc(o, dg)
    arriba = [p for p in cu if p.z > zt - .012]; piv = Vector((0, -.035, .035)); res = []
    for nm, eje, angs in (('cabeceo', 'X', (-25, 25)), ('giro', 'Z', (-50, 50)), ('ladeo', 'Y', (-20, 20))):
        for a in angs:
            Ri = Matrix.Rotation(math.radians(-a), 3, eje); d = [firmado(piel, Ri @ (p - piv) + piv) for p in cu]; fuera_arriba = max(firmado(piel, Ri @ (p - piv) + piv) for p in arriba)
            res.append('%s %+d: tapa del cuello asoma %.1f mm' % (nm, a, 1000 * max(0, fuera_arriba)))
    base = min(p.z for p in cu); print('A12 cuello', N, 'hundido en la cabeza %.0f mm de %.0f de largo ·' % (1000 * (zt - min(v.z for v in hv if abs(v.x) < .03 and -.09 < v.y < -.02)), 1000 * (zt - base)), ' | '.join(res))
# ---------- C. arrastre del pelo: cuánta coronilla queda al aire si el pelo se retrasa unos grados
for o in CAB:
    N = o.name; dg = pon(o); pel = [D.objects[n] for n in (N + '_pelo', N + '_mechones') if n in D.objects]
    if not pel: print('A12 pelo', N, 'sin pelo'); continue
    bv = [BVHTree.FromObject(p, dg) for p in pel]; he = o.evaluated_get(dg).data; S = [(v.co.copy(), v.normal.copy()) for v in he.vertices if v.co.z > .10]
    def tapado(p, n): return any(b.ray_cast(p + n * .0002, n)[0] is not None for b in bv)
    S = [s for s in S if tapado(*s)]; piv = Vector((0, -.035, .035)); r = []
    for a in (4, 8, 12, -8):
        Ri = Matrix.Rotation(math.radians(-a), 3, 'X'); r.append('%+d grados: %.1f %%' % (a, 100 * sum(1 for p, n in S if not tapado(Ri @ (p - piv) + piv, Ri @ n)) / max(1, len(S))))
    print('A12 pelo', N, 'coronilla al aire ->', ' | '.join(r))
# ---------- D. silueta: cuánto cambia el contorno con cada expresión (staging)
def familia(o): return {o} | set(o.children_recursive)
def solo(F):
    for c in D.collections: c.hide_render = False
    for x in D.objects: x.hide_render = x not in F and x is not cam
def camara(c, grados, ancho, elev=0):
    an = math.radians(grados); el = math.radians(elev); cam.location = c + Vector((math.sin(an) * math.cos(el) * 3, -math.cos(an) * math.cos(el) * 3, math.sin(el) * 3)); cam.rotation_euler = Euler((math.pi / 2 - el, 0, an)); cam.data.ortho_scale = ancho
def render(nombre): sc.render.filepath = os.path.join(R.tmp(), nombre); bpy.ops.render.render(write_still=True); return nombre
def alfa(nombre):
    im = D.images.load(os.path.join(R.tmp(), nombre)); a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[:, :, 3] > .5; D.images.remove(im); return a
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 400
for N in ('REP_Mateo', 'REP_Omar'):
    o = D.objects[N]; solo(familia(o)); c = o.matrix_world.translation + Vector((0, -.05, .075)); r = []
    for vista, g in (('frente', 0), ('perfil', -90)):
        camara(c, g, .30); pon(o); a0 = alfa(render('sil.png'))
        for pose, kw in (('sorpresa 2', dict(sorpresa=2)), ('enfado 2', dict(enfado=2)), ('alegre 2', dict(alegre=2)), ('triste 2', dict(triste=2)), ('parpadeo', dict(parpadeo=1))):
            pon(o, **kw); a = alfa(render('sil.png')); r.append('%s %s %.2f %%' % (vista, pose, 100 * np.logical_xor(a, a0).sum() / a0.sum()))
    pon(o); print('A12 silueta', N, 'cambio del contorno ->', ' | '.join(r))
sc.render.film_transparent = False; sc.render.image_settings.color_mode = 'RGB'
# ---------- E. animación de prueba con un montaje "ideal": raíz -> cuello fijo, raíz -> pivote de cabeza -> cabeza
def hoja(nombres, cols, salida, W, H):
    filas = (len(nombres) + cols - 1) // cols; big = np.ones((H * filas, W * cols, 4), dtype=np.float32)
    for i, n in enumerate(nombres):
        im = D.images.load(os.path.join(R.tmp(), n)); a = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4); r, c = divmod(i, cols)
        big[(filas - 1 - r) * H:(filas - r) * H, c * W:(c + 1) * W] = a; D.images.remove(im)
    im = D.images.new('hoja', W * cols, H * filas); im.pixels = big.ravel(); im.filepath_raw = os.path.join(dest, salida); im.file_format = 'JPEG'; im.save()
def montar(o):
    N = o.name; w = o.matrix_world.translation.copy(); raiz = D.objects.new('CTL_raiz_' + N, None); piv = D.objects.new('CTL_cabeza_' + N, None)
    for e in (raiz, piv): sc.collection.objects.link(e); e.empty_display_size = .03
    raiz.location = w + Vector((0, -.035, -.06)); piv.location = w + Vector((0, -.035, .035)); dgraph()
    piv.parent = raiz; piv.matrix_parent_inverse = raiz.matrix_world.inverted(); cu = D.objects[N + '_cuello']; mw = cu.matrix_world.copy(); cu.parent = raiz; cu.matrix_world = mw
    mw = o.matrix_world.copy(); o.parent = piv; dgraph(); o.matrix_parent_inverse = piv.matrix_world.inverted(); o.location = (0, 0, 0); o.matrix_world = mw; dgraph()
    return raiz, piv
def kr(ob, f, rot=None, s=None, dz=None):
    if rot is not None: ob.rotation_euler = [math.radians(v) for v in rot]; ob.keyframe_insert('rotation_euler', frame=f)
    if s is not None: ob.scale = (1 / math.sqrt(s), 1 / math.sqrt(s), s); ob.keyframe_insert('scale', frame=f)
    if dz is not None: ob.location.z = ob['z0'] + dz; ob.keyframe_insert('location', frame=f)
def ke(o, f, **kw):
    for e in EX + GE: o['expr_' + e] = float(kw.get(e, 0)); o.keyframe_insert('["expr_%s"]' % e, frame=f)
o = D.objects['REP_Priya']; N = o.name; raiz, piv = montar(o); raiz['z0'] = raiz.location.z; pelos = [D.objects[n] for n in (N + '_pelo', N + '_mechones')]
# 1-24 bote (squash & stretch, timing) · 25-60 anticipación y sobresalto (exageración, overshoot) · 61-110 giro con arco, parpadeo y arrastre del pelo · 111-150 cabeceo y ladeo con el cuello quieto
kr(raiz, 1, (0, 0, 0), 1, 0); kr(raiz, 5, s=.78, dz=-.012); kr(raiz, 9, s=1.25, dz=.05); kr(raiz, 13, s=1.0, dz=.085); kr(raiz, 17, s=1.2, dz=.04); kr(raiz, 20, s=.8, dz=-.012); kr(raiz, 24, s=1.0, dz=0)
ke(o, 1, alegre=.4); ke(o, 5, parpadeo=1); ke(o, 9, sorpresa=.6); ke(o, 13, alegre=1); ke(o, 20, parpadeo=1, enfado=.3); ke(o, 24, alegre=.5)
kr(piv, 24, (0, 0, 0)); kr(piv, 34, (12, 0, -8)); ke(o, 34, enfado=.8, ceja_izq=-.6, ceja_der=-.6, mirada_x=-.6); kr(raiz, 34, s=.88)
kr(piv, 39, (-14, 0, 6)); ke(o, 39, sorpresa=2, ceja_izq=1, ceja_der=1); kr(raiz, 39, s=1.18); kr(piv, 43, (-6, 0, 3)); kr(raiz, 43, s=.96); kr(piv, 47, (-9, 0, 4)); kr(raiz, 47, s=1.0); ke(o, 60, sorpresa=1.2); kr(piv, 60, (-8, 0, 4))
kr(piv, 72, (10, 6, 28)); ke(o, 72, parpadeo=1, alegre=.3); kr(piv, 84, (-3, -4, 52)); ke(o, 84, alegre=1.5, mirada_x=.5, boca_lado=.8); kr(piv, 90, (0, -3, 46)); ke(o, 110, alegre=1, guino_izq=1); kr(piv, 110, (0, -3, 46))
kr(piv, 120, (25, 0, 0)); ke(o, 120, triste=1.5, mirada_z=-.8); kr(piv, 130, (-25, 0, 0)); ke(o, 130, sorpresa=1, mirada_z=1); kr(piv, 140, (0, 20, 0)); ke(o, 140, alegre=1.2); kr(piv, 150, (0, 0, 0)); ke(o, 150)
for ob, amp in [(p, 1.0 if 'mechones' in p.name else .3) for p in pelos]:
    for f, rx in ((1, 0), (5, 6), (9, -10), (13, 0), (17, 9), (20, 6), (24, -4), (28, 0), (34, 0), (37, -8), (41, 12), (45, -6), (49, 3), (54, 0), (60, 0), (72, 0), (78, 5), (86, -7), (92, 4), (98, 0), (110, 0), (120, -8), (130, 9), (140, -3), (150, 0)):
        ob.rotation_euler = (math.radians(rx * amp), 0, math.radians(-rx * amp * .6 if 60 < f < 100 else 0)); ob.keyframe_insert('rotation_euler', frame=f)
sc.frame_start, sc.frame_end = 1, 150; sc.render.fps = 24
F = familia(raiz); solo(F); dg = dgraph(); ms = [x for x in F if x.type == 'MESH']
t0 = time.perf_counter()
for f in range(1, 151): sc.frame_set(f)
print('A12 rendimiento %s: %.2f ms por fotograma evaluando toda la escena · %d objetos de la cabeza, %d caras evaluadas' % (N, 1000 * (time.perf_counter() - t0) / 150, len(ms), sum(len(x.evaluated_get(dg).data.polygons) for x in ms)))
sc.render.resolution_x, sc.render.resolution_y = 380, 460; c0 = raiz.matrix_world.translation + Vector((0, 0, .15)); nombres = []
for fila, (grados, cuadros) in enumerate(((-25, (1, 5, 9, 13, 17, 20, 24, 30)), (-25, (34, 37, 39, 41, 43, 47, 54, 60)), (0, (64, 68, 72, 76, 80, 84, 90, 110)), (-70, (112, 116, 120, 124, 130, 134, 140, 150)))):
    camara(c0, grados, .42)
    for f in cuadros: sc.frame_set(f); nombres.append(render('a_%d_%d.png' % (fila, f)))
hoja(nombres, 8, 'principios.jpg', 380, 460)
# primeros planos de los puntos delicados
sc.render.resolution_x, sc.render.resolution_y = 520, 520; nombres = []
for f, grados, elev, dz, ancho in ((39, -30, 0, .08, .16), (39, -90, 0, .08, .20), (72, 20, 0, .09, .16), (84, 50, 0, .07, .16), (120, -90, 0, .02, .22), (130, -90, 0, .02, .22), (130, -30, -35, .02, .22), (140, 0, 0, .02, .22), (41, -90, 0, .12, .26), (86, 150, 20, .10, .30)):
    sc.frame_set(f); dgraph(); camara(o.matrix_world.translation + o.matrix_world.to_3x3() @ Vector((0, -.05, dz)), grados, ancho, elev); nombres.append(render('c_%d_%d.png' % (f, grados)))
hoja(nombres, 5, 'detalles.jpg', 520, 520)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(dest, 'PRUEBA-12-PRINCIPIOS.blend'), copy=True)
print('A12 fin')
