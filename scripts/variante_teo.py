# Teo: personaje de prueba hecho sobre BASE-ESTILIZADA-REFINADA, sin referencia. Un chico pícaro: cara de corazón, ojos grandes verdes,
# cejas gruesas, nariz respingona, mentón marcado y pelo en capas. Usa lo propio de la refinada: formas nuevas (cara_corazon, cuencas,
# occipital, perfil_convexo, asimetria), deslizadores por parche (P_<parche>_volumen), piel animable, mofletes y estirar.
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/variante_teo.py [-- <otro_nombre_de_salida>]
#   ->  _salidas/personajes/teo/teo.blend y sus vistas: __frente, __tres-cuartos, __perfil, __cara, __expresiones, __parches
# No modifica la base: trabaja sobre lo cargado en memoria y guarda con otro nombre.
import bpy, os, sys, math
from mathutils import Vector, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rutas as R
import utilidades as PR
D = bpy.data; NOMBRE = 'VAR_Teo'; SALIDA = 'teo'; TITULO = 'Teo'
if '--' in sys.argv and sys.argv[sys.argv.index('--') + 1:]: SALIDA = R.slug(sys.argv[sys.argv.index('--') + 1])      # otro nombre de salida (p. ej. si teo.blend está abierto)
E = {}; exec(compile(D.texts['EST_reajustar.py'].as_string().replace("if __name__ == '__main__': reajustar_seleccion()", ''), 'EST_reajustar.py', 'exec'), E)
assert 'PIEZAS_ANAT' in E, 'este personaje necesita BASE-ESTILIZADA-REFINADA.blend'

FORMA = dict(cara_corazon=1.1, cara_larga=.2, craneo_ancho=.5, occipital=.7, frente_abombada=.4, cuencas=.6, perfil_convexo=.3, asimetria=.5,
             menton_punta=.6, menton_ancho=-.5, menton_proyectado=.4, mandibula_angulo=.6, pomulos_altos=.6,
             ojos_grandes=1.2, ceja_marcada=.6, nariz_larga=-.5, nariz_respingona=.9, nariz_proyectada=.3, orejas_grandes=.6,
             P_pomulos_volumen=.8, P_arco_volumen=.6, P_mejilla_volumen=-.4, P_menton_volumen=.6, P_entrecejo_volumen=.4, P_ojera_volumen=-.3)
PIEZAS = dict(ojo_radio=.022, ojo_fondo=.6, ojo_alto=.86, pupila=.5, iris=1.8, parpado=48, lagrimal=.5, pestanas=.0020, pestanas_estilo=-.4, pestanas_inf=.0006, rabillo=.15, pliegue=0,
              ceja_int=-.003, ceja_ext=.003, ceja_grosor=.007, ceja_arco=.002, ceja_largo=1.3,
              sonrisa=.004, boca_ancho=.8, labio=.0020, labio_inf=1.3, arco_cupido=.5,
              nariz_tamano=.85, nariz_alas=.9, nariz_puente=.8, nariz_punta=.6, nariz_bulbo=.3,
              pelo=14, pelo_frente=.170, pelo_grosor=.014, patillas=.6,
              oreja=.034, oreja_angulo=32, oreja_detalle=1, cuello_radio=.036, cuello_largo=.08)
COLORES = dict(Piel=(.80, .42, .26), Pelo=(.10, .035, .015), Labio=(.50, .16, .13), Iris=(.06, .22, .10))        # en lineal
# gestos de la hoja de expresiones, en este orden
GESTOS = [('neutra', {}), ('alegre', dict(alegre=1.5, guino_izq=1)), ('pícaro', dict(alegre=.5, boca_lado=1, ceja_izq=1, ceja_der=-.5, mirada_x=-.7)),
          ('sorpresa', dict(sorpresa=2, estirar=.5, ceja_izq=1, ceja_der=1)), ('enfado', dict(enfado=2, estirar=-.3, ceja_izq=-.6, ceja_der=-.6)),
          ('triste', dict(triste=1.6, mirada_z=-.6)), ('mofletes', dict(mofletes=1, ceja_izq=.6, ceja_der=.6, boca_o=.6)), ('carcajada', dict(alegre=2, mandibula=.8, parpadeo=.8, estirar=.2))]

