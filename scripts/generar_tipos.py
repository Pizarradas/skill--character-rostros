import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utilidades as PR

# TIPOS DE ROSTRO sobre BASE-MAESTRA.blend: una copia de la cabeza por tipo, con los deslizadores vivos.
# Uso (desde la raíz del proyecto):  blender -b BASE-MAESTRA.blend -P scripts/generar_tipos.py
#   ->  _salidas/tipos/TIPOS-MAESTRA.blend y TIPOS-MAESTRA__lamina.png
TIPOS = [
 ('F1_Clasica', .86, dict(femenino=1.2, suave=1.2, G_triangulo=.4, pomulos=.6, nariz_respingona=1, ojos_rasgados=.6, Z_boca_volumen=.6, Z_mandibula_tamano=-.5, Z_ceja_altura=.6)),
 ('F2_Angulosa', .82, dict(femenino=.8, suave=.6, G_triangulo=.9, G_alargar=.4, pomulos=1.8, mejillas=-1, menton_largo=.6, ojos_rasgados=1.5, cara_larga=.5, Z_pomulo_volumen=1, Z_boca_tamano=.8,
                           Z_mejilla_volumen=-.8, Z_menton_tamano=-.6)),
 ('F3_Redonda', .90, dict(femenino=1.0, suave=1.5, G_cara_plana=.5, mejillas=1.4, cara_larga=-1.2, cara_ancha=1, menton_largo=-1, nariz_larga=-1, nariz_respingona=1.2,
                          Z_ojo_tamano=1.2, Z_mejilla_volumen=1.2, Z_nariz_tamano=-.8, Z_frente_volumen=.8)),
 ('F4_Fuerte', .92, dict(femenino=.6, suave=.8, G_perfil_convexo=.6, mandibula_ancha=.8, pomulos=1, menton_proyectado=.5, nariz_ancha=.8, boca_ancha=.8, cara_ancha=.5,
                         Z_boca_volumen=1, Z_nariz_tamano=.5, Z_mandibula_volumen=.6)),
 ('M1_Clasico', 1.05, dict(mandibula_ancha=.6, menton_ancho=.6, ceja_marcada=.6)),
 ('M2_Rudo', 1.25, dict(G_triangulo=-1.0, G_inclinar=-.5, mandibula_ancha=1.8, menton_ancho=1.6, menton_proyectado=1.2, ceja_marcada=1.8, nariz_ancha=1, puente_alto=1, cara_ancha=1,
                        craneo_ancho=.6, Z_ceja_volumen=1.5, Z_ojo_tamano=-1, Z_mandibula_volumen=1.2, Z_menton_tamano=1, Z_boca_volumen=-.6)),
 ('M3_Fino', .92, dict(G_triangulo=.6, G_perfil_convexo=1.2, cara_larga=1.4, craneo_ancho=-.8, cara_ancha=-.8, mandibula_ancha=-.8, menton_largo=1, nariz_larga=1.2, nariz_proyectada=1.2,
                       pomulos=.8, mejillas=-1.4, frente_inclinada=.8, Z_nariz_tamano=.8, Z_mejilla_volumen=-1, Z_sien_volumen=-.8)),
 ('M4_Redondo', 1.2, dict(G_alargar=-.8, G_cara_plana=.8, mejillas=1.8, cara_ancha=1.2, cara_larga=-1, nariz_ancha=1.2, nariz_larga=-.6, menton_ancho=1, menton_largo=-.6,
                          craneo_ancho=.8, mandibula_ancha=.8, Z_mejilla_volumen=1.5, Z_nariz_tamano=.8, Z_ojo_tamano=-.6)),
 ('X1_Narigudo', 1.0, dict(Z_nariz_tamano=2, nariz_proyectada=1.5, nariz_larga=1, puente_alto=1.5, Z_menton_tamano=-1, menton_proyectado=-1, Z_ojo_tamano=-.6)),
 ('X2_Menton', 1.15, dict(G_triangulo=-1.4, G_inclinar=-1.0, Z_menton_tamano=2, menton_proyectado=1.6, menton_largo=1.2, Z_mandibula_volumen=1.5, Z_nariz_tamano=-1, Z_frente_volumen=-.8, craneo_alto=-1)),
 ('X3_Frente', .85, dict(G_triangulo=1.6, G_inclinar=.8, Z_frente_volumen=2, Z_frente_tamano=1.2, craneo_alto=1.8, craneo_ancho=1, Z_ojo_tamano=1.5, cara_larga=-1, Z_menton_tamano=-1.2,
                         mandibula_ancha=-1.5, Z_boca_tamano=-.8)),
 ('X4_Pomulos', .9, dict(Z_pomulo_volumen=2, pomulos=2, Z_mejilla_volumen=-1.8, mejillas=-1.5, Z_ceja_volumen=1.5, Z_ojo_volumen=-1.5, Z_sien_volumen=-1.5,
                         cara_larga=.8, Z_boca_tamano=1))]

def main():
    sc = bpy.context.scene; base = bpy.data.objects['BASE_cabeza']; cuello = bpy.data.objects['BASE_busto']; cast = []
    for i, (nombre, cn, vals) in enumerate(TIPOS):
        col = bpy.data.collections.new('COL_'+nombre); sc.collection.children.link(col)
        o = base.copy(); o.data = base.data.copy(); o.name = o.data.name = nombre; col.objects.link(o)
        for k in o.data.shape_keys.key_blocks[1:]: k.value = vals.get(k.name, 0.0)
        c = cuello.copy(); c.data = cuello.data.copy(); c.name = nombre+'_busto'; col.objects.link(c); kc = c.data.shape_keys.key_blocks; kc['cuello_grueso'].value = (cn-1)*4; kc['hombros_anchos'].value = (cn-1)*3; kc['cuello_largo'].value = (1-cn)*3
        dx = (i % 4-1.5)*.48; dy = (i//4)*.40
        for ob in (o, c): ob.location.x += dx; ob.location.y += dy
        cast.append((nombre, o, c, dx, dy))
    for ob in (base, cuello): ob.hide_render = ob.hide_viewport = True
    ref = bpy.data.objects.get('REF_proceso')
    if ref: ref.location = (1.25, 0, .08)
    scn, cam = PR.escena_wb((520, 640)); cam.data.ortho_scale = .46; scn.display.shading.color_type = 'TEXTURE'; scn.display.shading.light = 'STUDIO'; fr = []; tq = []
    for nombre, o, c, dx, dy in cast:
        for n2, o2, c2, _, _ in cast: o2.hide_render = c2.hide_render = n2 != nombre
        for lst, tag, deg in ((fr, 'f', 0), (tq, 'q', -38)):
            PR.mirar(cam, deg, 3, (dx, dy-.06, .035)); lb = PR.rotulo(cam, nombre.replace('_', ' '), .02) if tag == 'f' else None
            scn.render.filepath = os.path.join(PR.TMP, 'tipo_%s_%s.png' % (nombre, tag)); bpy.ops.render.render(write_still=True); lst.append(scn.render.filepath)
            if lb: bpy.data.objects.remove(lb)
    for _, o, c, _, _ in cast: o.hide_render = c.hide_render = False
    PR.hoja(fr[:4]+tq[:4]+fr[4:8]+tq[4:8]+fr[8:]+tq[8:], 4, PR.R.tipos('TIPOS-MAESTRA', 'lamina'))
    bpy.ops.wm.save_as_mainfile(filepath=PR.R.tipos('TIPOS-MAESTRA', None, 'blend')); print('OK tipos', len(cast))

if __name__ == '__main__': main()
