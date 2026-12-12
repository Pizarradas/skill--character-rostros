# Variante de BASE-ESTILIZADA: chica rubia, joven, guapa y con aire macarra y salvaje. Los rasgos siguen la referencia _ref/rubia_macarra_1.png
# (una foto; de ella se toman los rasgos, no el color del pelo: el personaje sigue siendo rubio).
# Lo que se ve en la referencia:
#   - cara ovalada algo larga, de mandíbula ancha y angulosa, pómulos marcados, mentón firme y frente alta;
#   - ojos claros, gris azulado, entornados por la risa, muy perfilados de negro y con sombra oscura: mirada intensa;
#   - cejas oscuras, finas, altas y en arco quebrado;
#   - nariz recta, mediana, de base algo ancha;
#   - boca grande: sonrisa abierta que enseña los dientes de arriba, labios finos pintados de rojo;
#   - pelo recogido en un moño alto deshecho, con mechones sueltos que cruzan la frente y caen largos a los dos lados de la cara;
#   - aros grandes y finos en las orejas, gargantilla de cinta gris ceñida al cuello.
# Propio del personaje (no está en la referencia): pelo rubio, ojos de forma felina (rasgados, bajos y con lagrimal afilado), ojeras, aro en la nariz, tirita en la mejilla, una ceja levantada y la sonrisa algo ladeada.
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA.blend -P scripts/variante_rubia_macarra.py
#   ->  _salidas/personajes/rubia_macarra/rubia_macarra.blend y sus vistas (__frente, __tres-cuartos, __perfil, __detras, __cara, __cara-perfil, __nariz, __nariz-frente, __ojos)
# No modifica BASE-ESTILIZADA.blend: trabaja sobre lo cargado en memoria y guarda con otro nombre.
import bpy, bmesh, os, sys, math
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rutas as R
D = bpy.data; NOMBRE = 'VAR_Rubia'; SALIDA = 'rubia_macarra'        # NOMBRE: objeto en Blender · SALIDA: nombre de los archivos
E = {}; exec(compile(D.texts['EST_reajustar.py'].as_string().replace("if __name__ == '__main__': reajustar_seleccion()", ''), 'EST_reajustar.py', 'exec'), E)

FORMA = dict(cara_larga=.1, craneo_ancho=.2, femenino=.9, frente_alta=.3,
             menton_punta=.3, menton_redondo=.3, menton_ancho=-.2, menton_proyectado=.4, mandibula_ancha=.5, mandibula_angulo=.9,
             pomulos_altos=.9, pomulos_marcados=1.1, mejillas_llenas=-.2, ceja_marcada=-.3,
             ojos_grandes=1.3, ojos_separados=.2, ojos_rasgados=1.4,
             nariz_larga=-.6, nariz_ancha=.1, nariz_proyectada=-.4, nariz_respingona=.5, M_Nariz_tamano=-.5,
             labios_gruesos=-.2, boca_ancha=.4)
PIEZAS = dict(ojo_radio=.0240, ojo_fondo=.6, ojo_alto=.70, pupila=.38, iris=1.95, parpado=54, pliegue=8, lagrimal=.8, pestanas=.0038, rabillo=1.,
              ceja_int=-.0040, ceja_ext=.0048, ceja_grosor=.0034, ceja_arco=.0065, ceja_largo=1.4,
              sonrisa=.008, boca_abierta=.007, boca_ancho=.95, labio=.0019, labio_inf=1.3, arco_cupido=.6, dientes=1,
              nariz_tamano=.78, nariz_alas=1.0, nariz_puente=.72, nariz_punta=.3, nariz_bulbo=.0, nariz_arco=-.1,
              pelo=5, pelo_largo=1.0, pelo_frente=.172, pelo_grosor=.016,
              oreja=.031, oreja_detalle=1, oreja_angulo=22, cuello_radio=.029, cuello_largo=.07)
# colores en lineal (Blender y three.js los muestran más claros): piel clara, pelo rubio dorado, labio rojo, iris gris azulado claro
COLORES = dict(Piel=(1.0, .72, .58), Pelo=(1.0, .64, .26), Labio=(.60, .035, .045), Iris=(.40, .58, .68))
GESTO = dict(boca_lado=.35, ceja_izq=.5, ceja_der=-.2, enfado=.25)      # la pose con la que se guarda: sonrisa algo ladeada, una ceja arriba y el ceño un poco cerrado

