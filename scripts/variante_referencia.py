# Variante de BASE-ESTILIZADA con parecido a una ilustración de referencia (cara larga, ojos grandes almendrados de párpado caído,
# cejas rectas y marcadas, nariz pequeña, boca carnosa y estrecha, cuello largo, melena lisa con raya en medio).
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA.blend -P scripts/variante_referencia.py
#   ->  _salidas/personajes/variante_referencia/variante_referencia.blend y sus vistas (__frente, __tres-cuartos, __perfil, __cara)
# Sirve de plantilla para otras variantes: copiar el guion, cambiar NOMBRE, SALIDA y las tablas FORMA / PIEZAS / COLORES.
# No modifica BASE-ESTILIZADA.blend: trabaja sobre lo cargado en memoria y guarda con otro nombre.
import bpy, os, sys, math
from mathutils import Vector, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rutas as R
D = bpy.data; NOMBRE = 'VAR_Referencia'; SALIDA = 'variante_referencia'        # NOMBRE: objeto en Blender · SALIDA: nombre de los archivos
E = {}; exec(compile(D.texts['EST_reajustar.py'].as_string().replace("if __name__ == '__main__': reajustar_seleccion()", ''), 'EST_reajustar.py', 'exec'), E)

FORMA = dict(cara_larga=.4, cara_ancha=.0, craneo_alto=.3, frente_alta=.4, femenino=1.2,
             menton_punta=.9, menton_ancho=-1.0, menton_redondo=.3, mandibula_angulo=.5, mandibula_ancha=-.5,
             pomulos_altos=1.0, pomulos_marcados=.8, mejillas=-.6,
             ojos_grandes=1.5, ojos_separados=.3, ojos_rasgados=1.2,
             nariz_larga=-1.0, nariz_ancha=-.2, nariz_proyectada=-.4, nariz_respingona=.4, M_Nariz_tamano=-.6,
             labios_gruesos=1.5, boca_ancha=-.6, orejas_grandes=.3)
PIEZAS = dict(ojo_radio=.025, ojo_fondo=.6, ojo_alto=.76, pupila=.6, iris=1.5, parpado=62, pestanas=.0032, rabillo=1., mirada_x=-14,
              ceja_int=-.0055, ceja_ext=.0045, ceja_grosor=.0078, ceja_arco=.0036, ceja_largo=1.38,
              sonrisa=-.001, boca_ancho=.68, labio=.0034, labio_inf=1.25, arco_cupido=.8, dientes=0,
              nariz_tamano=.78, nariz_alas=1.2, nariz_puente=.72, nariz_punta=.3, nariz_bulbo=.6, nariz_arco=-.5,
              pelo=12, pelo_largo=2.5, pelo_frente=.184, pelo_grosor=.008,
              oreja=.037, oreja_angulo=27, cuello_radio=.028, cuello_largo=.12)
# colores en lineal (Blender y three.js los muestran más claros): equivalen a piel melocotón, pelo castaño muy oscuro y labio coral
COLORES = dict(Piel=(.85, .36, .20), Pelo=(.028, .012, .010), Labio=(.60, .14, .10), Iris=(.10, .04, .02))

base = D.objects['EST_cabeza']
o = base.copy(); o.data = base.data.copy(); o.name = o.data.name = NOMBRE
col = D.collections.new('COL_Variante'); bpy.context.scene.collection.children.link(col); col.objects.link(o)
for c in [c for c in o.users_collection if c is not col]: c.objects.unlink(o)
o.parent = None; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)        # la copia hereda el montaje de la base: se suelta
kb = o.data.shape_keys.key_blocks
for k, v in FORMA.items(): kb[k].value = v
o['est_ver_zonas'] = 0; o['est_planos'] = 0; o['est_piezas'] = 0
for k, v in PIEZAS.items(): o['est_' + k] = type(o['est_' + k])(v)
for k, v in COLORES.items(): E['color']('MAT_%s_%s' % (k, NOMBRE), v)
E['construir'](o)

