# Prueba de BASE-ESTILIZADA-REFINADA: cuatro variantes nuevas hechas solo con deslizadores y propiedades (configuración), sondas con y sin
# la capa de refinado, y una animación de los 12 principios sobre una de ellas usando solo los controles de la base.
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/pruebas/prueba_refinada.py [-- <carpeta de salida>] [sin-video]
#   ->  _salidas/pruebas/<fecha>_refinada-12-principios/   variantes.png, principios.png, expresiones.png, principios.mp4, PRUEBA-REFINADA.blend
# No guarda la base. Las medidas salen por consola con el prefijo REF.
import bpy, math, os, sys, time
import numpy as np
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rutas as RU
import utilidades as PR
D = bpy.data; sc = bpy.context.scene; cam = D.objects['CAM_orto']
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
dest = next((a for a in ARGS if a != 'sin-video'), None) or RU.prueba('refinada-12-principios')
E = {}
exec(compile(D.texts['EST_reajustar.py'].as_string().replace("if __name__ == '__main__': reajustar_seleccion()", ''), 'EST_reajustar.py', 'exec'), E)
assert 'PIEL' in E, 'este archivo no lleva la capa de refinado: abre BASE-ESTILIZADA-REFINADA.blend'
CTL = list(E['EXPR']) + list(E['GESTOS'])

