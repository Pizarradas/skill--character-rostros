# Variante de BASE-ESTILIZADA-REFINADA con parecido a la referencia _ref/luchador_cinta.png: hombre joven de rasgos duros.
# Lo que se busca: cara ancha y angulosa de mandíbula fuerte y mentón cuadrado; ojos grandes, redondeados y algo juntos, con ceño;
# cejas gruesas, oscuras y rectas, bajas por dentro; nariz recta, afilada, de puente alto y estrecho; ojos algo juntos; boca seria y estrecha; cuello grueso; piel tostada;
# pelo corto oscuro de punta con las sienes cortas; cinta roja en la frente, anudada atrás, con las dos colas sueltas.
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/variante_luchador.py
#   ->  _salidas/personajes/luchador_cinta/luchador_cinta.blend y sus vistas (__frente, __tres-cuartos, __perfil, __cara, __detras)
# No modifica BASE-ESTILIZADA-REFINADA.blend: trabaja sobre lo cargado en memoria y guarda con otro nombre.
import bpy, bmesh, os, sys, math
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rutas as R
D = bpy.data; NOMBRE = 'VAR_Luchador'; SALIDA = 'luchador_cinta'; TITULO = 'Bruno'        # NOMBRE: objeto en Blender · SALIDA: nombre de los archivos
E = {}; exec(compile(D.texts['EST_reajustar.py'].as_string().replace("if __name__ == '__main__': reajustar_seleccion()", ''), 'EST_reajustar.py', 'exec'), E)

FORMA = dict(cara_ancha=.15, cara_larga=.15, craneo_ancho=.3, frente_ancha=.5,
             mandibula_ancha=.6, mandibula_angulo=.5, menton_ancho=.6, menton_punta=-.3, menton_proyectado=.65, menton_largo=.1,
             pomulos=.2, pomulos_marcados=.3, mejillas=-.15, ceja_marcada=1.5,
             ojos_grandes=.5, ojos_rasgados=-.05, ojos_separados=-1.2,
             nariz_ancha=-.35, nariz_proyectada=.85, puente_alto=1.1, nariz_larga=0., labios_gruesos=.2, boca_ancha=-.3)
PIEZAS = dict(ojo_dx=-.0050, ojo_radio=.0260, ojo_fondo=.62, ojo_alto=.67, pupila=.40, iris=1.35, mirada_abre=11, parpado=56, pliegue=9, lagrimal=.6, pestanas=.0026, pestanas_estilo=-1., pestanas_inf=.0005, rabillo=0.,
              ceja_int=-.0120, ceja_ext=.0060, ceja_grosor=.0115, ceja_arco=0., ceja_largo=1.6,
              sonrisa=-.003, boca_ancho=.66, labio=.0019, labio_inf=1.35, arco_cupido=.45, dientes=1,
              nariz_tamano=1.0, nariz_alas=.88, nariz_puente=.68, nariz_punta=-.1, nariz_bulbo=-.7, nariz_arco=.1,
              pelo=14, patillas=1., pelo_largo=1., pelo_frente=.170, pelo_grosor=.016,
              oreja=.031, oreja_detalle=1, oreja_angulo=20, cuello_radio=.054, cuello_largo=.07)
# colores en lineal (Blender y three.js los muestran más claros): piel tostada, pelo castaño casi negro, labio apagado, iris castaño
COLORES = dict(Piel=(.88, .47, .28), Pelo=(.035, .026, .021), Labio=(.42, .19, .15), Iris=(.075, .04, .025))

base = D.objects['EST_cabeza']
o = base.copy(); o.data = base.data.copy(); o.name = o.data.name = NOMBRE; o['titulo'] = TITULO; o['salida'] = SALIDA
col = D.collections.new('COL_Variante'); bpy.context.scene.collection.children.link(col); col.objects.link(o)
for c in [c for c in o.users_collection if c is not col]: c.objects.unlink(o)
o.parent = None; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)        # la copia hereda el montaje de la base: se suelta
kb = o.data.shape_keys.key_blocks
for k, v in FORMA.items(): kb[k].value = v
o['est_ver_zonas'] = 0; o['est_planos'] = 0; o['est_piezas'] = 0
for k, v in PIEZAS.items(): o['est_' + k] = type(o['est_' + k])(v)
for k, v in COLORES.items(): E['color']('MAT_%s_%s' % (k, NOMBRE), v)
E['construir'](o)