base = D.objects['EST_cabeza']
o = base.copy(); o.data = base.data.copy(); o.name = o.data.name = NOMBRE; o['titulo'] = TITULO; o['salida'] = SALIDA; o.animation_data_clear()
col = D.collections.new('COL_Variante'); bpy.context.scene.collection.children.link(col); col.objects.link(o)
for c in [c for c in o.users_collection if c is not col]: c.objects.unlink(o)
o.parent = None; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)        # la copia hereda el montaje de la base: se suelta
kb = o.data.shape_keys.key_blocks
falta = [k for k in FORMA if k not in kb]; assert not falta, 'claves que no existen: %s' % falta
for k, v in FORMA.items(): kb[k].value = v
o['est_ver_zonas'] = 0; o['est_planos'] = 0; o['est_piezas'] = 0
for k, v in PIEZAS.items(): o['est_' + k] = type(o['est_' + k])(v)
for k in [k for k in o.keys() if k.startswith('expr_')]: o[k] = 0.0
for k, v in COLORES.items(): E['color']('MAT_%s_%s' % (k, NOMBRE), v)
E['construir'](o); E['montar'](o)

mias = {x for x in D.objects if x.name.startswith(NOMBRE)} | {D.objects['CAM_orto']}
for x in [x for x in D.objects if x not in mias]: D.objects.remove(x)
for c in [c for c in D.collections if not c.all_objects and c is not col]: D.collections.remove(c)
D.orphans_purge(do_recursive=True)

sc = bpy.context.scene; sc.view_settings.view_transform = 'Standard'; cam = D.objects['CAM_orto']
def foto(ruta, centro, ancho, grados, res):
    an = math.radians(grados); c = Vector(centro)
    cam.location = c + Vector((math.sin(an) * 3, -math.cos(an) * 3, 0)); cam.rotation_euler = Euler((math.pi / 2, 0, an)); cam.data.ortho_scale = ancho
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = ruta; bpy.ops.render.render(write_still=True); return ruta
def pon(**kw):
    for k in [k for k in o.keys() if k.startswith('expr_')]: o[k] = float(kw.get(k[5:], 0))
    for x in D.objects: x.update_tag()
    bpy.context.view_layer.update()
for tag, deg in (('frente', 0), ('tres-cuartos', -38), ('perfil', -90)): foto(R.personaje(SALIDA, tag), (0, -.05, .06), .44, deg, (900, 900))
foto(R.personaje(SALIDA, 'cara'), (0, -.09, .085), .22, -20, (1100, 1100))
hojas = []
for i, (nombre, kw) in enumerate(GESTOS): pon(**kw); hojas.append(foto(R.tmp('teo_gesto_%d.png' % i), (0, -.07, .085), .30, -18, (520, 520)))
pon(); PR.hoja(hojas, 4, R.personaje(SALIDA, 'expresiones'))
# el mismo personaje con el mapa anatómico de parches a la vista y sin pelo, para ver cómo queda la construcción
o['est_piezas'] = 1; E['construir'](o)
pelo = [x for x in D.objects if x.name.endswith(('_pelo', '_mechones', '_cuero', '_patillas'))]
for x in pelo: x.hide_render = True
PR.hoja([foto(R.tmp('teo_parches_%d.png' % g), (0, -.05, .085), .28, g, (700, 700)) for g in (0, -40, -90)], 3, R.personaje(SALIDA, 'parches'))
for x in pelo: x.hide_render = False
o['est_piezas'] = 0; E['construir'](o)
bpy.ops.wm.save_as_mainfile(filepath=R.personaje(SALIDA, None, 'blend'), copy=True)
print('OK VARIANTE', NOMBRE, len(o.data.vertices), 'vértices en la jaula ·', len(D.objects), 'objetos · gestos de la hoja:', ', '.join(n for n, _ in GESTOS))