# Peinado propio: moño alto deshecho. Sustituye en memoria al moño de la base (5) y, una vez construido, el pelo se bloquea:
# EST_reajustar.py dentro del .blend no conoce este peinado y, sin el bloqueo, lo cambiaría por el moño de serie.
def _mono_deshecho():
    def azar(a, b): return math.sin(a * 12.9898 + b * 78.233) * 43758.5453 % 1
    M = [dict(p=[(158, .10, .018), (164, .22, .050), (170, .36, .018)], w=.036, g=.034)]                                    # el moño, alto y algo ladeado
    for k, a in enumerate((60, 110, 150, 200, 250, 300, 20)):                                                                # puntas que escapan del moño
        r = azar(k, 3); M.append(dict(p=[(162, .22, .040), (162 + (a - 162) * .2, .19, .066), (162 + (a - 162) * .5, .15 + .10 * r, .082 + .02 * r)], w=.0085, g=.005, llama=True))
    M += [dict(p=[(-8, .56, .004), (-26, .84, .010), (-42, 1.02, .015), (-54, 1.24, .013), (-60, 1.60, .011), (-63, 1.98, .009)], w=.0135, g=.006, llama=True),   # mechón largo que cae por un lado de la cara
          dict(p=[(12, .60, .004), (32, .87, .010), (48, 1.04, .014), (58, 1.28, .012), (63, 1.72, .010)], w=.0125, g=.0055, llama=True),                         # y por el otro, más corto
          dict(p=[(-4, .62, .004), (8, .86, .009), (20, 1.00, .013), (27, 1.13, .012)], w=.0085, g=.0045, llama=True),                                           # dos mechas cruzan la frente
          dict(p=[(4, .70, .004), (-9, .90, .008), (-18, 1.05, .012)], w=.0075, g=.004, llama=True),
          dict(p=[(80, .74, .004), (82, .98, .007), (84, 1.26, .009), (86, 1.56, .007)], w=.0075, g=.0045, par=True, punta=True, fino=True),                              # delante de la oreja
          dict(p=[(158, .84, .004), (161, 1.04, .007), (165, 1.30, .008)], w=.0085, g=.0045, par=True, punta=True, fino=True),                                            # pelillos de la nuca
          dict(p=[(178, .86, .004), (180, 1.08, .007), (176, 1.36, .008)], w=.0085, g=.0045, punta=True, fino=True)]
    return dict(nombre='mono_deshecho', grosor=.45, linea=lambda F: E['_linea'](F, patilla=.118, nuca=.066), mechones=M)
E['PEINADOS'][5] = _mono_deshecho()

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
# cejas más oscuras que el pelo (rubio oscuro): material propio. Reajustar la cabeza les devuelve el del pelo; volver a asignarlo después
D.objects[NOMBRE + '_cejas'].data.materials[0] = E['color']('MAT_Cejas_' + NOMBRE, (.085, .045, .025))
# sombra de ojos oscura: el párpado lleva material propio en vez de la piel (lo mismo: reajustar la cabeza se lo quita)
D.objects[NOMBRE + '_parpados'].data.materials[0] = E['color']('MAT_Sombra_' + NOMBRE, (.42, .26, .26))
for s_ in ('_pelo', '_cuero', '_mechones'):
    if NOMBRE + s_ in D.objects: D.objects[NOMBRE + s_]['bloqueado'] = 1          # peinado propio: que reajustar no lo sustituya


def _malla(nombre, V, F, material, padre):
    """Accesorio: objeto propio, hijo de `padre` (se mueve con él) y bloqueado (reajustar la cabeza no lo borra, pero tampoco lo recoloca)."""
    me = D.meshes.new(nombre); me.from_pydata(V, [], F); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    me.materials.append(material); ob = D.objects.new(nombre, me); col.objects.link(ob); ob.parent = padre; ob['bloqueado'] = 1
    return ob

def _evaluada(ob, local=True):
    """Vértices y caras de un objeto con sus modificadores, en el espacio de la cabeza (local) o del mundo."""
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; m = ob.matrix_local if local else ob.matrix_world
    return [m @ v.co for v in ev.vertices], [list(p.vertices) for p in ev.polygons]

def _metal(nombre, c):
    m = E['color'](nombre, c); b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
    if b: b.inputs['Metallic'].default_value = .55; b.inputs['Roughness'].default_value = .3      # metal moderado: en la página three.js no hay entorno que reflejar y con .9 sale negro
    m.metallic = .55; m.roughness = .3; return m

def _aro(V, F, c, eu, ez, radio, hilo, nm=40, nh=8):
    en = eu.cross(ez); b0 = len(V)
    for i in range(nm):
        fi = 2 * math.pi * i / nm; rd = eu * math.cos(fi) + ez * math.sin(fi)
        for k in range(nh):
            th = 2 * math.pi * k / nh; V.append(c + rd * (radio + hilo * math.cos(th)) + en * (hilo * math.sin(th)))
    F += [[b0 + i * nh + k, b0 + ((i + 1) % nm) * nh + k, b0 + ((i + 1) % nm) * nh + (k + 1) % nh, b0 + i * nh + (k + 1) % nh] for i in range(nm) for k in range(nh)]

