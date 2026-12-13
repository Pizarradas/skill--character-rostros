# PRIMERA CAPA DE BASE-ESTILIZADA-REFINADA: la base para personajes estilizados construida por planos (jaula, ejemplos, reparto y peinados).
# La jaula de la cabeza se dibuja aquí desde cero: sus aristas siguen las fronteras de las masas de la referencia
# (antifaz, cuencas, cuña de la nariz, mandíbula, hocico, frente, cráneo); orejas, cuello, pelo, ojos, cejas y boca son piezas (estilizado.py).
# Los deslizadores de proporción son los mismos campos de BASE-MAESTRA (base_maestra.MORFOS), más tres por masa.
# No se ejecuta suelto: la base se genera con base_refinada.py, que carga este guion, le instala la capa de refinado (refinado.py) y llama a main().
# Uso (desde la raíz del proyecto):  blender -b --factory-startup -P scripts/base_refinada.py
import bpy, bmesh, os, sys, math
import numpy as np
from mathutils import Vector, Euler
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import base_maestra as BM
import utilidades as PR
FUENTE = open(os.path.join(AQUI, 'estilizado.py'), encoding='utf-8').read()
E = {'__name__': 'estilizado'}; exec(compile(FUENTE, 'estilizado.py', 'exec'), E)

# --- jaula calcada sobre _ref/estilizada_planos.png (frente y perfil). Escala: ojo a z=.107 y mentón a z=0, como en BASE-MAESTRA,
#     para que valgan los mismos deslizadores. Anillos horizontales × columnas; cada frontera de masa es un anillo o una columna.
#     Columnas: 0 eje · 1 lado de nariz y mentón · 2 comisura / centro de la cuenca · 3 borde exterior de la cuenca / frente de la mandíbula
#               4 lateral · 5 delante de la oreja / ángulo de la mandíbula · 6 detrás de la oreja · 7 · 8 eje trasero
#     Cada anillo: z, [(x, y[, z]) de las columnas 0..5], y del eje trasero
ANILLOS = [
 (.000, [(0, -.136), (.015, -.133), (.027, -.124, .003), (.038, -.108, .009), (.050, -.083, .022), (.060, -.059, .037)], -.002),   # 0 bajo el mentón
 (.025, [(0, -.147), (.016, -.144), (.031, -.132), (.046, -.112, .028), (.057, -.084, .038), (.064, -.057, .050)], .012),            # 1 mentón / hocico
 (.046, [(0, -.147), (.016, -.144), (.034, -.133), (.052, -.110, .048), (.063, -.080, .056), (.068, -.052, .064)], .019),            # 2 línea de la boca
 (.064, [(0, -.146), (.017, -.140), (.036, -.128, .058), (.056, -.108, .066), (.067, -.076, .078), (.072, -.044, .088)], .023),      # 3 base de la nariz y diagonal pómulo-mandíbula
 (.076, [(0, -.145), (.019, -.139), (.040, -.127), (.060, -.106, .080), (.070, -.074, .086), (.074, -.042, .093)], .025),            # 4 punta de la nariz
 (.090, [(0, -.141), (.013, -.135), (.042, -.124), (.064, -.103), (.072, -.074, .093), (.075, -.040, .097)], .026),                  # 5 borde inferior de la cuenca
 (.123, [(0, -.136), (.011, -.131), (.042, -.122), (.064, -.101), (.073, -.074), (.076, -.040)], .0265),                             # 6 borde superior de la cuenca
 (.136, [(0, -.139), (.019, -.138), (.042, -.131), (.064, -.108), (.073, -.075), (.076, -.040)], .025),                              # 7 ceja: borde superior del antifaz
 (.175, [(0, -.127), (.019, -.126), (.040, -.118), (.060, -.098), (.070, -.070), (.074, -.038)], .008),                              # 8 nacimiento del pelo
 (.193, [(0, -.105), (.016, -.104), (.032, -.098), (.048, -.082), (.057, -.060), (.060, -.035)], -.012)]                             # 9 bóveda