# ---------- variantes: caras distintas a propósito, apoyadas en los deslizadores nuevos (cuencas, cara_corazon, occipital, carrillos, perfil_convexo, hocico, asimetria)
VARIANTES = {
 'Lola': dict(s=dict(cara_corazon=1.3, cuencas=.5, mejillas_llenas=.5, menton_punta=.7, ojos_grandes=1.2, femenino=1.0, nariz_larga=-.9, nariz_respingona=1.0, frente_abombada=.6, occipital=.8, menton_ancho=-.6),
              p=dict(ojo_radio=.0190, ojo_fondo=.6, ojo_alto=1.0, pupila=.55, parpado=30, pestanas=.0012, pliegue=6, ceja_int=.001, ceja_ext=.002, ceja_grosor=.0022, ceja_arco=.004, ceja_largo=1.2, sonrisa=.004, boca_ancho=.65, labio=.0022,
                     nariz_tamano=.7, nariz_punta=.5, pelo=12, pelo_frente=.160, pelo_grosor=.013, pelo_largo=1.2, oreja=.027, cuello_radio=.029, cuello_largo=.075),
              piel=(.90, .56, .40), pelo=(.20, .07, .05), labio=(.62, .20, .22), iris=(.10, .30, .16)),
 'Bruno': dict(s=dict(cara_corazon=-1.5, carrillos=1.5, hocico=1.0, papada=.8, occipital=-.6, nariz_ancha=1.0, ceja_marcada=1.0, cara_ancha=.6, mandibula_ancha=.8, ojos_grandes=-.4, cuencas=.8),
               p=dict(ojo_radio=.0115, ojo_fondo=.68, ojo_alto=.85, pupila=.5, parpado=50, ceja_int=-.002, ceja_ext=.001, ceja_grosor=.0050, ceja_arco=.001, sonrisa=.002, boca_ancho=.95, labio=.0018,
                      nariz_alas=1.3, nariz_bulbo=.8, nariz_tamano=1.15, pelo=9, pelo_frente=.172, pelo_grosor=.010, bigote=1, arrugas=1, oreja=.036, oreja_angulo=38, cuello_radio=.058, cuello_largo=.05),
               piel=(.72, .45, .30), pelo=(.10, .08, .07), labio=(.42, .20, .18), iris=(.20, .12, .06)),
 'Ciro': dict(s=dict(perfil_convexo=1.6, cuencas=1.6, pomulos_marcados=1.2, cara_larga=1.2, asimetria=1.4, menton_punta=1.0, occipital=1.2, nariz_larga=1.0, nariz_proyectada=1.2, puente_alto=1.2, mejillas=-1.2, sienes=-.8, cara_corazon=.4),
              p=dict(ojo_radio=.0115, ojo_fondo=.7, ojo_alto=.66, pupila=.42, parpado=50, ceja_int=-.005, ceja_ext=.004, ceja_grosor=.0028, ceja_arco=.0005, ceja_largo=1.15, sonrisa=-.003, boca_ancho=.9, labio=.0013,
                     nariz_arco=.8, nariz_punta=-.4, nariz_alas=.85, pelo=7, pelo_frente=.176, pelo_grosor=.012, perilla=1, arrugas=2, cuello_radio=.033, cuello_largo=.10),
              piel=(.66, .62, .52), pelo=(.05, .05, .08), labio=(.34, .20, .22), iris=(.45, .40, .12)),
 'Nube': dict(s=dict(perfil_convexo=-1.2, cuencas=-.8, hocico=-.5, mejillas_llenas=1.2, cara_larga=-1.3, ojos_grandes=1.5, occipital=1.0, cara_corazon=-.5, menton_redondo=1.4, frente_abombada=1.0, nariz_larga=-1.4, nariz_proyectada=-1.2, craneo_ancho=.8, ceja_marcada=-1.5, menton_largo=-.8),
              p=dict(ojo_radio=.0200, ojo_fondo=.6, ojo_alto=1.05, pupila=.6, parpado=24, ceja_int=.002, ceja_ext=.001, ceja_grosor=.0020, ceja_arco=.003, sonrisa=.006, boca_ancho=.55, labio=.0015,
                     nariz_tamano=.6, nariz_bulbo=.6, pelo=4, pelo_frente=.158, pelo_grosor=.014, oreja=.032, oreja_angulo=40, cuello_radio=.028, cuello_largo=.05),
              piel=(1.0, .74, .62), pelo=(.80, .52, .16), labio=(.70, .30, .30), iris=(.16, .30, .55)),
}
base = D.objects['EST_cabeza']; col = D.collections.new('COL_Prueba'); sc.collection.children.link(col); VAR = {}
for k, (nombre, d) in enumerate(VARIANTES.items()):
    o = base.copy(); o.data = base.data.copy(); o.name = o.data.name = 'VAR_' + nombre; o.animation_data_clear()
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); o.parent = None; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = Matrix.Identity(4)
    for key, v in d['s'].items(): o.data.shape_keys.key_blocks[key].value = v
    o['est_ver_zonas'] = 0; o['est_planos'] = 0; o['est_piezas'] = 0
    for key, v in d['p'].items(): o['est_' + key] = v
    for c in CTL: o['expr_' + c] = 0.0
    for m, cc in (('Piel', d['piel']), ('Pelo', d['pelo']), ('Labio', d['labio']), ('Iris', d['iris'])): E['color']('MAT_%s_%s' % (m, o.name), cc)
    E['construir'](o); E['montar'](o).location = (.34 * k, -1.5, 0); VAR[nombre] = o

# ---------- utilidades de pose, cámara y render
def dgraph(): bpy.context.view_layer.update(); return bpy.context.evaluated_depsgraph_get()
def familia(o): r = E['raiz_de'](o); return [r] + list(r.children_recursive)
def pon(o, **kw):
    for c in CTL: o['expr_' + c] = float(kw.get(c, 0))
    for x in familia(o): x.update_tag()
    return dgraph()
def piel(o, activa):
    for x in familia(o):
        if x.type == 'MESH' and x.data.shape_keys:
            for k in x.data.shape_keys.key_blocks:
                if k.name.startswith('piel_'): k.mute = not activa
def loc(ob, dg): return [v.co.copy() for v in ob.evaluated_get(dg).data.vertices]
def firmado(bvh, p):
    q, n, i, d = bvh.find_nearest(p); return d if (p - q).dot(n) >= 0 else -d
def solo(objs):
    for c in D.collections: c.hide_render = False
    vis = set(objs)
    for x in D.objects: x.hide_render = x not in vis and x is not cam
def camara(centro, grados, ancho, elev=0):
    an = math.radians(grados); el = math.radians(elev); d = Vector((math.sin(an) * math.cos(el), -math.cos(an) * math.cos(el), math.sin(el)))
    cam.location = Vector(centro) + d * 3; cam.rotation_euler = Euler((math.pi / 2 - el, 0, an)); cam.data.ortho_scale = ancho
