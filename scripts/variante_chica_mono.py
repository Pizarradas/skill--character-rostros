# Chica del moño: personaje sobre BASE-ESTILIZADA-REFINADA con parecido a los bocetos a lápiz de _ref/nina_mono_bocetos.png (cuatro cabezas de
# la misma niña: de frente, de perfil y dos de tres cuartos). Lo que se lee en ellos, de lo grande a lo pequeño:
#   - cabeza muy grande sobre un cuello fino y largo; cráneo redondo y ancho, frente alta y abombada;
#   - cara de corazón: ancha a la altura de los ojos, mejillas llenas y un mentón pequeño y en punta;
#   - ojos enormes, redondos, separados y bajos, con el iris grande y la pestaña de arriba marcada con un rabillo corto;
#   - cejas cortas y finas, bajas por dentro (ceño de desconfianza);
#   - nariz mínima, respingona, casi un botón (nariz de malla con la raíz baja, est_nariz_raiz: el usuario no quiere la nariz de bola); boca pequeña y carnosa, de morritos;
#   - orejas grandes, despegadas y bajas;
#   - pelo recogido hacia atrás con la frente despejada y un moño alto (peinado 5).
# No se ha intentado: las gafas de aviador sobre la cabeza, el pendiente y el pelo suelto de los dos bocetos de arriba.
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/variante_chica_mono.py [-- <otro_nombre_de_salida>]
#   ->  _salidas/personajes/chica_mono/chica_mono.blend y sus vistas: __frente, __tres-cuartos, __perfil, __cara, __cara-perfil, __expresiones, __parches
# No modifica la base: trabaja sobre lo cargado en memoria y guarda con otro nombre.
import bpy, os, sys, math
from mathutils import Vector, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rutas as R
import utilidades as PR
D = bpy.data; NOMBRE = 'VAR_ChicaMono'; SALIDA = 'chica_mono'; TITULO = 'Noa'
if '--' in sys.argv and sys.argv[sys.argv.index('--') + 1:]: SALIDA = R.slug(sys.argv[sys.argv.index('--') + 1])      # otro nombre de salida (p. ej. si el .blend está abierto)
E = {}; exec(compile(D.texts['EST_reajustar.py'].as_string().replace("if __name__ == '__main__': reajustar_seleccion()", ''), 'EST_reajustar.py', 'exec'), E)
assert 'PIEZAS_ANAT' in E, 'este personaje necesita BASE-ESTILIZADA-REFINADA.blend'

FORMA = dict(cara_corazon=1.3, craneo_ancho=.9, craneo_alto=.5, occipital=.5, frente_alta=.5, frente_abombada=.7, frente_ancha=.4, cara_larga=-.5,
             mejillas_llenas=.7, menton_punta=.35, menton_redondo=.8, menton_ancho=-.7, menton_largo=-.3, femenino=.8,
             ojos_grandes=1.5, ojos_separados=-.4, cuencas=.8, nariz_larga=-1.2, nariz_ancha=-.5, nariz_respingona=.3, nariz_proyectada=-.2,
             labios_gruesos=.9, boca_ancha=-1., orejas_grandes=.3, menton_proyectado=.3, P_mejilla_volumen=.5)
PIEZAS = dict(ojo_radio=.0255, ojo_fondo=.48, ojo_alto=.95, pupila=.5, iris=1.9, parpado=44, pliegue=6, lagrimal=.4,
              pestanas=.0026, pestanas_estilo=.6, pestanas_inf=.0005, rabillo=.4,
              ceja_int=-.007, ceja_ext=-.002, ceja_grosor=.004, ceja_arco=.003, ceja_largo=.85,
              sonrisa=-.001, boca_ancho=.44, labio=.0023, labio_inf=1.4, arco_cupido=.8, labio_volumen_sup=1.2, labio_volumen_inf=1.3,
              nariz_tamano=.62, nariz_raiz=.65, nariz_arco=-1., nariz_alas=.72, nariz_puente=.6, nariz_punta=.4, nariz_bulbo=.9,
              pelo=5, pelo_frente=.172, pelo_grosor=.020, pelo_nuca=-.028, pelo_lados=-.009,
              oreja=.025, oreja_angulo=34, oreja_detalle=1, oreja_lobulo=1., oreja_altura=.003, cuello_radio=.024, cuello_largo=.085)
COLORES = dict(Piel=(.88, .50, .34), Pelo=(.22, .06, .025), Labio=(.62, .20, .20), Iris=(.16, .09, .03))        # en lineal
# gestos de la hoja de expresiones, en este orden: los de los bocetos (ceño, morritos, desconfianza) y los de siempre
GESTOS = [('neutra', {}), ('ceño', dict(enfado=1.5, ceja_izq=-.6, ceja_der=-.6)), ('morritos', dict(boca_o=.8, mofletes=.6, ceja_izq=-.3, ceja_der=.6)),
          ('desconfianza', dict(enfado=.8, mirada_x=.8, boca_lado=-.6, ceja_izq=.8, ceja_der=-.6)), ('sorpresa', dict(sorpresa=2, estirar=.5, ceja_izq=1, ceja_der=1)),
          ('alegre', dict(alegre=1.5)), ('triste', dict(triste=1.6, mirada_z=-.6)), ('carcajada', dict(alegre=2, mandibula=.8, parpadeo=.8, estirar=.2))]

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
foto(R.personaje(SALIDA, 'detras'), (0, -.05, .06), .44, -150, (900, 900))
foto(R.personaje(SALIDA, 'cara'), (0, -.09, .085), .22, -20, (1100, 1100)); foto(R.personaje(SALIDA, 'cara-perfil'), (0, -.07, .085), .24, -90, (1100, 1100))
hojas = []
for i, (nombre, kw) in enumerate(GESTOS): pon(**kw); hojas.append(foto(R.tmp('%s_gesto_%d.png' % (SALIDA, i)), (0, -.07, .085), .30, -18, (520, 520)))
pon(); PR.hoja(hojas, 4, R.personaje(SALIDA, 'expresiones'))
# el mismo personaje con el mapa anatómico de parches a la vista y sin pelo, para ver cómo queda la construcción
o['est_piezas'] = 1; E['construir'](o)
pelo = [x for x in D.objects if x.name.endswith(('_pelo', '_mechones', '_cuero', '_patillas'))]
for x in pelo: x.hide_render = True
PR.hoja([foto(R.tmp('%s_parches_%d.png' % (SALIDA, g)), (0, -.05, .085), .28, g, (700, 700)) for g in (0, -40, -90)], 3, R.personaje(SALIDA, 'parches'))
for x in pelo: x.hide_render = False
o['est_piezas'] = 0; E['construir'](o)
bpy.ops.wm.save_as_mainfile(filepath=R.personaje(SALIDA, None, 'blend'), copy=True)
print('OK VARIANTE', NOMBRE, len(o.data.vertices), 'vértices en la jaula ·', len(D.objects), 'objetos · gestos de la hoja:', ', '.join(n for n, _ in GESTOS))