ALTO = .202; Z_ATRAS = {6: .050, 7: .058, 8: .063}             # la nuca queda más alta que el mentón
R_BOCA, R_PUNTA, R_CUENCA0, R_CUENCA1, R_CEJA, R_PELO = 2, 4, 5, 6, 7, 8


def masa(banda, seg):
    """Masa de la cara entre los anillos banda/banda+1 y las columnas seg/seg+1 (índices de estilizado.MASAS, desde 1)."""
    if seg == 0 and banda == 0: return 10                           # mentón
    if seg <= 1 and banda <= 2: return 6                            # hocico
    if seg == 0 and 3 <= banda <= 5: return 4                       # nariz
    if seg in (1, 2) and banda == 5: return 3                       # cuenca del ojo
    if seg <= 4 and banda == 6 or seg in (3, 4) and banda == 5: return 2    # antifaz, hasta la oreja
    if 1 <= seg <= 4 and banda in (3, 4): return 9                  # pómulo
    if 2 <= seg <= 4 and banda <= 2: return 5                       # mandíbula
    if seg <= 3 and banda == 7: return 8                            # frente
    return 1                                                        # cráneo


def jaula():
    V = []; anillos = []; P = {}
    for r, (z, cols, yb) in enumerate(ANILLOS):
        medio = [(c[0], c[1], c[2] if len(c) > 2 else z) for c in cols]
        x5, y5, z5 = medio[5]; x6, y6 = x5 * .98, y5 + .036
        zt = lambda c: Z_ATRAS[c] + z * (1 - Z_ATRAS[c] / ALTO)
        medio += [(x6, y6, max(z5, zt(6))), (x6 * .66, y6 + (yb - y6) * .72, zt(7)), (0, yb, zt(8))]
        idx = []
        for c in range(9): idx.append(len(V)); V.append(medio[c])
        for c in range(7, 0, -1): idx.append(len(V)); V.append((-medio[c][0], medio[c][1], medio[c][2]))
        anillos.append(idx)
    F = []; M = []
    for b in range(len(anillos) - 1):
        a, c = anillos[b], anillos[b + 1]
        for k in range(16):
            k2 = (k + 1) % 16; seg = k if k < 8 else 15 - k
            F.append([a[k], a[k2], c[k2], c[k]]); M.append(masa(b, seg))
    cima = len(V); V.append((0, -.045, ALTO)); base = len(V); V.append((0, -.06, .035))
    # anillo bajo la mandíbula: entre el borde de la mandíbula y el centro de la base. Va casi a la altura del borde, así el plano de debajo
    # del mentón sale lleno y redondeado (antes subía en tienda de campaña hasta el centro y dejaba una arista viva). Se añade al final
    # para no mover los índices de los demás vértices.
    sub = []
    for k in range(16):
        a = V[anillos[0][k]]; b = V[base]; sub.append(len(V))
        V.append((a[0] + (b[0] - a[0]) * .42, a[1] + (b[1] - a[1]) * .42, a[2] + (b[2] - a[2]) * .22))
    for k in range(16):
        k2 = (k + 1) % 16
        F.append([anillos[-1][k], anillos[-1][k2], cima]); M.append(1)
        F.append([anillos[0][k2], anillos[0][k], sub[k], sub[k2]]); M.append(1)
        F.append([sub[k2], sub[k], base]); M.append(1)
    # puntos de referencia para colocar las piezas (atributo est_punto)
    for r in (R_CUENCA0, R_CUENCA1):
        for c in (1, 2, 3): P[anillos[r][c]] = 1
    P[anillos[R_PUNTA][0]] = 2; P[anillos[R_BOCA][0]] = 3; P[anillos[R_BOCA][2]] = 4; P[anillos[1][0]] = 5
    P[anillos[R_CEJA][0]] = 6; P[anillos[0][0]] = 7; P[anillos[R_PELO][0]] = 8
    return V, F, M, P


