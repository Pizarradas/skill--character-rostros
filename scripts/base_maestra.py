import bpy, os, sys, math
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utilidades as PR

# BASE-MAESTRA (base para esculpir): la cabeza de planos de Blender Studio (CC0, con Multires) + deslizadores de proporción.
# Flujo: mover deslizadores -> fijar (aplicar shape keys) -> esculpir.  Ref: _ref/proceso_busto.png
# Uso (desde la raíz del proyecto):  blender -b _base/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend -P scripts/base_maestra.py
# Escribe BASE-MAESTRA.blend, texturas/zonas_cabeza.png y _salidas/bases/BASE-MAESTRA/BASE-MAESTRA__lamina-tipos.png
OJO = (.032, -.135, .107); BOCA = (0, -.153, .044)
MORFOS = {
 'craneo_ancho':      [dict(c=(0, -.02, .16), r=(.3, .15, .07), s=(.10, 0, 0))],
 'craneo_alto':       [dict(c=(0, -.02, .24), r=(.3, .3, .09), t=(0, 0, .012))],
 'frente_inclinada':  [dict(c=(0, -.13, .165), r=(.07, .05, .045), t=(0, .008, 0))],
 'ceja_marcada':      [dict(c=(0, -.145, .122), r=(.07, .03, .014), t=(0, -.004, 0))],
 'cara_larga':        [dict(c=(0, -.10, -.02), r=(.3, .3, .13), pl=.3, t=(0, 0, -.018))],
 'cara_ancha':        [dict(c=(0, -.11, .06), r=(.3, .10, .07), s=(.10, 0, 0))],
 'pomulos':           [dict(c=(.062, -.115, .084), r=(.03, .035, .025), par=1, t=(.006, -.003, .002))],
 'mejillas':          [dict(c=(.05, -.125, .05), r=(.03, .03, .03), par=1, t=(.004, -.004, 0))],
 'mandibula_ancha':   [dict(c=(.058, -.07, .034), r=(.035, .05, .035), par=1, t=(.008, 0, 0))],
 'menton_ancho':      [dict(c=(0, -.14, .015), r=(.045, .035, .022), s=(.35, 0, 0))],
 'menton_largo':      [dict(c=(0, -.14, .008), r=(.045, .04, .025), t=(0, 0, -.007))],
 'menton_proyectado': [dict(c=(0, -.147, .015), r=(.035, .03, .022), t=(0, -.007, 0))],
 'nariz_ancha':       [dict(c=(0, -.155, .066), r=(.035, .03, .02), s=(.30, 0, 0))],
 'nariz_larga':       [dict(c=(0, -.16, .066), r=(.03, .03, .018), t=(0, 0, -.005))],
 'nariz_proyectada':  [dict(c=(0, -.167, .074), r=(.025, .028, .022), t=(0, -.007, 0))],
 'nariz_respingona':  [dict(c=(0, -.167, .070), r=(.018, .02, .014), t=(0, -.001, .004))],
 'puente_alto':       [dict(c=(0, -.15, .105), r=(.014, .025, .022), t=(0, -.005, 0))],
 'ojos_grandes':      [dict(c=OJO, r=.03, pl=.4, par=1, s=(.18, 0, .18))],
 'ojos_separados':    [dict(c=OJO, r=(.03, .04, .03), pl=.4, par=1, t=(.004, 0, 0))],
 'ojos_rasgados':     [dict(c=OJO, r=.03, pl=.4, par=1, inc=.20)],
 'labios_gruesos':    [dict(c=BOCA, r=(.03, .025, .016), s=(0, 0, .35)), dict(c=BOCA, r=(.03, .025, .016), t=(0, -.002, 0))],
 'boca_ancha':        [dict(c=BOCA, r=(.045, .04, .02), s=(.22, 0, 0))],
 'orejas_grandes':    [dict(c=(.08, -.03, .084), r=(.025, .035, .045), pl=.3, par=1, s=(.2, .2, .2))],
}
FEMENINO = dict(mandibula_ancha=-1, menton_ancho=-1, ceja_marcada=-1.2, labios_gruesos=1, ojos_grandes=.8, mejillas=.5, nariz_ancha=-.6, puente_alto=-.5, frente_inclinada=-.6)
# zonas de color: material + face set por zona, y tres deslizadores por zona (volumen, tamaño, altura)
ZONAS = [('craneo', (.55, .70, .72)), ('frente', (.93, .52, .62)), ('sien', (.78, .76, .30)), ('ceja', (.30, .74, .45)), ('ojo', (.45, .50, .95)),
         ('nariz', (.25, .70, .60)), ('pomulo', (.98, .66, .30)), ('mejilla', (.92, .45, .70)), ('boca', (.82, .28, .42)), ('menton', (.96, .86, .30)),
         ('mandibula', (.62, .42, .86)), ('oreja', (.96, .52, .40))]