def aros(radio=.024, hilo=.0012, giro=58, fuera=.008):
    """Aros grandes y finos de plata colgados de los dos lóbulos, girados para que se vean de frente."""
    pts, _ = _evaluada(D.objects[NOMBRE + '_orejas']); V = []; F = []
    for sg in (1, -1):
        lado = [q for q in pts if q.x * sg > 0]; zmin = min(q.z for q in lado); bajos = [q for q in lado if q.z < zmin + .004]
        lob = sum(bajos, Vector()) / len(bajos); a = math.radians(giro) * sg
        _aro(V, F, lob + Vector((sg * fuera, -.004, -radio + .0035)), Vector((math.sin(a), -math.cos(a), 0)), Vector((0, 0, 1)), radio, hilo, nm=56)
    return _malla(NOMBRE + '_aros', V, F, _metal('MAT_Plata_' + NOMBRE, (.80, .80, .82)), o)

def aro_nariz(radio=.0040, hilo=.00075, adelante=.0024):
    """Aro de plata en la aleta derecha de la nariz del personaje (x < 0). Rodea el borde de la aleta: media vuelta por fuera, a la vista,
    y media por dentro de la fosa. Se mide la aleta por rayos (punto más lateral y borde de abajo); colocado a ojo quedaba hundido en la nariz."""
    V0, P0 = _evaluada(D.objects[NOMBRE + '_nariz']); bvh = BVHTree.FromPolygons(V0, P0); zmin = min(q.z for q in V0)
    ala = min((q for q in V0 if q.z < zmin + .0045), key=lambda q: q.x)                             # punto más lateral de la aleta: ahí la aleta se une a la mejilla
    y = ala.y - adelante                                                                             # el aro va más adelante, donde la aleta ya está despegada de la cara
    zb = min(q.z for q in V0 if abs(q.x - ala.x) < .004 and abs(q.y - y) < .003)                     # borde de abajo de la aleta a esa profundidad
    h = bvh.ray_cast(Vector((-.2, y, zb + radio * .5)), Vector((1, 0, 0))); xs = h[0].x if h[0] is not None else ala.x          # cara lateral de la aleta
    c = Vector((xs - radio * .15, y, zb + radio * .62)); V = []; F = []                              # centro en la pared de la aleta: medio aro por fuera, a la vista, y medio dentro de la fosa
    _aro(V, F, c, Vector((1, 0, 0)), Vector((0, 0, 1)), radio, hilo, nm=40)                             # plano frontal: de frente se ve el círculo entero
    return _malla(NOMBRE + '_aro_nariz', V, F, _metal('MAT_Plata_' + NOMBRE, (.80, .80, .82)), o)

def ojeras(hueco=-.0042, alto=.0060, n=16, m=4):
    """Ojeras: media luna oscura bajo cada ojo, apoyada en la piel y siguiendo el borde de abajo del párpado.
    `hueco` es negativo porque el contorno de la malla del párpado va escondido bajo la piel, unos 4 mm por debajo del borde que se ve."""
    pts, _ = _evaluada(D.objects[NOMBRE + '_parpados']); d = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(d).data
    bvh = BVHTree.FromPolygons([v.co.copy() for v in ev.vertices], [list(p.vertices) for p in ev.polygons]); V = []; F = []
    for sg in (1, -1):
        lado = [q for q in pts if q.x * sg > 0]; xs = [q.x for q in lado]; cx = (min(xs) + max(xs)) / 2; hw = (max(xs) - min(xs)) / 2; b0 = len(V)
        def borde(x):                                                                                # z del borde de abajo del párpado en esa x
            return min(q.z for q in lado if abs(q.x - x) < hw * .12)
        for i in range(n + 1):
            u = i / n * 2 - 1; x = cx + (u * .78 - .06 * sg) * hw; zc = borde(x) - hueco; g = alto * (1 - u * u) ** .55 + .0002      # algo cargada hacia el lagrimal
            for k in range(m + 1):
                z = zc - g * k / m; h = bvh.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
                V.append(h[0] + h[1].normalized() * .0005 if h[0] is not None else Vector((x, -.1, z)))
        F += [[b0 + i * (m + 1) + k, b0 + (i + 1) * (m + 1) + k, b0 + (i + 1) * (m + 1) + k + 1, b0 + i * (m + 1) + k + 1] for i in range(n) for k in range(m)]
    return _malla(NOMBRE + '_ojeras', V, F, E['color']('MAT_Ojera_' + NOMBRE, (.52, .30, .34)), o)