def deslizadores(ob, masas):
    me = ob.data; co = np.array([v.co[:] for v in me.vertices]); ob.shape_key_add(name='Basis')
    def clave(nombre, d):
        sk = ob.shape_key_add(name=nombre); sk.slider_min, sk.slider_max = -2, 2; sk.data.foreach_set('co', (co + d).ravel()); sk.value = 0
    for k, ops in BM.MORFOS.items(): clave(k, PR.campo(co, ops))
    clave('femenino', sum(v * PR.campo(co, BM.MORFOS[k]) for k, v in BM.FEMENINO.items()))
    # tres deslizadores por masa: volumen (a lo largo de la normal), tamaño (escala desde su centro) y altura
    nrm = np.array([v.normal[:] for v in me.vertices]); val = np.zeros(len(co)); np.add.at(val, [v for p in me.polygons for v in p.vertices], 1)
    for i, (nombre, _c) in enumerate(E['MASAS'], 1):
        if nombre == 'Oreja': continue
        w = np.zeros(len(co)); np.add.at(w, [v for p in me.polygons if masas[p.index] == i for v in p.vertices], 1); w /= np.maximum(val, 1); W = w[:, None]
        if not w.any(): continue            # masa sin caras en la jaula (las que solo existen como parche): no tiene deslizadores de masa
        if nombre in ('Nariz', 'Hocico', 'Frente', 'Craneo', 'Menton'):
            c = (co * W).sum(0) / w.sum(); c[0] = 0; tam = W * (co - c) * .25
        else:
            tam = np.zeros_like(co)
            for sg in (1, -1):
                ws = w * (co[:, 0] * sg > 0); c = (co * ws[:, None]).sum(0) / max(ws.sum(), 1e-9); tam += ws[:, None] * (co - c) * .25
        clave('M_%s_volumen' % nombre, W * nrm * .006); clave('M_%s_tamano' % nombre, tam); clave('M_%s_altura' % nombre, W * np.array([0, 0, .006]))