def render(nombre, res):
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = RU.tmp(nombre); bpy.ops.render.render(write_still=True); return sc.render.filepath
def mascara(nombre, res):
    p = render(nombre, res); im = D.images.load(p, check_existing=False); a = np.array(im.pixels[:], dtype=np.float32).reshape(res[1], res[0], 4)[:, :, 3] > .5; D.images.remove(im); return a
rot = D.objects.new('ROTULO', D.curves.new('ROTULO', 'FONT')); col.objects.link(rot); rot.data.materials.append(E['mat']('MAT_Rotulo', (0, 0, 0))); rot.hide_render = True
def rotulo(texto, res, tam=.045):
    """Texto arriba a la izquierda del encuadre actual (tam = fracción del alto). Sin texto, se oculta."""
    rot.hide_render = not texto
    if not texto: return
    alto = cam.data.ortho_scale * (1 if res[1] >= res[0] else res[1] / res[0]); ancho = alto * res[0] / res[1]; q = cam.rotation_euler.to_quaternion()
    rot.data.body = texto; rot.data.size = alto * tam; rot.rotation_euler = cam.rotation_euler; rot.location = cam.location + q @ Vector((-ancho / 2 + alto * .02, alto / 2 - alto * tam * 1.25, -1))
sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False; sc.render.image_settings.color_mode = 'RGB'
def centro(o, dz=.075): return E['raiz_de'](o).matrix_world.translation + Vector((0, -.05, dz))

# ---------- A. configuración: las cuatro variantes de frente, tres cuartos y perfil, y cuánto se diferencian sus siluetas
T = (360, 400); hojas = []
for vista, g in (('frente', 0), ('tres cuartos', -40), ('perfil', -90)):
    for nombre, o in VAR.items():
        pon(o); solo(familia(o) + [rot]); camara(centro(o), g, .40); rotulo(nombre + ' · ' + vista, T); hojas.append(render('ref_var_%s_%d.png' % (nombre, g), T))
rotulo('', T); PR.hoja(hojas, 4, os.path.join(dest, 'variantes.png'))
sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sil = {}
for nombre, o in VAR.items():
    pon(o); solo(familia(o))
    for vista, g in (('frente', 0), ('perfil', -90)): camara(centro(o), g, .40); sil[nombre, vista] = mascara('ref_sil.png', (300, 300))
nombres = list(VAR)
for vista in ('frente', 'perfil'):
    print('REF variedad de silueta (%s), %% de superficie distinta entre cada par:' % vista, ' | '.join('%s-%s %.0f' % (a, b, 100 * np.logical_xor(sil[a, vista], sil[b, vista]).sum() / np.logical_or(sil[a, vista], sil[b, vista]).sum()) for i, a in enumerate(nombres) for b in nombres[i + 1:]))

# ---------- B. sondas con la capa de refinado apagada (= base de partida) y encendida
POSES = [('alegre 2', dict(alegre=2)), ('enfado 2', dict(enfado=2)), ('sorpresa 2', dict(sorpresa=2)), ('triste 2', dict(triste=2)), ('guiño izq', dict(guino_izq=1)), ('boca ladeada', dict(boca_lado=1)),
         ('mofletes +1', dict(mofletes=1)), ('mofletes -1', dict(mofletes=-1)), ('alegre 2 + mofletes', dict(alegre=2, mofletes=1)), ('enfado 2 + cejas -1', dict(enfado=2, ceja_izq=-1, ceja_der=-1))]
