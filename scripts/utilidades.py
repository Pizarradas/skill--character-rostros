import bpy, os, sys, math
import numpy as np
from mathutils import Vector

# Utilidades compartidas por los generadores: campos de deformación y láminas de previsualización.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rutas as R        # rutas y nombres de salida: ver rutas.py
OUT = R.RAIZ; TMP = R.tmp()

# op: c centro · r radios · pl meseta (0-1) · par simétrico L/R · t traslación · s escala-1 por eje · inc giro eje Y · rz giro eje Z
def campana(dn, pl=0.0):
    t = np.clip((dn-pl)/(1-pl), 0, 1); return (1-t*t)**2

def campo(P, ops, mascaras=None):
    """Desplazamiento (n,3) que un deslizador a valor 1 produce en los puntos P."""
    P = np.asarray(P, dtype=float); d = np.zeros_like(P)
    for op in ops:
        for sgn in ((1, -1) if op.get('par') else (1,)):
            f = np.array([sgn, 1, 1.0]); c = np.array(op['c'])*f; r = np.array(op['r'], dtype=float)*np.ones(3); rel = P-c
            if 'm' in op:
                if mascaras is None: continue
                w = mascaras[op['m']+('L' if sgn > 0 else 'R')]
            else:
                w = campana(np.sqrt(((rel/r)**2).sum(1)), op.get('pl', 0.0))
            w = w[:, None]
            if 't' in op: d += w*np.array(op['t'])*f
            if 's' in op:
                piv = c.copy()
                if not op.get('par'): piv[0] = 0
                d += w*(P-piv)*np.array(op['s'])
            if 'inc' in op: a = op['inc']*sgn; d += w*np.stack([-a*rel[:, 2], 0*rel[:, 0], a*rel[:, 0]], 1)
            if 'rz' in op: a = op['rz']*sgn; d += w*np.stack([a*rel[:, 1], -a*rel[:, 0], 0*rel[:, 0]], 1)
    return d

def escena_wb(res=(300, 340)):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'MATCAP'; sh.color_type = 'SINGLE'
    sh.single_color = (.8, .8, .8); sh.show_cavity = True; sh.cavity_type = 'BOTH'; sc.display.render_aa = '8'
    sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.film_transparent = False
    if not sc.world: sc.world = bpy.data.worlds.new('W')
    sc.world.color = (.93, .93, .93)
    cd = bpy.data.cameras.new('CAM_orto'); cd.type = 'ORTHO'; cd.ortho_scale = .30
    cam = bpy.data.objects.new('CAM_orto', cd); sc.collection.objects.link(cam); sc.camera = cam
    return sc, cam
def mirar(cam, deg, elev=3, centro=(0, -.04, .255)):
    a = math.radians(deg); e = math.radians(elev); d = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    cam.location = Vector(centro)+d*3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); return d
def rotulo(cam, texto, tam=.012):
    cu = bpy.data.curves.new('lbl', 'FONT'); cu.body = texto; cu.size = tam; cu.align_x = 'CENTER'
    m = bpy.data.materials.get('Texto') or bpy.data.materials.new('Texto'); m.diffuse_color = (0, 0, 0, 1); cu.materials.append(m)
    o = bpy.data.objects.new('lbl', cu); bpy.context.scene.collection.objects.link(o); q = cam.rotation_euler.to_quaternion()
    o.rotation_euler = cam.rotation_euler; o.location = cam.location + q @ Vector((0, -cam.data.ortho_scale*.53, -1)); return o
def _load(path):
    img = bpy.data.images.load(path, check_existing=False); wd, ht = img.size
    a = np.empty(wd*ht*4, dtype=np.float32); img.pixels.foreach_get(a); bpy.data.images.remove(img); return a.reshape(ht, wd, 4)
def hoja(paths, cols, path):
    tiles = [_load(p) for p in paths]
    while len(tiles) % cols: tiles.append(np.ones_like(tiles[0]))
    rows = [np.concatenate(tiles[i:i+cols], axis=1) for i in range(0, len(tiles), cols)]
    arr = np.concatenate(rows[::-1], axis=0); ht, wd = arr.shape[:2]
    img = bpy.data.images.new('hoja', wd, ht, alpha=False); img.pixels.foreach_set(np.ascontiguousarray(arr).ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save(); bpy.data.images.remove(img)