EJEMPLOS = {
 'Peque': dict(s=dict(menton_redondo=1.5, mejillas_llenas=1.0, frente_abombada=1.0, mandibula_angulo=-1.0, ojos_grandes=1.6, craneo_ancho=1, craneo_alto=1, cara_larga=-1.5, menton_largo=-1, mandibula_ancha=-1.2, menton_ancho=-.6, nariz_larga=-1.5, nariz_proyectada=-1.4, nariz_respingona=1.5, mejillas=.4, ceja_marcada=-2, M_Nariz_tamano=-1),
               p=dict(ojo_radio=.020, ojo_fondo=.6, ojo_alto=1.0, parpado=24, ceja_int=.001, ceja_ext=.002, ceja_grosor=.002, ceja_arco=.003, sonrisa=.006, boca_ancho=.6, labio=.0015, nariz_bola=.007, pelo=2, pelo_frente=.158, pelo_grosor=.012, cuello_radio=.030, cuello_largo=.05),
               piel=(1.0, .78, .64), pelo=(.55, .28, .10), labio=(.55, .22, .20)),
 'Forzudo': dict(s=dict(mandibula_angulo=1.8, menton_punta=-1.2, frente_ancha=-.5, mandibula_ancha=2, menton_ancho=1.6, menton_proyectado=1.5, craneo_alto=-1, craneo_ancho=-.6, ceja_marcada=1.6, nariz_ancha=1, cara_ancha=1, ojos_grandes=-.6),
               p=dict(ojo_radio=.0105, ojo_fondo=.7, ojo_alto=.85, parpado=40, ceja_int=-.004, ceja_ext=.004, ceja_grosor=.0042, ceja_arco=.0005, sonrisa=.0015, boca_ancho=.8, pelo=1, pelo_frente=.166, cuello_radio=.056, cuello_largo=.06),
               piel=(.80, .56, .42), pelo=(.07, .06, .06), labio=(.42, .20, .17)),
 'Villano': dict(s=dict(menton_punta=1.6, pomulos_marcados=1.5, sienes=-1.0, frente_alta=1.0, cara_larga=2, menton_largo=1.5, nariz_larga=1.5, nariz_proyectada=2, puente_alto=1.5, pomulos=1.5, mejillas=-2, craneo_ancho=-1, ojos_rasgados=1.6, ceja_marcada=1),
               p=dict(ojo_radio=.0115, ojo_fondo=.7, ojo_alto=.62, pupila=.42, parpado=48, ceja_int=-.006, ceja_ext=.005, ceja_grosor=.0026, ceja_arco=0, sonrisa=-.005, labio=.0014, pelo=1, pelo_frente=.176, pelo_grosor=.014, perilla=1, cuello_radio=.032, cuello_largo=.10),
               piel=(.74, .78, .66), pelo=(.08, .05, .12), labio=(.30, .22, .28)),
 'Bonachon': dict(s=dict(papada=1.6, mejillas_llenas=1.5, menton_redondo=1.2, mejillas=2, cara_ancha=1.5, cara_larga=-1.2, nariz_ancha=1.6, nariz_larga=-.8, ojos_grandes=.8, menton_largo=-1, labios_gruesos=.6, orejas_grandes=1.6, M_Mandibula_volumen=1),
               p=dict(ojo_radio=.0135, ojo_fondo=.65, ojo_alto=1.0, pupila=.48, parpado=30, ceja_int=.003, ceja_ext=-.001, ceja_grosor=.0034, ceja_arco=.003, sonrisa=.009, boca_abierta=.004, boca_ancho=1.0, labio=.0017, nariz_bola=.016, pelo=0, bigote=1, oreja=.038, cuello_radio=.052, cuello_largo=.055),
               piel=(.98, .70, .58), pelo=(.62, .60, .58), labio=(.55, .22, .20)),
 'Chica': dict(s=dict(menton_punta=1.0, menton_redondo=.8, pomulos_altos=.8, femenino=1.2, ojos_grandes=1.4, nariz_larga=-1, nariz_proyectada=-1.2, nariz_respingona=1.2, labios_gruesos=1, cara_larga=-.5, menton_ancho=-1, craneo_ancho=.5, M_Nariz_tamano=-.8),
               p=dict(ojo_radio=.0195, ojo_fondo=.6, ojo_alto=1.05, pupila=.55, parpado=26, pestanas=.0011, nariz_tamano=.72, ceja_int=.001, ceja_ext=.001, ceja_grosor=.0016, ceja_arco=.004, sonrisa=.004, boca_ancho=.6, labio=.0024, pelo=3, pelo_frente=.156, pelo_grosor=.013, oreja=.026, cuello_radio=.030, cuello_largo=.07),
               piel=(1.0, .80, .70), pelo=(.45, .16, .10), labio=(.82, .30, .36)),
}