for nombre in ('Lola', 'Bruno'):
    o = VAR[nombre]; N = o.name; solo(familia(o))
    for vista, g in (('frente', 0), ('perfil', -90)):
        camara(centro(o), g, .40); r = []
        for pose, kw in POSES[:8]:
            v = []
            for activa in (False, True):
                piel(o, activa); pon(o); a0 = mascara('ref_sil.png', (400, 400)); pon(o, **kw); a = mascara('ref_sil.png', (400, 400)); v.append(100 * np.logical_xor(a, a0).sum() / a0.sum())
            r.append('%s %.2f -> %.2f' % (pose, v[0], v[1]))
        print('REF silueta %s %s, %% que cambia respecto a la neutra (sin refinado -> con refinado):' % (nombre, vista), ' | '.join(r))
    piezas = [D.objects[N + s] for s in E['SIGUEN'] if N + s in D.objects]; ojos = D.objects[N + '_ojos']; lid = D.objects[N + '_parpados']
    iris = sorted({v for p in ojos.data.polygons if ojos.data.materials[p.material_index].name != 'MAT_EST_OjoBlanco' for v in p.vertices})
    for pose, kw in POSES:
        r = []
        for activa in (False, True):
            piel(o, activa); dg = pon(o, **kw); bv = BVHTree.FromObject(o, dg); bl = BVHTree.FromObject(lid, dg); t = []
            for ob in piezas:
                d = [firmado(bv, p) for p in loc(ob, dg)]; t.append('%s %+.1f/%+.1f' % (ob.name[len(N) + 1:], 1000 * min(d), 1000 * max(d)))
            ev = loc(ojos, dg); vis = sum(1 for i in iris if all(b.ray_cast(ev[i] + Vector((0, -.2, 0)), Vector((0, 1, 0)), .1995)[0] is None for b in (bv, bl)))
            r.append('%s · iris a la vista %d %%' % (' '.join(t), 100 * vis / len(iris)))
        print('REF piezas %s · %s (mm respecto a la piel, más hundido/más saliente): sin refinado %s || con refinado %s' % (nombre, pose, r[0], r[1]))
    piel(o, True); pon(o)
# estirar y encoger: alto de la cabeza y volumen de la malla evaluada
import bmesh
o = VAR['Lola']; r = []
for v in (-1, -.5, 0, .5, 1):
    dg = pon(o, estirar=v); ob = o.evaluated_get(dg); bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world); z = [x.co.z for x in bm.verts]; x_ = [x.co.x for x in bm.verts]
    r.append((v, max(z) - min(z), max(x_) - min(x_), abs(bm.calc_volume()))); bm.free()
print('REF estirar Lola:', ' | '.join('%+.1f alto %.0f mm ancho %.0f mm volumen %.1f %%' % (v, 1000 * h, 1000 * w, 100 * vol / r[2][3]) for v, h, w, vol in r))
pon(o); sc.render.film_transparent = False; sc.render.image_settings.color_mode = 'RGB'

# ---------- C. hoja de expresiones de cerca: cada pose sin y con la capa de refinado (para ver la piel)
T = (380, 380); hojas = []; o = VAR['Bruno']; solo(familia(o) + [rot])
for activa in (False, True):
    piel(o, activa)
    for pose, kw in [('neutra', {})] + POSES[:8]:
        pon(o, **kw); camara(centro(o, .060), -20, .32); rotulo(pose + (' · con piel' if activa else ' · sin piel'), T); hojas.append(render('ref_exp_%d_%s.png' % (activa, pose.replace(' ', '_').replace('+', 'mas').replace('-', 'menos')), T))
piel(o, True); pon(o); rotulo('', T); PR.hoja(hojas, 9, os.path.join(dest, 'expresiones.png'))

# ---------- D. los 12 principios sobre Lola, solo con los controles de la base: raíz (mover), giro (cabecear, girar, ladear) y expr_*
o = VAR['Lola']; raiz = E['raiz_de'](o); giro = o.parent; x0, y0, z0 = raiz.location; L = 30          # cada principio ocupa 30 fotogramas: 24 de acción y 6 de vuelta al reposo
def K(f, pos=(0, 0), gr=(0, 0, 0), vuelta=0., **kw):
    """Pose completa en el fotograma f: pos = (x, z) de la raíz, gr = (cabeceo, ladeo, giro) del punto de giro en grados, vuelta = giro de la raíz, y controles expr_*."""
    raiz.location = (x0 + pos[0], y0, z0 + pos[1]); raiz.rotation_euler = (0, 0, math.radians(vuelta)); giro.rotation_euler = [math.radians(v) for v in gr]
    raiz.keyframe_insert('location', frame=f); raiz.keyframe_insert('rotation_euler', frame=f); giro.keyframe_insert('rotation_euler', frame=f)
    for c in CTL: o['expr_' + c] = float(kw.get(c, 0)); o.keyframe_insert('["expr_%s"]' % c, frame=f)