def zona_px(s, y, z, oreja):
    """Zona por punto (vectorizado, formas suaves); la oreja viene de las caras de la base."""
    e = lambda a, a0, ra, b, b0, rb: ((a-a0)/ra)**2+((b-b0)/rb)**2 < 1
    conds = [(oreja, 11), (e(s, .032, .023, z, .106, .014) & (y < -.10), 4),
             ((y < -.12) & (z > .058) & (z < .125) & (s < .011+.011*np.clip((.125-z)/.065, 0, 1)), 5),
             (e(s, 0, .031, z, .044, .014) & (y < -.12), 8), (e(s, 0, .031, z, .010, .021) & (y < -.10), 9),
             ((y < -.09) & (z >= .118) & (z < .134) & (s < .072), 3), ((y < -.07) & (z >= .134) & e(s, 0, .058, z, .150, .048), 1),
             (e(y, -.07, .05, z, .14, .032) & (s >= .045), 2), (e(s, .058, .028, z, .088, .018) & (y < -.06), 6),
             (e(s, .045, .026, z, .050, .023) & (y < -.08), 7), ((z < .06) & (y >= -.11) & (y < -.01), 10)]
    out = np.zeros(s.shape, dtype=np.int64)
    for c, i in conds[::-1]: out[c] = i
    return out
