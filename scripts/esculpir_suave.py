import bpy, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utilidades as PR

# ESCULPIDO AUTOMÁTICO DE REDONDEO: fija los deslizadores y el Multires de un personaje en una malla real y alisa los planos
# de la cara, protegiendo ojos, nariz, boca y orejas para que no pierdan definición.
# Uso (desde la raíz del proyecto):  blender -b _salidas/personajes/chica_gato/chica_gato.blend -P scripts/esculpir_suave.py -- chica_gato [iteraciones]
#   ->  _salidas/personajes/chica_gato/chica_gato__esculpida.blend y chica_gato__esculpida-lamina.png
NOMBRE = sys.argv[sys.argv.index('--')+1]; ITER = int(sys.argv[sys.argv.index('--')+2]) if len(sys.argv) > sys.argv.index('--')+2 else 60
NIVEL = 4
# zonas protegidas: (centro en la base, radios, cuánto alisado se permite 0-1)
PROTEGER = [((.033, -.132, .107), (.026, .03, .017), .30, True), ((0, -.160, .068), (.024, .028, .020), .35, False),
            ((0, -.150, .044), (.036, .03, .016), .35, False), ((.085, -.03, .085), (.035, .045, .05), .0, True)]

def main():
    ob = bpy.data.objects[NOMBRE+'_cabeza']; me0 = ob.data; kb = me0.shape_keys.key_blocks
    basis = np.array([d.co[:] for d in kb[0].data]); mix = basis.copy()
    for k in kb[1:]:
        if k.value: mix += k.value*(np.array([d.co[:] for d in k.data])-basis)
    for m in ob.modifiers:
        if m.type == 'MULTIRES': m.levels = m.render_levels = NIVEL
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg); me.name = NOMBRE+'_esculpida'
    P = np.array([v.co[:] for v in me.vertices]); n = len(P); E = np.array([e.vertices[:] for e in me.edges]); a, b = E[:, 0], E[:, 1]
    w = np.ones(n)
    for c, r, permitido, par in PROTEGER:
        for sg in ((1, -1) if par else (1,)):
            c0 = np.array(c)*np.array([sg, 1, 1]); c1 = mix[np.argmin(((basis-c0)**2).sum(1))]+(c0-basis[np.argmin(((basis-c0)**2).sum(1))])
            f = PR.campana(np.sqrt((((P-c1)/np.array(r))**2).sum(1)), .45); w = np.minimum(w, 1-(1-permitido)*f)
    cnt = np.bincount(a, minlength=n)+np.bincount(b, minlength=n); Q = P.copy()
    for _ in range(ITER):
        av = np.stack([np.bincount(a, Q[b, k], n)+np.bincount(b, Q[a, k], n) for k in range(3)], 1)/cnt[:, None]
        Q += .5*w[:, None]*(av-Q)
    Q[:, 0] = np.where(np.abs(P[:, 0]) < 1e-6, 0, Q[:, 0])
    me.vertices.foreach_set('co', Q.ravel()); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.update()
    nu = bpy.data.objects.new(NOMBRE+'_esculpida', me); ob.users_collection[0].objects.link(nu); ob.hide_render = ob.hide_viewport = True
    print('desplazamiento medio %.4f max %.4f verts %d' % (np.linalg.norm(Q-P, axis=1).mean(), np.linalg.norm(Q-P, axis=1).max(), n))
    sc, cam = PR.escena_wb((560, 700)); cam.data.ortho_scale = .44; paths = []
    for vis, tag0 in ((ob, 'antes'), (nu, 'despues')):
        ob.hide_render = vis is not ob; nu.hide_render = vis is not nu
        for tag, deg, el in (('f', 0, 3), ('q', 40, 14), ('s', -90, 3)):
            PR.mirar(cam, deg, el, (0, -.06, .05)); sc.render.filepath = os.path.join(PR.TMP, '%s_%s_%s.png' % (NOMBRE, tag0, tag)); bpy.ops.render.render(write_still=True); paths.append(sc.render.filepath)
    ob.hide_render = True; nu.hide_render = False
    PR.hoja(paths, 3, PR.R.personaje(NOMBRE, 'esculpida-lamina'))
    bpy.ops.wm.save_as_mainfile(filepath=PR.R.personaje(NOMBRE, 'esculpida', 'blend')); print('OK', NOMBRE)

if __name__ == '__main__': main()
