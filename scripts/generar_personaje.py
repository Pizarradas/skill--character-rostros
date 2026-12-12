import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utilidades as PR

# PERSONAJE a partir de BASE-MAESTRA: fija un juego de deslizadores en la cabeza y el busto y guarda un archivo propio.
# Uso (desde la raíz del proyecto):  blender -b BASE-MAESTRA.blend -P scripts/generar_personaje.py -- chica_gato
#   ->  _salidas/personajes/chica_gato/chica_gato.blend y chica_gato__lamina.png   (sin nombre: personaje_24)
# Personaje nuevo: añadir una entrada a PERSONAJES; la clave es el nombre (minúsculas_con_guion_bajo).
PERSONAJES = {
 # mujer estilizada de unos 24 años: planos suavizados, cara en triángulo suave, ojos grandes, nariz pequeña, cuello fino
 'personaje_24': (dict(femenino=.8, suave=1.0, G_triangulo=.35, craneo_alto=.2, pomulos=.6, mejillas=.3, mandibula_ancha=-.3, menton_ancho=-.2,
              ojos_grandes=.4, ojos_rasgados=.5, nariz_respingona=.6, nariz_proyectada=-.2, labios_gruesos=.3,
              Z_ojo_tamano=.3, Z_nariz_tamano=-.25, Z_boca_volumen=.3, Z_ceja_altura=.4, Z_oreja_tamano=-.3),
                  dict(cuello_grueso=-.5, cuello_largo=.2, hombros_anchos=-.4), -38, 3),
 # ref _ref/chica_gato.png: cara redonda y plana de ilustración, mejillas llenas, mentón pequeño y afilado, ojos grandes separados y rasgados,
 # nariz mínima de puente bajo, boca pequeña
 'chica_gato': (dict(femenino=.9, suave=.8, G_cara_plana=.35, cara_ancha=.5, cara_larga=-.5, craneo_ancho=.3, craneo_alto=.3, mejillas=.9,
                     mandibula_ancha=-.4, menton_ancho=-.7, ojos_grandes=.7, ojos_separados=.4, ojos_rasgados=.9, puente_alto=-.5,
                     nariz_respingona=.8, nariz_larga=-.4, nariz_ancha=-.3, boca_ancha=-.9, ceja_marcada=-.6,
                     Z_ojo_tamano=.5, Z_nariz_tamano=-.3, Z_boca_tamano=-.6, Z_mejilla_volumen=.6, Z_menton_tamano=-.5, Z_frente_volumen=.4),
                dict(cuello_grueso=-.6, cuello_largo=.1, hombros_anchos=-.5), 40, 14)}
NOMBRE = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'personaje_24'
CABEZA, BUSTO, GIRO, ELEV = PERSONAJES[NOMBRE]

def main():
    cab = bpy.data.objects['BASE_cabeza']; bus = bpy.data.objects['BASE_busto']
    for ob, vals in ((cab, CABEZA), (bus, BUSTO)):
        kb = ob.data.shape_keys.key_blocks; falta = [k for k in vals if k not in kb]
        assert not falta, falta
        for k in kb[1:]: k.value = vals.get(k.name, 0.0)
    cab.name = cab.data.name = NOMBRE+'_cabeza'; bus.name = bus.data.name = NOMBRE+'_busto'; cab.users_collection[0].name = 'COL_'+NOMBRE
    sc, cam = PR.escena_wb((560, 700)); cam.data.ortho_scale = .44; sh = sc.display.shading; paths = []
    for tag, deg, el, modo in (('f', 0, 3, 'SINGLE'), ('q', GIRO, ELEV, 'SINGLE'), ('s', -90, 3, 'SINGLE'), ('z', GIRO, ELEV, 'TEXTURE')):
        sh.color_type = modo; sh.light = 'MATCAP' if modo == 'SINGLE' else 'STUDIO'; PR.mirar(cam, deg, el, (0, -.06, .05))
        sc.render.filepath = os.path.join(PR.TMP, '%s_%s.png' % (NOMBRE, tag)); bpy.ops.render.render(write_still=True); paths.append(sc.render.filepath)
    PR.hoja(paths, 4, PR.R.personaje(NOMBRE, 'lamina'))
    bpy.ops.wm.save_as_mainfile(filepath=PR.R.personaje(NOMBRE, None, 'blend')); print('OK', NOMBRE)

if __name__ == '__main__': main()