PRINCIPIOS = ['Estirar y encoger', 'Tiempos y movimiento', 'Anticipación', 'Puesta en escena', 'Acción continuada y solapada', 'Acción directa y pose a pose',
              'Aceleración y frenado', 'Arcos', 'Exageración', 'Acción secundaria', 'Dibujo sólido', 'Atractivo']
b = lambda i: 1 + L * i
# 1 estirar y encoger: bote. Se encoge al tomar impulso y al caer, se estira al subir y al bajar; las mejillas acompañan
f = b(0); K(f); K(f + 3, (0, -.004), estirar=-.55, mofletes=.5, parpadeo=1); K(f + 6, (0, .035), estirar=.75, sorpresa=.6); K(f + 11, (0, .095), estirar=0, alegre=1, mandibula=.3)
K(f + 15, (0, .040), estirar=.6, alegre=.6); K(f + 17, (0, -.006), estirar=-.8, mofletes=.7, parpadeo=1); K(f + 20, (0, .008), estirar=.25, alegre=.5); K(f + 24, alegre=.3)
# 2 tiempos: el mismo giro de cabeza, primero brusco (3 fotogramas, sobresalto) y después lento (12 fotogramas, recelo)
f = b(1); K(f); K(f + 2); K(f + 5, gr=(-4, 0, 48), sorpresa=1.2, pelo_x=-.8); K(f + 7, gr=(0, 0, 42), sorpresa=.8, pelo_x=.5); K(f + 10, gr=(0, 0, 0), pelo_x=0)
K(f + 12, enfado=.3, mirada_x=.6); K(f + 24, gr=(6, 0, 42), enfado=.7, mirada_x=.9, ceja_izq=-.5, ceja_der=.4)
# 3 anticipación: se echa atrás, se encoge y coge aire antes de lanzarse hacia delante
f = b(2); K(f); K(f + 8, gr=(-13, 0, 0), estirar=-.4, mofletes=.8, parpadeo=1, ceja_izq=-.6, ceja_der=-.6); K(f + 12, gr=(-15, 0, 0), estirar=-.45, mofletes=1, parpadeo=1, ceja_izq=-.6, ceja_der=-.6)
K(f + 15, (0, .01), gr=(17, 0, 0), estirar=.6, alegre=2, mandibula=1, pelo_y=1); K(f + 19, gr=(8, 0, 0), estirar=-.1, alegre=1.6, mandibula=.6, pelo_y=-.5); K(f + 24, gr=(6, 0, 0), alegre=1.2, mandibula=.3)
# 4 puesta en escena: una pose que se lee sola (cabeza girada y ladeada, mirada de reojo, una ceja arriba)
f = b(3); K(f); K(f + 8, gr=(4, 9, 32), mirada_x=-.9, ceja_izq=1, ceja_der=-.5, boca_lado=.9, alegre=.4); K(f + 24, gr=(5, 10, 34), mirada_x=-1, ceja_izq=1, ceja_der=-.5, boca_lado=1, alegre=.5)
# 5 acción continuada y solapada: la cabeza gira y para en seco; el pelo llega tarde, se pasa y se asienta
f = b(4); K(f); K(f + 4, gr=(0, 0, -38)); K(f + 6, gr=(0, 0, -38)); K(f + 9, gr=(2, 0, 10), pelo_x=1, parpadeo=1); K(f + 12, gr=(0, 0, 44), pelo_x=.8); K(f + 14, gr=(0, 0, 39), pelo_x=-1)
K(f + 17, gr=(0, 0, 40), pelo_x=.6); K(f + 20, gr=(0, 0, 40), pelo_x=-.3); K(f + 22, gr=(0, 0, 40), pelo_x=.12); K(f + 24, gr=(0, 0, 40))
# 6 pose a pose: tres poses clave sostenidas (alegre, sorpresa, enfado) y el paso entre ellas
f = b(5); K(f); K(f + 3, gr=(0, -9, -14), alegre=1.2); K(f + 7, gr=(0, -9, -14), alegre=1.2); K(f + 11, gr=(-10, 0, 0), sorpresa=1.6, estirar=.3); K(f + 15, gr=(-10, 0, 0), sorpresa=1.6, estirar=.3)
K(f + 19, gr=(13, 5, 16), enfado=1.7, estirar=-.25, ceja_izq=-.5, ceja_der=-.5); K(f + 24, gr=(13, 5, 16), enfado=1.7, estirar=-.25, ceja_izq=-.5, ceja_der=-.5)
# 7 aceleración y frenado: desplazamiento lateral que arranca y frena suave
f = b(6); K(f); K(f + 6, (-.09, 0), alegre=.4, mirada_x=-.5); K(f + 8, (-.09, 0), alegre=.4, mirada_x=-.5); K(f + 22, (.09, 0), alegre=.8, mirada_x=.5); K(f + 24, (.09, 0), alegre=.8, mirada_x=.5)
# 8 arcos: la cabeza va de un lado a otro bajando por el centro; la nariz dibuja un arco
f = b(7); K(f); K(f + 4, gr=(-6, -6, -44), mirada_x=.6); K(f + 6, gr=(-6, -6, -44), mirada_x=.6); K(f + 13, gr=(15, 0, 0), parpadeo=.8, pelo_x=.6); K(f + 21, gr=(-6, 6, 44), mirada_x=-.6, alegre=.5, pelo_x=-.4); K(f + 24, gr=(-6, 6, 44), mirada_x=-.6, alegre=.6)
# 9 exageración: la misma sorpresa a 1 y a 2 con estirado, y un enfado a 2 encogido
f = b(8); K(f); K(f + 4, sorpresa=1); K(f + 8, sorpresa=1); K(f + 11, gr=(-8, 0, 0), sorpresa=2, estirar=.8, ceja_izq=1, ceja_der=1); K(f + 15, gr=(-8, 0, 0), sorpresa=2, estirar=.7, ceja_izq=1, ceja_der=1)
K(f + 19, gr=(12, 0, 0), enfado=2, estirar=-.7, mofletes=.6, ceja_izq=-1, ceja_der=-1); K(f + 24, gr=(12, 0, 0), enfado=2, estirar=-.6, mofletes=.5, ceja_izq=-1, ceja_der=-1)
# 10 acción secundaria: asiente (principal) mientras parpadea, levanta las cejas y el pelo se mece (secundaria)
f = b(9); K(f, alegre=.4); K(f + 4, gr=(14, 0, 0), alegre=.6, parpadeo=1, pelo_y=-.5); K(f + 8, gr=(-3, 0, 0), alegre=.8, ceja_izq=.8, ceja_der=.8, pelo_y=.6); K(f + 12, gr=(13, 0, 0), alegre=.9, pelo_y=-.5)
K(f + 16, gr=(-2, 0, 0), alegre=1, ceja_izq=.5, ceja_der=.5, pelo_y=.4); K(f + 20, gr=(8, 0, 0), alegre=1, parpadeo=1, pelo_y=-.2); K(f + 24, alegre=1)
# 11 dibujo sólido: una pose fija que da la vuelta entera; los volúmenes aguantan desde cualquier ángulo
f = b(10); K(f); K(f + 2, gr=(6, 8, 0), alegre=.9, boca_lado=.5); K(f + 24, gr=(6, 8, 0), vuelta=360, alegre=.9, boca_lado=.5)
# 12 atractivo: guiño con sonrisa ladeada y la cabeza inclinada
f = b(11); K(f, vuelta=360); K(f + 6, gr=(3, -10, 14), vuelta=360, alegre=1.2, boca_lado=.6, mirada_x=-.5); K(f + 10, gr=(4, -12, 16), vuelta=360, alegre=1.5, boca_lado=.8, guino_izq=1, mirada_x=-.5, ceja_der=.6)
K(f + 20, gr=(4, -12, 16), vuelta=360, alegre=1.5, boca_lado=.8, guino_izq=1, mirada_x=-.5, ceja_der=.6); K(f + 24, gr=(3, -11, 15), vuelta=360, alegre=1.3, boca_lado=.6, mirada_x=-.5)
for i in range(12): K(b(i) + L - 1, vuelta=360 if i >= 10 else 0)
sc.frame_start, sc.frame_end = 1, L * 12; sc.render.fps = 24
fam = familia(o); ms = [x for x in fam if x.type == 'MESH']; solo(fam + [rot]); dg = dgraph(); t0 = time.perf_counter()
for fr in range(1, L * 12 + 1): sc.frame_set(fr)
print('REF rendimiento Lola: %.2f ms por fotograma (toda la escena) · %d objetos, %d caras evaluadas' % (1000 * (time.perf_counter() - t0) / (L * 12), len(ms), sum(len(x.evaluated_get(dg).data.polygons) for x in ms)))
# aceleración y frenado medido: avance de la raíz por fotograma al principio, en el centro y al final del desplazamiento
xs = []
for fr in range(b(6) + 8, b(6) + 23): sc.frame_set(fr); xs.append(raiz.matrix_world.translation.x)
pasos = [1000 * (xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
print('REF aceleración y frenado: avance por fotograma %.1f mm al arrancar, %.1f mm en el centro, %.1f mm al frenar' % (pasos[0], max(pasos), pasos[-1]))
# hoja: una fila por principio, seis fotogramas
T = (300, 340); hojas = []; c0 = Vector((x0, y0 - .05, z0 + .095))
FILAS = {0: (0, 3, 6, 11, 17, 20), 1: (2, 4, 5, 12, 18, 24), 2: (0, 8, 12, 15, 19, 24), 3: (0, 4, 8, 12, 18, 24), 4: (5, 9, 12, 14, 17, 24), 5: (0, 5, 9, 13, 17, 22),
         6: (8, 10, 13, 16, 19, 22), 7: (4, 8, 11, 13, 17, 21), 8: (0, 6, 11, 15, 19, 24), 9: (0, 4, 8, 12, 16, 20), 10: (2, 6, 10, 14, 18, 22), 11: (0, 6, 10, 14, 20, 24)}
ANG = {6: 0, 7: 0, 10: 0, 4: 0}
for i, cuadros in FILAS.items():
    for j, df in enumerate(cuadros):
        sc.frame_set(b(i) + df); dgraph(); camara(c0, ANG.get(i, -22), .46); rotulo(('%d · %s' % (i + 1, PRINCIPIOS[i])) if j == 0 else 'f %d' % df, T, .04 if j == 0 else .03); hojas.append(render('ref_pri_%d_%d.png' % (i, j), T))
rotulo('', T); PR.hoja(hojas, 6, os.path.join(dest, 'principios.png'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(dest, 'PRUEBA-REFINADA.blend'), copy=True)
# vídeo de la animación completa, con el nombre del principio en cada tramo
if 'sin-video' not in ARGS:
    T = (480, 540); camara(c0, -22, .50); im = sc.render.image_settings
    try:
        if hasattr(im, 'media_type'): im.media_type = 'VIDEO'
        im.file_format = 'FFMPEG'; sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'; sc.render.ffmpeg.constant_rate_factor = 'HIGH'
        sc.render.resolution_x, sc.render.resolution_y = T; sc.render.filepath = os.path.join(dest, 'principios.mp4')
        def antes(escena, *a):
            i = min(11, (escena.frame_current - 1) // L); rotulo('%d · %s' % (i + 1, PRINCIPIOS[i]), T, .04)
        bpy.app.handlers.frame_change_pre.append(antes); bpy.ops.render.render(animation=True); bpy.app.handlers.frame_change_pre.remove(antes)
        print('REF vídeo', sc.render.filepath)
    except Exception as e: print('REF vídeo NO generado:', repr(e))
print('REF fin', dest)