# cinta: banda de tela que rodea la cabeza apoyada en la frente y, por detrás, sobre el pelo; nudo en la nuca y dos colas.
# Es un objeto propio hijo de la cabeza (se mueve con ella) y bloqueado: reajustar la cabeza no lo borra, pero tampoco lo recoloca.
def cinta(z_frente=.153, z_nuca=.130, alto=.023, grosor=.0028, holgura=.0016, n=72, filas=4):
    d = bpy.context.evaluated_depsgraph_get(); V = []; P = []
    for ob in [o] + [D.objects[NOMBRE + s] for s in ('_pelo', '_cuero') if NOMBRE + s in D.objects]:       # superficie sobre la que se apoya: piel y casquete del pelo (no los pinchos)
        ev = ob.evaluated_get(d).data; m = ob.matrix_local if ob is not o else None; b = len(V)
        V += [(m @ v.co) if m else v.co.copy() for v in ev.vertices]; P += [[b + i for i in p.vertices] for p in ev.polygons]
    bvh = BVHTree.FromPolygons(V, P); eje = Vector((0, -.055, 0))
    def radio(a, z):
        dr = Vector((math.sin(a), -math.cos(a), 0)); h = bvh.ray_cast(eje + Vector((0, 0, z)) + dr * .4, -dr)
        return (.4 - h[3]) if h[0] is not None else .09
    pts = []; me = D.meshes.new(NOMBRE + '_cinta')
    for i in range(n):
        a = 2 * math.pi * i / n; atras = (1 - math.cos(a)) / 2; zc = z_frente + (z_nuca - z_frente) * atras; dr = Vector((math.sin(a), -math.cos(a), 0))
        rs = [radio(a, zc + alto * (f / filas - .5)) for f in range(filas + 1)]
        recta = [rs[0] + (rs[-1] - rs[0]) * f / filas for f in range(filas + 1)]; sube = max(r - q for r, q in zip(rs, recta))
        for f in range(filas + 1):                                           # la tela va tensa y plana: se inclina con la frente (recta del borde de abajo al de arriba) y se separa lo justo para no atravesar
            pts.append(eje + dr * (recta[f] + sube + holgura) + Vector((0, 0, zc + alto * (f / filas - .5))))
    Fc = [[i * (filas + 1) + f, ((i + 1) % n) * (filas + 1) + f, ((i + 1) % n) * (filas + 1) + f + 1, i * (filas + 1) + f + 1] for i in range(n) for f in range(filas)]
    # nudo y colas, en la nuca: cada cola es una tira que sale del nudo, cae y se abre hacia un lado
    nudo = eje + Vector((0, 1, 0)) * (radio(math.pi, z_nuca) + holgura + .004) + Vector((0, 0, z_nuca)); b = len(pts)
    for i in range(8):
        for j in range(5):
            th = math.pi * j / 4; ph = 2 * math.pi * i / 8
            pts.append(nudo + Vector((.011 * math.sin(th) * math.cos(ph), .007 * math.cos(th), .010 * math.sin(th) * math.sin(ph))))
    Fc += [[b + i * 5 + j, b + ((i + 1) % 8) * 5 + j, b + ((i + 1) % 8) * 5 + j + 1, b + i * 5 + j + 1] for i in range(8) for j in range(4)]
    for lado, largo, caida in ((-1, .15, .030), (-.7, .11, .070)):               # las dos colas vuelan hacia atrás y hacia la derecha del personaje
        b = len(pts); m_ = 12
        for k in range(m_ + 1):
            u = k / m_; c = nudo + Vector((lado * largo * u ** 1.15, .010 + .075 * u + .012 * math.sin(u * 5.2), -caida * u ** 1.4 + .006 * math.sin(u * 7.5 + lado)))
            an = alto * (.42 + .25 * math.sin(math.pi * u)) * (1 - .35 * u); giro = .5 * math.sin(u * 4.5 + lado)                  # la tira se retuerce un poco al caer
            for sg in (-1, 1): pts.append(c + Vector((0, math.sin(giro) * an * sg, math.cos(giro) * an * sg)))
        Fc += [[b + 2 * k, b + 2 * k + 2, b + 2 * k + 3, b + 2 * k + 1] for k in range(m_)]
    me.from_pydata(pts, [], Fc); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    me.materials.append(E['color']('MAT_Cinta_' + NOMBRE, (.52, .035, .03)))
    ob = D.objects.new(NOMBRE + '_cinta', me); col.objects.link(ob); ob.parent = o; ob['bloqueado'] = 1
    s = ob.modifiers.new('Grosor', 'SOLIDIFY'); s.thickness = grosor; s.offset = 1
    ob.modifiers.new('Subdivision', 'SUBSURF').levels = 1
    return ob
cinta(); E['montar'](o)

# el archivo de la variante solo lleva la variante (y la cámara)
mias = {x for x in D.objects if x.name.startswith(NOMBRE)} | {D.objects['CAM_orto']}
for x in [x for x in D.objects if x not in mias]: D.objects.remove(x)
for c in [c for c in D.collections if not c.all_objects and c is not col]: D.collections.remove(c)
D.orphans_purge(do_recursive=True)

sc = bpy.context.scene; sc.view_settings.view_transform = 'Standard'; cam = D.objects['CAM_orto']        # colores tal cual, sin apagar
def foto(nombre, centro, ancho, grados, res):
    an = math.radians(grados); c = Vector(centro)
    cam.location = c + Vector((math.sin(an) * 3, -math.cos(an) * 3, 0)); cam.rotation_euler = Euler((math.pi / 2, 0, an)); cam.data.ortho_scale = ancho
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = R.personaje(SALIDA, nombre); bpy.ops.render.render(write_still=True)
for tag, deg in (('frente', 0), ('tres-cuartos', -38), ('perfil', -90), ('detras', 150), ('nuca', 180)): foto(tag, (0, -.05, .06), .50, deg, (900, 900))
foto('cara', (0, -.09, .095), .22, -28, (1100, 1100))
bpy.ops.wm.save_as_mainfile(filepath=R.personaje(SALIDA, None, 'blend'), copy=True)
print('OK VARIANTE', NOMBRE, len(D.objects), 'objetos')