# Reparto de prueba: personas concretas de distintas edades, orígenes y complexiones, hechas solo con claves y propiedades de la base.
# Los rasgos se combinan por individuo; la exageración va a la silueta (cuello, cráneo, mandíbula), no a los rasgos ligados al origen.
REPARTO = {
 'Amara': dict(s=dict(menton_redondo=1.0, pomulos_altos=1.0, mejillas_llenas=.5, papada=.6, cara_ancha=.8, cara_larga=-.4, pomulos=1.2, mejillas=.6, nariz_ancha=.9, nariz_larga=.3, labios_gruesos=.8, orejas_grandes=.8, femenino=.8, menton_largo=-.4, M_Nariz_tamano=.3),      # mujer, 70 y tantos, ascendencia de África occidental
               p=dict(ojo_radio=.0135, ojo_fondo=.62, ojo_alto=.9, pupila=.5, parpado=58, ceja_int=.002, ceja_ext=.0, ceja_grosor=.0022, ceja_arco=.003, sonrisa=.005, boca_ancho=.85, labio=.0020, nariz_alas=1.25, nariz_bulbo=.5, nariz_arco=-.2, nariz_tamano=.95, pelo=8, pelo_frente=.170, pelo_grosor=.009, arrugas=3, oreja=.035, cuello_radio=.036, cuello_largo=.055),
               piel=(.33, .20, .14), pelo=(.72, .71, .70), labio=(.36, .17, .17), iris=(0.2, 0.11, 0.06)),
 'Hiro': dict(s=dict(menton_punta=.6, mandibula_angulo=.6, frente_ancha=.5, cara_larga=.5, cara_ancha=-.3, pomulos=.8, mandibula_ancha=-.5, menton_ancho=-.4, nariz_proyectada=-.5, puente_alto=-.4, ojos_rasgados=.5, craneo_ancho=.4, ceja_marcada=-.4),           # hombre, 30 y tantos, ascendencia de Asia oriental
               p=dict(ojo_radio=.0125, ojo_fondo=.65, ojo_alto=.78, pupila=.52, parpado=50, ceja_int=.0, ceja_ext=.002, ceja_grosor=.0030, ceja_arco=.001, sonrisa=.002, boca_ancho=.75, labio=.0016, nariz_arco=-.4, nariz_alas=1.05, nariz_puente=.85, nariz_punta=.2, nariz_tamano=.85, pelo=7, pelo_frente=.168, pelo_grosor=.013, cuello_radio=.038, cuello_largo=.07),
               piel=(.96, .76, .60), pelo=(.05, .05, .06), labio=(.55, .28, .26), iris=(0.15, 0.09, 0.05)),
 'Priya': dict(s=dict(menton_punta=1.2, menton_redondo=.6, pomulos_altos=.6, femenino=1.0, cara_larga=.3, pomulos=.6, menton_ancho=-.8, nariz_larga=.4, puente_alto=.6, ojos_grandes=.8, labios_gruesos=.6, craneo_alto=.3),                                    # mujer, 20 y tantos, ascendencia del sur de Asia
               p=dict(ojo_radio=.0165, ojo_fondo=.6, ojo_alto=.95, pupila=.55, parpado=40, pestanas=.0012, ceja_int=-.001, ceja_ext=.002, ceja_grosor=.0030, ceja_arco=.004, sonrisa=.003, boca_ancho=.7, labio=.0022, nariz_arco=.45, nariz_alas=.85, nariz_puente=.8, nariz_tamano=.8, pelo=10, pelo_frente=.165, pelo_grosor=.012, pelo_largo=1.3, oreja=.027, cuello_radio=.030, cuello_largo=.08),
               piel=(.62, .40, .27), pelo=(.06, .04, .04), labio=(.56, .22, .24), iris=(0.22, 0.12, 0.06)),
 'Mateo': dict(s=dict(menton_redondo=1.4, mejillas_llenas=.8, frente_abombada=.8, mandibula_angulo=-.8, mejillas=1.0, cara_larga=-.8, cara_ancha=.5, mandibula_ancha=-.6, menton_largo=-.6, nariz_larga=-.6, nariz_ancha=.3, ojos_grandes=1.0, ceja_marcada=-1.2, orejas_grandes=.8, craneo_ancho=.6),   # chico de unos 14, latinoamericano mestizo
               p=dict(ojo_radio=.0170, ojo_fondo=.6, ojo_alto=1.0, pupila=.55, parpado=42, ceja_int=.001, ceja_ext=.002, ceja_grosor=.0028, ceja_arco=.002, sonrisa=.006, boca_ancho=.7, labio=.0017, nariz_punta=.7, nariz_arco=-.5, nariz_bulbo=.4, nariz_tamano=.75, pelo=4, pelo_frente=.160, pelo_grosor=.014, oreja=.034, oreja_angulo=40, cuello_radio=.030, cuello_largo=.06),
               piel=(.80, .56, .40), pelo=(.12, .07, .04), labio=(.58, .28, .26), iris=(0.3, 0.17, 0.08)),
 'Ingrid': dict(s=dict(menton_punta=.8, pomulos_marcados=1.4, frente_alta=.8, mandibula_angulo=.5, femenino=.7, cara_larga=.8, pomulos=1.4, mejillas=-1.0, mandibula_ancha=.3, menton_proyectado=.5, nariz_larga=.6, nariz_proyectada=.6, nariz_ancha=-.6, labios_gruesos=-.8, puente_alto=.5),   # mujer, 50 y tantos, norte de Europa
               p=dict(ojo_radio=.0120, ojo_fondo=.65, ojo_alto=.8, pupila=.48, parpado=52, pestanas=.0008, ceja_int=.0, ceja_ext=.003, ceja_grosor=.0018, ceja_arco=.004, sonrisa=.001, boca_ancho=.85, labio=.0012, nariz_alas=.72, nariz_puente=.75, nariz_bulbo=-.7, nariz_arco=.15, nariz_tamano=.9, pelo=5, pelo_frente=.170, pelo_grosor=.012, arrugas=2, cuello_radio=.030, cuello_largo=.10),
               piel=(1.0, .84, .76), pelo=(.80, .72, .52), labio=(.62, .30, .32), iris=(0.35, 0.5, 0.58)),
 'Omar': dict(s=dict(mandibula_angulo=1.4, papada=1.2, menton_punta=-1.0, sienes=.6, cara_ancha=1.0, mandibula_ancha=1.2, menton_ancho=.8, nariz_larga=.8, nariz_proyectada=1.0, puente_alto=1.2, nariz_ancha=.4, ceja_marcada=1.0, mejillas=.8, orejas_grandes=1.0, M_Mandibula_volumen=.6),   # hombre, 60 y tantos, Magreb, corpulento
               p=dict(ojo_radio=.0120, ojo_fondo=.68, ojo_alto=.82, pupila=.5, parpado=56, ceja_int=-.001, ceja_ext=.001, ceja_grosor=.0046, ceja_arco=.002, sonrisa=.003, boca_ancho=.9, labio=.0017, nariz_arco=.9, nariz_punta=-.5, nariz_bulbo=.6, nariz_alas=1.15, nariz_tamano=1.1, pelo=0, bigote=1, perilla=1, arrugas=3, oreja=.036, cuello_radio=.056, cuello_largo=.05),
               piel=(.76, .54, .38), pelo=(.66, .65, .63), labio=(.48, .25, .22), iris=(0.3, 0.22, 0.1)),
 'Kofi': dict(s=dict(mandibula_angulo=1.0, menton_punta=.3, pomulos_marcados=.8, frente_abombada=.4, cara_larga=1.0, craneo_alto=.2, craneo_ancho=-.5, pomulos=1.0, mejillas=-.6, mandibula_ancha=.5, menton_proyectado=.6, nariz_ancha=.5, nariz_larga=-.3, labios_gruesos=.6, ceja_marcada=.5),      # hombre, 20 y tantos, África oriental, atlético y espigado
               p=dict(ojo_radio=.0125, ojo_fondo=.66, ojo_alto=.85, pupila=.5, parpado=46, ceja_int=-.002, ceja_ext=.002, ceja_grosor=.0034, ceja_arco=.001, sonrisa=.004, boca_ancho=.85, labio=.0020, nariz_alas=1.15, nariz_puente=1.1, nariz_arco=-.1, nariz_tamano=.9, pelo=9, pelo_frente=.170, pelo_grosor=.020, oreja=.030, cuello_radio=.042, cuello_largo=.10),
               piel=(.24, .15, .11), pelo=(.03, .03, .03), labio=(.30, .15, .15), iris=(0.13, 0.08, 0.05)),
}