# pendientes: aros grandes de oro colgados del lóbulo (objeto propio, hijo de la cabeza: se mueve con ella)
import bmesh
from mathutils import Matrix
def aros(radio=.027, hilo=.0021, giro=58, fuera=.009, nm=56, nh=8):
    orejas = D.objects[NOMBRE + '_orejas']; d = bpy.context.evaluated_depsgraph_get(); ev = orejas.evaluated_get(d)
    pts = [orejas.matrix_local @ v.co for v in ev.data.vertices]; V = []; F = []
    for sg in (1, -1):
        lado = [q for q in pts if q.x * sg > 0]; zmin = min(q.z for q in lado); bajos = [q for q in lado if q.z < zmin + .004]
        lob = sum(bajos, Vector()) / len(bajos); c = lob + Vector((sg * fuera, -.004, -radio + .0035)); a = math.radians(giro) * sg
        eu = Vector((math.sin(a), -math.cos(a), 0)); ez = Vector((0, 0, 1)); en = eu.cross(ez); b0 = len(V)        # el aro va en el plano (eu, ez), girado para que se vea de frente
        for i in range(nm):
            fi = 2 * math.pi * i / nm; rd = eu * math.cos(fi) + ez * math.sin(fi)
            for k in range(nh):
                th = 2 * math.pi * k / nh; V.append(c + rd * (radio + hilo * math.cos(th)) + en * (hilo * math.sin(th)))
        F += [[b0 + i * nh + k, b0 + ((i + 1) % nm) * nh + k, b0 + ((i + 1) % nm) * nh + (k + 1) % nh, b0 + i * nh + (k + 1) % nh] for i in range(nm) for k in range(nh)]
    me = D.meshes.new(NOMBRE + '_pendientes'); me.from_pydata(V, [], F); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    oro = E['color']('MAT_Oro', (1.0, .58, .12)); b = next((n for n in oro.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b: b.inputs['Metallic'].default_value = .9; b.inputs['Roughness'].default_value = .28
    oro.metallic = .9; oro.roughness = .28; me.materials.append(oro)
    ob = D.objects.new(NOMBRE + '_pendientes', me); col.objects.link(ob); ob.parent = o; ob['bloqueado'] = 1       # bloqueado: reajustar la cabeza no lo borra
    return ob
aros(); E['montar'](o)

# el archivo de la variante solo lleva la variante (y la cámara)
mias = {x for x in D.objects if x.name.startswith(NOMBRE)} | {D.objects['CAM_orto']}
for x in [x for x in D.objects if x not in mias]: D.objects.remove(x)
for c in [c for c in D.collections if not c.all_objects and c is not col]: D.collections.remove(c)
D.orphans_purge(do_recursive=True)

sc = bpy.context.scene; sc.view_settings.view_transform = 'Standard'; cam = D.objects['CAM_orto'];        # colores tal cual, sin apagar
cam = D.objects['CAM_orto']
def foto(nombre, centro, ancho, grados, res):
    an = math.radians(grados); c = Vector(centro)
    cam.location = c + Vector((math.sin(an) * 3, -math.cos(an) * 3, 0)); cam.rotation_euler = Euler((math.pi / 2, 0, an)); cam.data.ortho_scale = ancho
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = R.personaje(SALIDA, nombre); bpy.ops.render.render(write_still=True)
for tag, deg in (('frente', 0), ('tres-cuartos', -38), ('perfil', -90)): foto(tag, (0, -.05, .04), .46, deg, (900, 900))
foto('cara', (0, -.09, .085), .20, -20, (1100, 1100))
bpy.ops.wm.save_as_mainfile(filepath=R.personaje(SALIDA, None, 'blend'), copy=True)
print('OK VARIANTE', len([x for x in D.objects]), 'objetos')