def tirita(centro=(.040, .072), largo=.030, ancho=.0095, giro=-18, nu=14, nv=4):
    """Tirita en la mejilla izquierda del personaje: una tira que se apoya en la piel. `centro` es (x, z) visto de frente."""
    V0, P0 = _evaluada(o); V0 = [v.co.copy() for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]
    bvh = BVHTree.FromPolygons(V0, P0)
    h = bvh.ray_cast(Vector((centro[0], -.5, centro[1])), Vector((0, 1, 0))); assert h[0] is not None, 'la tirita no encuentra la mejilla'
    c, n = h[0], h[1].normalized(); a = math.radians(giro)
    eu = Vector((0, 0, 1)).cross(n).normalized(); ev = n.cross(eu); eu, ev = eu * math.cos(a) + ev * math.sin(a), ev * math.cos(a) - eu * math.sin(a)
    V = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            u = (i / nu - .5) * largo; v = (j / nv - .5) * ancho
            v *= 1 if abs(u) < largo * .5 - ancho * .5 else .72 if i in (0, nu) else .93                    # puntas redondeadas
            q = bvh.ray_cast(c + eu * u + ev * v + n * .03, -n); p = q[0] if q[0] is not None else c + eu * u + ev * v
            V.append(p + (q[1].normalized() if q[0] is not None else n) * .0007)
    F = [[i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1] for i in range(nu) for j in range(nv)]
    ob = _malla(NOMBRE + '_tirita', V, F, E['color']('MAT_Tirita_' + NOMBRE, (.90, .62, .42)), o)
    s = ob.modifiers.new('Grosor', 'SOLIDIFY'); s.thickness = .0007; s.offset = 1
    return ob

def gargantilla(altura=.55, alto=.015, grosor=.0016, holgura=.0006, n=48, filas=2):
    """Gargantilla gris oscuro: cinta ceñida al cuello, hija del cuello (no gira con la cabeza). `altura`: 0 base del cuello, 1 arriba, sobre el tramo visible."""
    cu = D.objects.get(NOMBRE + '_cuello')
    if cu is None: return None
    V0, P0 = _evaluada(cu, local=False); bvh = BVHTree.FromPolygons(V0, P0)
    zs = [v.z for v in V0]; z0 = min(zs); z1 = min(max(zs), 0.0); zc = z0 + (z1 - z0) * altura            # por encima de z = 0 el cuello queda dentro de la cabeza
    cerca = [v for v in V0 if abs(v.z - zc) < .012] or V0; eje = Vector((sum(v.x for v in cerca) / len(cerca), sum(v.y for v in cerca) / len(cerca), 0))
    V = []
    for i in range(n):
        a = 2 * math.pi * i / n; dr = Vector((math.sin(a), -math.cos(a), 0))
        for f in range(filas + 1):
            z = zc + alto * (f / filas - .5); h = bvh.ray_cast(eje + Vector((0, 0, z)) + dr * .3, -dr)
            V.append(eje + dr * ((.3 - h[3]) if h[0] is not None else .03) + dr * holgura + Vector((0, 0, z)))
    F = [[i * (filas + 1) + f, ((i + 1) % n) * (filas + 1) + f, ((i + 1) % n) * (filas + 1) + f + 1, i * (filas + 1) + f + 1] for i in range(n) for f in range(filas)]
    inv = cu.matrix_world.inverted(); ob = _malla(NOMBRE + '_gargantilla', [inv @ v for v in V], F, E['color']('MAT_Gargantilla_' + NOMBRE, (.07, .07, .085)), cu)
    s = ob.modifiers.new('Grosor', 'SOLIDIFY'); s.thickness = grosor; s.offset = 1
    return ob

aros(); aro_nariz(); ojeras(); tirita(); E['montar'](o); gargantilla()
for k, v in GESTO.items(): o['expr_' + k] = float(v)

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
for tag, deg in (('frente', 0), ('tres-cuartos', -38), ('perfil', -90), ('detras', 150)): foto(tag, (0, -.05, .075), .50, deg, (900, 900))
foto('cara', (0, -.09, .085), .21, -20, (1100, 1100))
foto('cara-perfil', (0, -.09, .085), .21, 90, (1100, 1100))
foto('nariz', (-.01, -.12, .07), .07, 25, (900, 900))
foto('nariz-frente', (-.01, -.12, .07), .06, 0, (900, 900))
foto('ojos', (0, -.09, .112), .15, -14, (1500, 750))          # perfil de cerca, por el lado de la tirita
bpy.ops.wm.save_as_mainfile(filepath=R.personaje(SALIDA, None, 'blend'), copy=True)
print('OK VARIANTE', NOMBRE, len(D.objects), 'objetos')