def textura_zonas(me, co, zi, res=1024):
    uvl = np.array([d.uv[:] for d in me.uv_layers[0].data]); idm = -np.ones((res, res), dtype=np.int64)
    for p in me.polygons:
        li = list(p.loop_indices); vi = list(p.vertices)
        for t in ((0, 1, 2), (0, 2, 3)):
            U = uvl[[li[k] for k in t]]*res; P = co[[vi[k] for k in t]]
            x0, y0 = np.floor(U.min(0)).astype(int)-1; x1, y1 = np.ceil(U.max(0)).astype(int)+1
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, res), min(y1, res)
            if x1 <= x0 or y1 <= y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); den = (U[1, 1]-U[2, 1])*(U[0, 0]-U[2, 0])+(U[2, 0]-U[1, 0])*(U[0, 1]-U[2, 1])
            if abs(den) < 1e-12: continue
            b0 = ((U[1, 1]-U[2, 1])*(gx-U[2, 0])+(U[2, 0]-U[1, 0])*(gy-U[2, 1]))/den; b1 = ((U[2, 1]-U[0, 1])*(gx-U[2, 0])+(U[0, 0]-U[2, 0])*(gy-U[2, 1]))/den; b2 = 1-b0-b1
            m = (b0 >= -.02) & (b1 >= -.02) & (b2 >= -.02)
            if not m.any(): continue
            Q = b0[m, None]*P[0]+b1[m, None]*P[1]+b2[m, None]*P[2]
            idm[gy[m].astype(int), gx[m].astype(int)] = zona_px(np.abs(Q[:, 0]), Q[:, 1], Q[:, 2], np.full(len(Q), zi[p.index] == 11))
    print('UV cobertura %.2f' % (idm >= 0).mean())
    for _ in range(6):                                                    # margen alrededor de las islas
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            r = np.roll(idm, sh, (0, 1)); f = (idm < 0) & (r >= 0); idm[f] = r[f]
    pal = np.array([c for _, c in ZONAS]+[(.5, .5, .5)]); rgb = pal[idm]; px = np.concatenate([rgb, np.ones((res, res, 1))], 2).astype(np.float32)
    os.makedirs(PR.R.TEXTURAS, exist_ok=True); path = os.path.join(PR.R.TEXTURAS, 'zonas_cabeza.png')
    img = bpy.data.images.new('zonas_cabeza', res, res, alpha=False); img.pixels.foreach_set(px.ravel()); img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    m = bpy.data.materials.new('MAT_Zonas'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .7; nt.nodes.active = t
    me.materials.clear(); me.materials.append(m)
CENTRALES = {'frente', 'ceja', 'nariz', 'boca', 'menton'}
def zona_de(s, y, z):
    if s > .066 and -.065 < y < .0 and .045 < z < .13: return 'oreja'
    if abs(s-.032) < .02 and y < -.10 and .095 < z < .118: return 'ojo'
    if (s < .017 and y < -.12 and .058 < z < .125) or (s < .022 and y < -.135 and .058 < z < .085): return 'nariz'
    if s < .028 and y < -.125 and .03 < z < .058: return 'boca'
    if s < .03 and y < -.10 and z < .03: return 'menton'
    if y < -.09 and .118 <= z < .135: return 'ceja'
    if y < -.07 and .135 <= z < .19 and s < .055: return 'frente'
    if s >= .05 and -.12 < y < -.02 and .11 <= z < .17: return 'sien'
    if y < -.07 and .07 <= z < .105 and s >= .03: return 'pomulo'
    if y < -.08 and .03 <= z < .07 and s >= .02: return 'mejilla'
    if z < .06 and -.11 <= y < -.01: return 'mandibula'
    return 'craneo'
def zonas(ob, co):
    me = ob.data; nom = [z[0] for z in ZONAS]
    zi = np.array([nom.index(zona_de(abs(p.center.x), p.center.y, p.center.z)) for p in me.polygons])
    textura_zonas(me, co, zi)
    a = me.attributes.get('.sculpt_face_set') or me.attributes.new('.sculpt_face_set', 'INT', 'FACE'); a.data.foreach_set('value', (zi+1).tolist())
    nrm = np.array([v.normal[:] for v in me.vertices]); ed = np.array([e.vertices[:] for e in me.edges]); val = np.zeros(len(co)); np.add.at(val, [v for p in me.polygons for v in p.vertices], 1)
    for i, n in enumerate(nom[1:], 1):
        w = np.zeros(len(co)); np.add.at(w, [v for p in me.polygons if zi[p.index] == i for v in p.vertices], 1); w /= np.maximum(val, 1)
        acc = np.zeros(len(co)); cnt = np.zeros(len(co)); np.add.at(acc, ed[:, 0], w[ed[:, 1]]); np.add.at(acc, ed[:, 1], w[ed[:, 0]]); np.add.at(cnt, ed[:, 0], 1); np.add.at(cnt, ed[:, 1], 1)
        w = .6*w+.4*acc/np.maximum(cnt, 1); W = w[:, None]; tam = np.zeros_like(co)
        if not w.any(): print('ZONA VACIA', n); continue
        if n in CENTRALES:
            c = (co*W).sum(0)/w.sum(); c[0] = 0; tam = W*(co-c)*.25
        else:
            for sg in (1, -1):
                ws = w*(co[:, 0]*sg > 0); c = (co*ws[:, None]).sum(0)/max(ws.sum(), 1e-9); tam += ws[:, None]*(co-c)*.25
        for suf, d in (('volumen', W*nrm*.005), ('tamano', tam), ('altura', W*np.array([0, 0, .005]))):
            sk = ob.shape_key_add(name='Z_%s_%s' % (n, suf)); sk.slider_min, sk.slider_max = -2, 2; sk.data.foreach_set('co', (co+d).ravel())
    print('ZONAS', {n: int((zi == i).sum()) for i, n in enumerate(nom)})

TIPOS = [('Base', {}),
 ('Femenina', dict(mandibula_ancha=-1, menton_ancho=-.8, pomulos=.9, labios_gruesos=1.2, nariz_ancha=-.6, nariz_respingona=.6, ojos_grandes=.8,
                   ojos_rasgados=.8, ceja_marcada=-.8, craneo_alto=.3, nariz_proyectada=-.3)),
 ('Fuerte', dict(mandibula_ancha=1.2, menton_ancho=1, menton_proyectado=.8, ceja_marcada=1.2, nariz_ancha=.5, puente_alto=.8, ojos_grandes=-.4)),
 ('Redonda', dict(mejillas=1.3, cara_larga=-1, mandibula_ancha=.5, nariz_larga=-.6, nariz_ancha=.6, menton_largo=-.6, craneo_ancho=.5)),
 ('Alargada', dict(cara_larga=1.2, menton_largo=1, nariz_larga=1, nariz_proyectada=.8, pomulos=.6, mejillas=-1, craneo_ancho=-.5, mandibula_ancha=-.4))]

def main():
    src = bpy.data.objects['Head - Planar']; sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o is not src: bpy.data.objects.remove(o)
    for c in list(src.users_collection): c.objects.unlink(src)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    col = bpy.data.collections.new('COL_BASE-MAESTRA'); sc.collection.children.link(col); col.objects.link(src)
    ob = src; ob.name = 'BASE_cabeza'; me = ob.data; me.name = 'BASE_cabeza'
    me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    co = np.array([v.co[:] for v in me.vertices]); me.transform(Matrix.Translation((-(co[:, 0].min()+co[:, 0].max())/2, 0, -co[:, 2].min()))); me.update()
    co = np.array([v.co[:] for v in me.vertices]); print('BB', co.min(0).round(3), co.max(0).round(3))
    ob.shape_key_add(name='Basis')
    for k, ops in MORFOS.items():
        sk = ob.shape_key_add(name=k); sk.slider_min, sk.slider_max = -2, 2; sk.data.foreach_set('co', (co+PR.campo(co, ops)).ravel())
    sk = ob.shape_key_add(name='femenino'); sk.slider_min, sk.slider_max = -2, 2; sk.data.foreach_set('co', (co+sum(v*PR.campo(co, MORFOS[k]) for k, v in FEMENINO.items())).ravel())
    ed = np.array([e.vertices[:] for e in me.edges]); cs = co.copy()
    for _ in range(3):
        acc = np.zeros_like(co); cnt = np.zeros(len(co)); np.add.at(acc, ed[:, 0], cs[ed[:, 1]]); np.add.at(acc, ed[:, 1], cs[ed[:, 0]]); np.add.at(cnt, ed[:, 0], 1); np.add.at(cnt, ed[:, 1], 1)
        cs = .5*cs+.5*acc/cnt[:, None]
    wc = PR.campana(np.sqrt((((co-np.array([0, -.11, .075]))/np.array([.085, .09, .10]))**2).sum(1)), .5)[:, None]     # solo la cara, no orejas ni nuca
    cs = co+(cs-co)*wc; cs += (co.mean(0)-cs.mean(0))*0
    x, y, z = co.T; o = 0*x; wf = np.clip((-y-.06)/.06, 0, 1)
    G = {'suave': cs-co, 'G_triangulo': np.c_[x*.22*(z-.10)/.11, o, o], 'G_inclinar': np.c_[o, -.12*(z-.10), o], 'G_alargar': np.c_[o, o, .15*(z-.10)],
         'G_perfil_convexo': np.c_[o, -.010*wf*np.exp(-((z-.075)/.05)**2), o], 'G_cara_plana': np.c_[o, wf*(-.15-y)*.35, o]}
    for k, d in G.items():
        sk = ob.shape_key_add(name=k); sk.slider_min, sk.slider_max = -2, 2; sk.data.foreach_set('co', (co+d).ravel())
    zonas(ob, co)
    # busto (cuello + hombros + pecho), objeto aparte que entra en la cabeza; se une con Ctrl+J y remallado al esculpir
    def busto(cg=0, cl=0, ha=0):
        n = 24; g = 1+.25*cg; L = .04*cl; h = 1+.2*ha
        R = [(.075, .022, .026, -.030), (.012, .040*g, .042*g, -.040), (-.02, .046*g, .047*g, -.040), (-.045-L, .052*g, .052*g, -.034), (-.062-L, .080*h, .062, -.030), (-.078-L, .135*h, .076, -.026),
             (-.098-L, .182*h, .086, -.024), (-.14-L, .196*h, .096, -.024), (-.20-L, .190*h, .096, -.024)]
        V = [(a*math.cos(i*2*math.pi/n), yc+b*math.sin(i*2*math.pi/n), z) for z, a, b, yc in R for i in range(n)]
        F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(len(R)-1) for i in range(n)]+[tuple(range((len(R)-1)*n, len(R)*n))]
        return V, F
    V, F = busto(); mn = bpy.data.meshes.new('BASE_busto'); mn.from_pydata(V, [], F); mn.polygons.foreach_set('use_smooth', [True]*len(mn.polygons))
    cu = bpy.data.objects.new('BASE_busto', mn); col.objects.link(cu); sb = cu.modifiers.new('Subdivision', 'SUBSURF'); sb.levels = sb.render_levels = 2
    cr = mn.attributes.new('crease_edge', 'FLOAT', 'EDGE'); cr.data.foreach_set('value', [1.0 if all(v >= len(V)-24 for v in e.vertices) else 0.0 for e in mn.edges])
    cu.shape_key_add(name='Basis')
    for k, kw in (('cuello_grueso', dict(cg=1)), ('cuello_largo', dict(cl=1)), ('hombros_anchos', dict(ha=1))):
        sk = cu.shape_key_add(name=k); sk.slider_min, sk.slider_max = -2, 2; sk.data.foreach_set('co', [c for v in busto(**kw)[0] for c in v])
    mb = bpy.data.materials.new('MAT_Busto'); mb.diffuse_color = (.62, .62, .64, 1); mn.materials.append(mb)
    # referencia al lado
    rp = os.path.join(PR.R.REFERENCIAS, 'proceso_busto.png')
    if os.path.exists(rp):
        e = bpy.data.objects.new('REF_proceso', None); e.empty_display_type = 'IMAGE'; e.data = bpy.data.images.load(rp); e.empty_display_size = .34
        e.location = (.30, 0, .08); e.rotation_euler = (math.pi/2, 0, 0); col.objects.link(e)
    sc.tool_settings.sculpt.use_symmetry_x = True
    # lámina de tipos
    scn, cam = PR.escena_wb((520, 620)); cam.data.ortho_scale = .46; scn.display.shading.color_type = 'TEXTURE'; scn.display.shading.light = 'STUDIO'; kb = ob.data.shape_keys.key_blocks; paths = []
    for nombre, vals in TIPOS:
        for k in kb[1:]: k.value = vals.get(k.name, 0.0)
        for tag, deg in (('f', 0), ('q', -38), ('s', -90)):
            PR.mirar(cam, deg, 3, (0, -.06, .035)); scn.render.filepath = os.path.join(PR.TMP, 'esc_%s_%s.png' % (nombre, tag))
            bpy.ops.render.render(write_still=True); paths.append(scn.render.filepath)
    for k in kb[1:]: k.value = 0
    PR.hoja(paths, 3, PR.R.base(PR.R.BASE_REALISTA, 'lamina-tipos'))
    bpy.data.orphans_purge(do_recursive=True)
    out = PR.R.base_blend(PR.R.BASE_REALISTA); bpy.ops.wm.save_as_mainfile(filepath=out); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
    print('OK BASE-MAESTRA', len(co), 'verts', [m.type for m in ob.modifiers], [(m.levels, m.sculpt_levels, m.total_levels) for m in ob.modifiers if m.type == 'MULTIRES'])

if __name__ == '__main__': main()
