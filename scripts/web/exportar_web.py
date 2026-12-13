# PÁGINA THREE.JS DE UN PERSONAJE de BASE-ESTILIZADA-REFINADA: exporta la cabeza con su montaje y sus controles a GLB y lo mete, junto con el visor,
# en una página suelta que se abre con doble clic.
# Uso (desde la raíz del proyecto):  blender -b <archivo.blend> -P scripts/web/exportar_web.py -- <objeto> [título] [nombre_de_salida]
#   blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/web/exportar_web.py -- REP_Priya Priya priya
# Un personaje hecho con scripts/variante_*.py ya lleva su nombre propio y su carpeta (TITULO y SALIDA del guion): basta con  -- <objeto>
#   ->  _salidas/web/priya/priya.html y priya.glb, y rehace el índice _salidas/web/PERSONAJES.html
# La página (plantilla.html) va sobre SYX: la monta pagina.py, que también sirve suelto para rehacerla sin exportar de nuevo.
# No guarda el .blend: lo que hornea se queda en memoria. El visor (visor.min.js) ya viene compilado; solo hay que recompilarlo
# si se cambia main.js o la versión de SYX:  cd scripts/web && npm install && npm run build
#
# El exportador glTF no aplica modificadores en mallas con claves: por eso aquí se evalúa cada malla y se hornea cada clave animable a 1.
import bpy, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
import rutas as R, pagina

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not arg: raise SystemExit('Falta el objeto: blender -b <archivo.blend> -P scripts/web/exportar_web.py -- <objeto> [título] [nombre_de_salida]')
N = arg[0]; D = bpy.data
if N not in D.objects or not D.objects[N].get('est_base'):
    raise SystemExit('%r no es una cabeza de BASE-ESTILIZADA-REFINADA. Cabezas de este archivo: %s' % (N, ', '.join(sorted(o.name for o in D.objects if o.get('est_base')))))
o = D.objects[N]
# título y carpeta: los del comando o, si faltan, los que el guion del personaje dejó en la cabeza (propiedades 'titulo' y 'salida')
TITULO = arg[1] if len(arg) > 1 else o.get('titulo') or N.split('_', 1)[-1]; SALIDA = arg[2] if len(arg) > 2 else o.get('salida') or R.slug(TITULO)
if not (o.parent and o.parent.parent): raise SystemExit('%r no tiene montaje (raíz -> giro -> cabeza): ejecuta montar(o) de EST_reajustar.py' % N)
raiz = o.parent.parent; fam = [raiz] + list(raiz.children_recursive); ANIM_CABEZA = ('mandibula_abre', 'mandibula_sorpresa')
def dg(): bpy.context.view_layer.update(); return bpy.context.evaluated_depsgraph_get()
tot = 0
for ob in [x for x in fam if x.type == 'MESH']:
    sk = ob.data.shape_keys; claves = []
    if sk:
        if sk.animation_data:
            for fc in list(sk.animation_data.drivers): sk.animation_data.drivers.remove(fc)
        claves = [k for k in sk.key_blocks[1:] if ob is not o or k.name in ANIM_CABEZA or k.name.startswith('piel_')]       # de la cabeza solo viajan las claves animables (mandíbula y, en la refinada, la piel); su forma va horneada
        for k in claves: k.slider_min = min(k.slider_min, 0); k.slider_max = max(k.slider_max, 1); k.value = 0
    ob.data.update_tag(); d = dg(); nueva = D.meshes.new_from_object(ob.evaluated_get(d)); formas = {}
    for k in claves:
        k.value = 1; ob.data.update_tag(); d = dg(); ev = ob.evaluated_get(d).data
        assert len(ev.vertices) == len(nueva.vertices), (ob.name, k.name); co = [0.] * (3 * len(ev.vertices)); ev.vertices.foreach_get('co', co); formas[k.name] = co; k.value = 0
    ob.modifiers.clear()
    if sk: ob.shape_key_clear()
    ob.data = nueva; nueva.name = ob.name
    if formas:
        ob.shape_key_add(name='Basis')
        for nm, co in formas.items(): s = ob.shape_key_add(name=nm); s.data.foreach_set('co', co); s.value = 0
    tot += len(nueva.polygons); print('EXP', ob.name, len(nueva.vertices), 'vertices', len(nueva.polygons), 'caras', list(formas))
raiz.location = (0, 0, 0)
for x in D.objects: x.select_set(x in fam)
bpy.context.view_layer.objects.active = raiz
glb = R.web(SALIDA, None, 'glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_apply=False, export_morph=True, export_morph_normal=True, export_animations=False, export_yup=True, export_cameras=False, export_lights=False)

html = pagina.montar(SALIDA, TITULO, N, tot); pagina.capturar(SALIDA); pagina.indice()
print('OK WEB', N, tot, 'caras', os.path.getsize(glb), 'bytes de GLB ->', html)