def main():
    D = bpy.data; sc = bpy.context.scene
    for o in list(D.objects): D.objects.remove(o)
    for c in list(D.collections): D.collections.remove(c)
    col = D.collections.new('COL_BASE-ESTILIZADA'); sc.collection.children.link(col)
    ej = D.collections.new('COL_Ejemplos'); sc.collection.children.link(ej)
    V, F, M, P = jaula(); me = D.meshes.new('EST_cabeza'); me.from_pydata(V, [], F); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    libres = sum(1 for e in bm.edges if not e.is_manifold); bm.to_mesh(me); bm.free(); me.update()
    head = D.objects.new('EST_cabeza', me); col.objects.link(head)
    a = me.attributes.new('est_zona', 'INT', 'FACE'); a.data.foreach_set('value', M)
    a = me.attributes.new('est_punto', 'INT', 'POINT'); a.data.foreach_set('value', [P.get(i, 0) for i in range(len(V))])
    deslizadores(head, M)
    E['tapas_quads'](head); E['claves_forma'](head); E['claves_mandibula'](head)
    head.modifiers.new('Subdivision', 'SUBSURF').levels = 0
    E['preparar'](head); head['est_piezas'] = 1; head['est_planos'] = 0; head['est_ver_zonas'] = 0
    E['color']('MAT_Piel_EST_cabeza', (.93, .83, .80)); E['construir'](head)
    assert not [k.name for k in head.data.shape_keys.key_blocks[1:] if abs(k.value) > 1e-6], 'deslizadores de la base distintos de cero'
    rep_ = D.collections.new('COL_Reparto'); sc.collection.children.link(rep_)
    for pref, tabla, dest, y0, x0 in (('EJ_', EJEMPLOS, ej, 0, .32), ('REP_', REPARTO, rep_, -.5, 0)):
      for k, (name, d) in enumerate(tabla.items()):
        o = head.copy(); o.data = head.data.copy(); o.name = o.data.name = pref + name
        for c in list(o.users_collection): c.objects.unlink(o)
        dest.objects.link(o); o.location = (x0 + .32 * k, y0, 0)
        kb = o.data.shape_keys.key_blocks
        for key, v in d['s'].items(): kb[key].value = v
        o['est_ver_zonas'] = 0; o['est_planos'] = 0; o['est_piezas'] = 0
        for key, v in d['p'].items(): o['est_' + key] = v
        E['color']('MAT_Piel_' + o.name, d['piel']); E['color']('MAT_Pelo_' + o.name, d['pelo']); E['color']('MAT_Labio_' + o.name, d['labio'])
        if 'iris' in d: E['color']('MAT_Iris_' + o.name, d['iris'])
        E['construir'](o)
    # catálogo de peinados: la cabeza base con cada entrada de la tabla PEINADOS
    pei = D.collections.new('COL_Peinados'); sc.collection.children.link(pei)
    for k, (num, d) in enumerate(E['PEINADOS'].items()):
        o = head.copy(); o.data = head.data.copy(); o.name = o.data.name = 'PEI_%d_%s' % (num, d['nombre'])
        for c in list(o.users_collection): c.objects.unlink(o)
        pei.objects.link(o); o.location = (.26 * k, .45, 0); o['est_piezas'] = 0; o['est_pelo'] = num; o['est_cuello_largo'] = .03
        E['color']('MAT_Pelo_' + o.name, (.36, .24, .16)); E['construir'](o)
    for x in [x for x in D.objects if x.get('est_base')]: E['montar'](x)        # montaje de animación: raíz -> cuello y -> punto de giro -> cabeza
    t = D.texts.new('EST_reajustar.py'); t.write(FUENTE)        # el guion viaja dentro del archivo
    for s in D.screens:
        for ar in s.areas:
            if ar.type == 'VIEW_3D': ar.spaces.active.shading.type = 'SOLID'; ar.spaces.active.shading.color_type = 'MATERIAL'
    cam = D.objects.new('CAM_orto', D.cameras.new('CAM_orto')); col.objects.link(cam)
    cam.data.type = 'ORTHO'; sc.camera = cam; sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.show_object_outline = True
    sc.world = D.worlds.new('Fondo'); sc.world.color = (.93, .93, .93)
    def foto(nombre, centro, ancho, grados, res):
        an = math.radians(grados); c = Vector(centro)
        cam.location = c + Vector((math.sin(an) * 3, -math.cos(an) * 3, 0)); cam.rotation_euler = Euler((math.pi / 2, 0, an)); cam.data.ortho_scale = ancho
        sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = PR.R.base(PR.R.BASE_ESTILIZADA, nombre); bpy.ops.render.render(write_still=True)
    ej.hide_render = True; pei.hide_render = True; rep_.hide_render = True
    for tag, deg in (('frente', 0), ('tres-cuartos', -38), ('perfil', -90)): foto(tag, (0, -.05, .075), .40, deg, (900, 900))
    pei.hide_render = True; pelos = [D.objects[n] for n in ('EST_cabeza_pelo', 'EST_cabeza_mechones', 'EST_cabeza_pelo_extra') if n in D.objects]
    for x in pelos: x.hide_render = True
    foto('sin-pelo', (0, -.05, .075), .40, -38, (900, 900))
    foto('ojos', (0, -.09, .112), .15, -14, (1500, 750))
    foto('boca', (0, -.09, .045), .11, -25, (1300, 800))
    foto('detalle', (.02, -.09, .07), .17, -62, (1100, 1100))
    for x in pelos: x.hide_render = False
    ej.hide_render = False
    foto('fila', (.8, 0, .05), 2.1, 0, (2000, 560))
    ej.hide_render = True; pei.hide_render = False
    for x in D.objects:
        if x.name.startswith('EST_cabeza'): x.hide_render = True
    foto('peinados-frente', (1.17, .45, .11), 2.75, 0, (2800, 380))
    for x in D.objects:
        if x.get('est_base') and x.name.startswith('PEI_'): E['raiz_de'](x).rotation_euler = (0, 0, math.radians(50))
    foto('peinados-tres-cuartos', (1.17, .45, .11), 2.75, 0, (2800, 380))
    for x in D.objects:
        if x.get('est_base') and x.name.startswith('PEI_'): E['raiz_de'](x).rotation_euler = (0, 0, math.radians(180))
    foto('peinados-detras', (1.17, .45, .11), 2.75, 0, (2800, 380))
    for x in D.objects:
        if x.get('est_base') and x.name.startswith('PEI_'): E['raiz_de'](x).rotation_euler = (0, 0, 0)
        if x.name.startswith('EST_cabeza'): x.hide_render = False
    ej.hide_render = True; col.hide_render = True; pei.hide_render = True; rep_.hide_render = False
    for tag, deg in (('frente', 0), ('tres-cuartos', 50), ('perfil', 90)):
        for x in D.objects:
            if x.get('est_base') and x.name.startswith('REP_'): E['raiz_de'](x).rotation_euler = (0, 0, math.radians(deg))
        foto('reparto-%s' % tag, (.96, -.5, .06), 2.3, 0, (2800, 560))
    for x in D.objects:
        if x.get('est_base') and x.name.startswith('REP_'): E['raiz_de'](x).rotation_euler = (0, 0, 0)
    ej.hide_render = False; col.hide_render = False
    D.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=PR.R.base_blend(PR.R.BASE_ESTILIZADA))
    print('OK jaula', len(me.vertices), 'vertices', len(me.polygons), 'caras', sum(1 for p in me.polygons if len(p.vertices) == 4), 'quads', 'aristas abiertas', libres,
          len(head.data.shape_keys.key_blocks), 'claves', len(D.objects), 'objetos')


if __name__ == '__main__': raise SystemExit('Este guion es la primera capa de la base y no se ejecuta suelto: blender -b --factory-startup -P scripts/base_refinada.py')
