# BASE-ESTILIZADA: piezas de personaje estilizado sobre la jaula lisa de la cabeza.
# Dentro de Blender: selecciona una o varias cabezas (objetos con la propiedad est_base) y ejecuta este texto (Alt+P)
# para regenerar ojos, párpados, cejas, boca, pelo y busto según los deslizadores y las propiedades est_* de la cabeza.
# Una pieza con la propiedad personalizada bloqueado = 1 no se regenera (para conservar lo retocado a mano).
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

I4 = Matrix.Identity(4)
# propiedad: (valor, mínimo, máximo, descripción)
PROPS = {
    'ver_zonas': (1, 0, 1, 'Colores por masas (1) o piel (0)'),
    'planos': (1, 0, 1, 'Planos facetados (1) o superficie suavizada (0)'),
    'piezas': (0, 0, 1, 'Piezas de la cara como objetos sobre la cabeza (1) o sin ellas (0)'),
    'ojo_radio': (.015, .006, .03, 'Radio del globo ocular'),
    'ojo_fondo': (.6, .3, 1.0, 'Profundidad del globo (1 = esfera)'),
    'ojo_alto': (.8, .4, 1.3, 'Altura del globo (1 = esfera)'),
    'ojo_dx': (0., -.012, .012, 'Separación de los ojos: los acerca a la nariz (-) o los lleva hacia las sienes (+), en metros. Las cejas los siguen'),
    'pupila': (.5, .2, .8, 'Tamaño de la pupila respecto al globo'),
    'iris': (1.5, 1., 2., 'Tamaño del iris respecto a la pupila (1 = sin iris)'),
    'mirada_x': (0., -40., 40., 'Dirección de la mirada a izquierda/derecha, en grados'),
    'mirada_z': (0., -30., 30., 'Dirección de la mirada arriba/abajo, en grados'),
    'mirada_abre': (0., -15., 25., 'Grados que cada iris se va hacia su sien (+) o hacia la nariz (-). Con ojos juntos la abertura del párpado queda descentrada hacia fuera: subirlo centra el iris y lo separa del lagrimal'),
    'parpado': (52., 10., 100., 'Cierre del párpado en grados'),
    'lagrimal': (0., 0., 1., 'Lagrimal: el ojo se afila y baja hacia la nariz y lleva la carúncula rosada en el rincón (0 = sin lagrimal, almendra simétrica)'),
    'pliegue': (0., 0., 20., 'Pliegue del párpado superior: surco a tantos grados por encima del borde del párpado (0 = sin pliegue, párpado liso)'),
    'pestanas': (0., 0., .004, 'Grosor de la pestaña (0 = sin pestaña)'),
    'rabillo': (0., 0., 1., 'Rabillo de la pestaña: se alarga hacia fuera y hacia arriba en la comisura del ojo (0 = sin rabillo)'),
    'ceja_int': (0., -.014, .01, 'Altura del extremo interior de la ceja'),
    'ceja_ext': (.001, -.01, .01, 'Altura del extremo exterior de la ceja'),
    'ceja_grosor': (.004, .001, .013, 'Grosor de la ceja'),
    'ceja_largo': (1., .6, 1.6, 'Largo de la ceja (1 = el de serie)'),
    'ceja_arco': (.002, 0., .008, 'Arco de la ceja'),
    'sonrisa': (.002, -.012, .012, 'Curva de la boca'),
    'boca_abierta': (0., 0., .02, 'Apertura de la boca'),
    'boca_ancho': (.85, .4, 1.3, 'Ancho de la boca respecto a las comisuras'),
    'labio': (.0016, .0008, .004, 'Grosor del labio'),
    'labio_inf': (1.3, .5, 2.5, 'Grosor del labio inferior respecto al superior'),
    'arco_cupido': (.35, 0., 1., 'Arco de Cupido del labio superior (0 = liso)'),
    'dientes': (1, 0, 2, 'Dientes: 0 ninguno · 1 arriba · 2 arriba y abajo'),
    'dientes_alto': (1., .3, 2., 'Cuánto asoman los dientes al abrir la boca'),
    'lengua': (0, 0, 1, 'Lengua: 0 no · 1 sí (solo luce en bocas muy abiertas)'),
    'nariz_bola': (0., 0., .025, 'Radio de la nariz de bola (0 = nariz de la malla)'),
    'nariz_tamano': (1., .5, 1.6, 'Tamaño de la nariz modelada (ancho y proyección)'),
    'nariz_alas': (1., .55, 1.7, 'Ancho de las alas y la punta de la nariz'),
    'nariz_puente': (1., .55, 1.7, 'Ancho del puente (parte alta de la nariz)'),
    'nariz_arco': (0., -1., 1., 'Perfil del dorso: convexo o aguileño (+), recto (0), cóncavo (-)'),
    'nariz_punta': (0., -1., 1., 'Punta respingona (+) o caída (-)'),
    'nariz_bulbo': (0., -1., 1., 'Punta más redonda y carnosa (+) o más fina (-)'),
    'pelo': (2, 0, 14, 'Peinado (tabla PEINADOS): 0 calvo · 1 corto · 2 tupé · 3 melena · 4 flequillo · 5 moño · 6 de punta · 7 raya al lado · 8 afro · 9 rapado · 10 trenzas · 11 raya en medio · 12 raya en medio con medio flequillo · 13 pincho corto · 14 capas con flequillo de picos'),
    'arrugas': (0, 0, 3, 'Líneas de edad: 0 ninguna · 1 surco nasogeniano · 2 + frente · 3 + ojeras'),
    'pelo_largo': (1., .3, 2.5, 'Largo del pelo que cuelga por debajo de la línea de nacimiento'),
    'pelo_frente': (.164, .14, .19, 'Altura del nacimiento del pelo'),
    'pelo_grosor': (.016, .002, .02, 'Volumen del pelo'),
    'pelo_nuca': (0., -.035, .02, 'Sube (+) o baja (-) la línea de nacimiento del pelo por detrás: de detrás de la oreja a la nuca. Con un recogido, bajarla para que no parezca rapada'),
    'pelo_lados': (0., -.02, .02, 'Sube (+) o baja (-) la línea de nacimiento del pelo sobre la oreja y la sien: bajarla acerca el pelo a la oreja'),
    'nariz_raiz': (0., 0., 1., 'Baja la raíz de la nariz hacia la punta: puente corto, nariz pequeña sin el palo entre los ojos (0 = nace entre los ojos)'),
    'patillas': (0., 0., 1.5, 'Patillas: cuña de pelo delante de la oreja; el valor es hasta dónde bajan (0 = sin patillas, 1 = hasta media oreja)'),
    'bigote': (0, 0, 1, 'Bigote'),
    'perilla': (0, 0, 1, 'Perilla'),
    'oreja': (.031, 0., .06, 'Alto de la oreja (0 = sin oreja)'),
    'oreja_ancho': (.56, .3, .9, 'Ancho de la oreja respecto a su alto'),
    'oreja_detalle': (0., 0., 1., 'Relieve de la oreja: 0 = pabellón liso (cuenco y borde); 1 = hélix, antihélix, concha, trago y lóbulo redondo'),
    'oreja_angulo': (28., 0., 75., 'Cuánto se despega la oreja de la cabeza, en grados'),
    'cuello_radio': (.045, .02, .08, 'Radio del cuello'),
    'cuello_largo': (.065, .0, .3, 'Largo del cuello bajo el mentón (0 = sin cuello)'),
}
EXPR = {'alegre': dict(bi=.002, bo=.002, smile=.007, open=.004, mw=1.1, lid=8),
        'enfado': dict(bi=-.006, bo=.003, smile=-.005, open=0, mw=.9, lid=10, sesgo=16),
        'sorpresa': dict(bi=.006, bo=.006, smile=0, open=.005, mw=.60, lid=-25, jaw=.45),
        'triste': dict(bi=.005, bo=-.004, smile=-.007, open=0, mw=.95, lid=17, sesgo=-10)}
# pose exagerada de cada expresión (valor 2 del control): no es el doble de la normal, está diseñada para que siga leyéndose bien
EXAG = {'alegre': dict(bi=.003, bo=.004, smile=.012, open=.009, mw=1.2, lid=16),
        'enfado': dict(bi=-.010, bo=.005, smile=-.008, open=.002, mw=.85, lid=15, sesgo=26),
        'sorpresa': dict(bi=.010, bo=.010, smile=0, open=.009, mw=.66, lid=-40, jaw=.90),
        'triste': dict(bi=.008, bo=-.007, smile=-.011, open=0, mw=.9, lid=27, sesgo=-16)}
# gestos animables además de las expresiones: (mínimo, máximo, descripción). Izquierda y derecha son las del personaje.
GESTOS = {'parpadeo': (0, 1, 'Parpadeo de los dos ojos'), 'guino_izq': (0, 1, 'Cierra el ojo izquierdo'), 'guino_der': (0, 1, 'Cierra el ojo derecho'),
          'ceja_izq': (-1, 1, 'Sube (+) o baja (-) la ceja izquierda'), 'ceja_der': (-1, 1, 'Sube (+) o baja (-) la ceja derecha'),
          'boca_lado': (-1, 1, 'Boca ladeada: sube la comisura izquierda (+) o la derecha (-)'),
          'mirada_x': (-1, 1, 'Mirada hacia la izquierda (+) o la derecha (-) del personaje'), 'mirada_z': (-1, 1, 'Mirada arriba (+) o abajo (-)'),
          'mandibula': (0, 1, 'Abre la mandíbula: bajan el mentón, la mandíbula y el labio inferior'),
          'boca_o': (0, 1, 'Boca de «o» y «u»: labios juntos hacia el centro y adelantados'), 'boca_e': (0, 1, 'Boca de «e» e «i»: labios estirados a lo ancho, entreabiertos'),
          'pelo_x': (-1, 1, 'Arrastre del pelo: las puntas se van hacia la izquierda (+) o la derecha (-) del personaje'),
          'pelo_y': (-1, 1, 'Arrastre del pelo: las puntas se van hacia atrás (+) o hacia delante (-)')}
# masas de la cabeza (como en la referencia de planos de color)
MASAS = [('Craneo', (.78, .74, .78)), ('Antifaz', (.74, .58, .74)), ('Ojo', (.92, .82, .50)), ('Nariz', (.86, .34, .38)),
         ('Mandibula', (.70, .72, .48)), ('Hocico', (.66, .70, .66)), ('Oreja', (.96, .70, .40)), ('Frente', (.90, .82, .84)), ('Pomulo', (.95, .64, .64)), ('Menton', (.42, .58, .46))]
MASA_DE = dict(craneo=1, frente=1, sien=1, ceja=2, pomulo=2, ojo=3, nariz=4, mejilla=5, mandibula=5, boca=6, menton=6, oreja=7)
COLOR_CUELLO = (.96, .68, .58); COLOR_PELO = (.52, .50, .54); COLOR_PIEL = (.93, .74, .62); COLOR_ROPA = (.45, .50, .58)


def zona_de(s, y, z):
    if s > .066 and -.065 < y < .0 and .045 < z < .13: return 'oreja'
    if abs(s - .032) < .02 and y < -.10 and .095 < z < .118: return 'ojo'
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


def masa_de(s, y, z):
    """Masas grandes y limpias, como en la referencia: antifaz de oreja a oreja, nariz, mandíbula, hocico, cráneo."""
    zn = zona_de(s, y, z)
    if zn == 'oreja': return 7
    if zn == 'nariz': return 4
    if .010 < s < .058 and y < -.10 and .092 < z < .121: return 3
    if s < .034 and y < -.11 and z < .058: return 6
    if y < -.03 and .085 <= z < .135: return 2
    if y < -.01 and z < .085: return 5
    return 1


def mat(name, col):
    m = bpy.data.materials.get(name)
    if m: return m                      # no se pisa un material ya creado (puede estar retocado)
    m = bpy.data.materials.new(name); m.diffuse_color = (*col, 1); m.use_nodes = True
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b: b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .6
    return m


def color(name, col):
    m = mat(name, col); m.diffuse_color = (*col, 1)
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
    if b: b.inputs['Base Color'].default_value = (*col, 1)
    return m


def preparar(o):
    """Propiedades est_* y expr_* con sus rangos."""
    o['est_base'] = 1
    for k, (v, lo, hi, d) in PROPS.items():
        t = type(v); o['est_' + k] = t(o.get('est_' + k, v))
        o.id_properties_ui('est_' + k).update(min=t(lo), max=t(hi), soft_min=t(lo), soft_max=t(hi), description=d)
    for k in EXPR:
        if 'expr_' + k not in o: o['expr_' + k] = 0.0
        o.id_properties_ui('expr_' + k).update(min=0.0, max=2.0, soft_min=0.0, soft_max=1.0, description='Expresión ' + k + ' (por encima de 1 exagera)')
    for k, (lo, hi, d) in GESTOS.items():
        if 'expr_' + k not in o: o['expr_' + k] = 0.0
        o.id_properties_ui('expr_' + k).update(min=float(lo), max=float(hi), soft_min=float(lo), soft_max=float(hi), description=d)


def marcar_zonas(o):
    """Guarda en cada cara la masa a la que pertenece (según la forma en reposo)."""
    me = o.data; a = me.attributes.get('est_zona') or me.attributes.new('est_zona', 'INT', 'FACE')
    for p in me.polygons: a.data[p.index].value = masa_de(abs(p.center.x), p.center.y, p.center.z)


def tapas_quads(o):
    """Sustituye los abanicos de triángulos de la coronilla y de debajo del mentón por tapas de 4x4 quads.
    Conserva los deslizadores: cada punto nuevo se calcula también en cada shape key. No hace nada si ya está hecho."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    polos = [v for v in bm.verts if len(v.link_faces) == 16 and all(len(f.verts) == 3 for f in v.link_faces)]
    if not polos: bm.free(); return 0
    capas = [bm.verts.layers.shape[k] for k in bm.verts.layers.shape.keys()]
    lee = [lambda v: v.co.copy()] + [(lambda v, c=c: v[c].copy()) for c in capas]
    for ap in polos:
        viejas = list(ap.link_faces); vec = {}
        for f in viejas:
            a, b = [v for v in f.verts if v is not ap]; vec.setdefault(a, []).append(b); vec.setdefault(b, []).append(a)
        v0 = min((v for v in vec if abs(v.co.x) < 1e-6), key=lambda v: v.co.y); ring = [v0, max(vec[v0], key=lambda v: v.co.x)]
        while len(ring) < 16: ring.append([v for v in vec[ring[-1]] if v is not ring[-2]][0])
        G = [[None] * 5 for _ in range(5)]
        for i in range(5):
            G[i][0] = ring[(14 + i) % 16]; G[i][4] = ring[10 - i]
        for j in range(5):
            G[4][j] = ring[2 + j]; G[0][j] = ring[14 - j]
        nuevos = [(i, j, bm.verts.new(ap.co)) for i in range(1, 4) for j in range(1, 4)]
        for i, j, v in nuevos: G[i][j] = v
        def coons(L, s_, t, i, j):
            return ((1 - t) * L(G[i][0]) + t * L(G[i][4]) + (1 - s_) * L(G[0][j]) + s_ * L(G[4][j])
                    - ((1 - s_) * (1 - t) * L(G[0][0]) + s_ * (1 - t) * L(G[4][0]) + (1 - s_) * t * L(G[0][4]) + s_ * t * L(G[4][4])))
        for k, L in enumerate(lee):
            cima = L(ap) - coons(L, .5, .5, 2, 2)
            for i, j, v in nuevos:
                s_, t = i / 4, j / 4; q = coons(L, s_, t, i, j) + cima * (16 * s_ * (1 - s_) * t * (1 - t))
                if k == 0: v.co = q
                else: v[capas[k - 1]] = q
        for i in range(4):
            for j in range(4): bm.faces.new([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], viejas[0])
        bmesh.ops.delete(bm, geom=[ap], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); o.data.update(); return len(polos)



# --- deslizadores de FORMA de la cabeza (no de tamaño): cada uno es un campo de desplazamiento sobre la posición del vértice,
#     así que vale para cualquier cabeza de la base. Rango -2..2. construir() añade los que falten.
def _rampa(v, a, b):
    t = max(0., min(1., (v - a) / (b - a))); return t * t * (3 - 2 * t)
def _campana(p, c, s): return math.exp(-.5 * sum(((p[i] - c[i]) / s[i]) ** 2 for i in range(3)))
def _f_menton_punta(p):
    w = (1 - _rampa(p.z, 0., .042)) * _rampa(-p.y, .06, .10); return Vector((-p.x * .36 * w, 0, -.003 * w * (1 - min(1, abs(p.x) / .03))))
def _f_menton_redondo(p):
    w = (1 - _rampa(p.z, 0., .042)) * _rampa(-p.y, .06, .10) * min(1, abs(p.x) / .038) ** 1.5; sg = 1 if p.x > 0 else -1
    return Vector((-sg * .003 * w, .004 * w, .007 * w))
def _f_mandibula_angulo(p):
    sg = 1 if p.x > 0 else -1; w = _campana(p, (sg * .056, -.068, .030), (.020, .030, .020)); return Vector((sg * .004, 0, -.007)) * w
def _f_papada(p):
    w = (1 - _rampa(p.z, 0., .032)) * _rampa(-p.y, .045, .075) * (1 - _rampa(-p.y, .118, .138)) * (1 - _rampa(abs(p.x), .022, .052)); return Vector((0, -.003, -.008)) * w
def _f_pomulos_altos(p):
    sg = 1 if p.x > 0 else -1; w = _campana(p, (sg * .058, -.105, .085), (.020, .025, .020)); return Vector((sg * .002, -.001, .007)) * w
def _f_pomulos_marcados(p):
    sg = 1 if p.x > 0 else -1; w = _campana(p, (sg * .058, -.105, .085), (.020, .025, .018)); w2 = _campana(p, (sg * .052, -.108, .052), (.018, .025, .016))
    return Vector((sg * .006, -.004, 0)) * w + Vector((-sg * .003, .002, 0)) * w2
def _f_mejillas_llenas(p):
    sg = 1 if p.x > 0 else -1; w = _campana(p, (sg * .052, -.108, .052), (.020, .026, .020)); return Vector((sg * .006, -.005, -.001)) * w
def _f_frente_ancha(p):
    w = _rampa(p.z, .110, .135) * (1 - _rampa(p.z, .175, .200)) * _rampa(-p.y, .03, .07); return Vector((p.x * .10 * w, 0, 0))
def _f_frente_alta(p): return Vector((0, 0, .009 * _rampa(p.z, .125, .160)))
def _f_frente_abombada(p):
    w = math.exp(-.5 * ((p.z - .155) / .025) ** 2) * math.exp(-.5 * (p.x / .045) ** 2) * _rampa(-p.y, .07, .11); return Vector((0, -.006 * w, 0))
def _f_sienes(p):
    sg = 1 if p.x > 0 else -1; w = _campana(p, (sg * .068, -.075, .128), (.020, .030, .025)); return Vector((sg * .005 * w, 0, 0))
FORMAS = {'menton_punta': (_f_menton_punta, 'Mentón en punta (+) o ancho y cuadrado (-)'), 'menton_redondo': (_f_menton_redondo, 'Mentón redondeado (+) o de esquinas marcadas (-)'),
          'mandibula_angulo': (_f_mandibula_angulo, 'Ángulo de la mandíbula marcado y bajo (+) o suave y alto (-)'), 'papada': (_f_papada, 'Papada (+) o cuello recogido bajo el mentón (-)'),
          'pomulos_altos': (_f_pomulos_altos, 'Pómulos altos (+) o bajos (-)'), 'pomulos_marcados': (_f_pomulos_marcados, 'Pómulos salientes con mejilla hundida (+) o planos (-)'),
          'mejillas_llenas': (_f_mejillas_llenas, 'Mejillas llenas (+) o chupadas (-)'), 'frente_ancha': (_f_frente_ancha, 'Frente ancha (+) o estrecha (-)'),
          'frente_alta': (_f_frente_alta, 'Frente alta (+) o baja (-)'), 'frente_abombada': (_f_frente_abombada, 'Frente abombada (+) o plana (-)'),
          'sienes': (_f_sienes, 'Sienes llenas (+) o hundidas (-)')}


def claves_forma(o):
    """Añade a la cabeza los deslizadores de FORMAS que le falten. Devuelve cuántos ha añadido."""
    kb = o.data.shape_keys.key_blocks; base = [d.co.copy() for d in kb[0].data]; n = 0
    for nombre, (f, desc) in FORMAS.items():
        if nombre in kb: continue
        sk = o.shape_key_add(name=nombre, from_mix=False); sk.slider_min, sk.slider_max = -2, 2; sk.value = 0; n += 1
        for d, b in zip(sk.data, base): d.co = b + f(b)
    return n



# --- mandíbula: clave ANIMABLE de la cabeza (no es de forma). Gira la parte baja de la cara alrededor de una bisagra a la altura de la oreja.
#     'mandibula_abre' la gobierna expr_mandibula y 'mandibula_sorpresa' (la misma, al 45 %) la gobierna expr_sorpresa.
MAND_EJE = Vector((0, -.045, .060)); MAND_ANG = math.radians(11); MAND_SORPRESA = .45
def _f_mandibula_abre(p):
    w = (1 - _rampa(p.z, .036, .048)) * _rampa(-p.y, .02, .06); q = p - MAND_EJE; c, s_ = math.cos(MAND_ANG), math.sin(MAND_ANG)
    return (Vector((q.x, q.y * c - q.z * s_, q.y * s_ + q.z * c)) - q) * w
MANDIBULA = {'mandibula_abre': (1., 'mandibula', 1, [(0, 0), (1, 1)]), 'mandibula_sorpresa': (MAND_SORPRESA, 'sorpresa', 2, [(0, 0), (2, 2)])}


def claves_mandibula(o):
    """Añade a la cabeza las claves de la mandíbula que falten y las deja a cero y sin gobernar (construir() las vuelve a gobernar al final)."""
    kb = o.data.shape_keys.key_blocks; base = [d.co.copy() for d in kb[0].data]
    for nombre, (k, ctrl, tope, puntos) in MANDIBULA.items():
        sk = kb.get(nombre)
        if sk is None:
            sk = o.shape_key_add(name=nombre, from_mix=False)
            for d, b in zip(sk.data, base): d.co = b + _f_mandibula_abre(b) * k
        try: sk.driver_remove('value')
        except Exception: pass
        sk.slider_min, sk.slider_max = 0, tope; sk.value = 0


def _gobernar(sk, head, ctrl, puntos=None):
    """El valor de la clave sk pasa a ser la suma de los controles expr_<ctrl> de la cabeza (con remapeo opcional por puntos)."""
    try: sk.driver_remove('value')
    except Exception: pass
    fc = sk.driver_add('value'); dr = fc.driver; dr.type = 'SUM'
    for c in ctrl:
        var = dr.variables.new(); var.type = 'SINGLE_PROP'; var.targets[0].id = head; var.targets[0].data_path = '["expr_%s"]' % c
    if puntos:
        for m in list(fc.modifiers): fc.modifiers.remove(m)
        while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
        for x, y in puntos: fc.keyframe_points.insert(x, y).interpolation = 'LINEAR'
        fc.extrapolation = 'CONSTANT'


def raiz_de(o):
    """El objeto que mueve al personaje entero: su control raíz si está montado para animar, o la propia cabeza."""
    return o.parent.parent if o.parent is not None and o.parent.name == o.name + '_giro' and o.parent.parent is not None else o


def montar(o):
    """Montaje de animación de una cabeza: <cabeza>_raiz (mueve, escala y estira todo) -> cuello, y -> <cabeza>_giro (punto de giro en la base
    del cráneo: cabeceo, giro y ladeo) -> cabeza con sus piezas. El cuello se queda quieto cuando la cabeza gira. Se puede llamar varias veces.
    Para estirar y encoger: con la cabeza derecha, escalar la raíz (estira también el cuello); con la cabeza girada, escalar <cabeza>_giro,
    que estira a lo largo de la propia cabeza. Escalar la raíz con la cabeza girada la tuerce (cizalla)."""
    N = o.name; D = bpy.data; piv = Vector(o.get('est_giro', (0, -.046, .035)))
    if raiz_de(o) is o:
        if o.parent is not None: raise RuntimeError('%s ya cuelga de %s: no se monta encima de otro montaje' % (N, o.parent.name))
        mw = o.matrix_world.copy(); raiz = D.objects.new(N + '_raiz', None); giro = D.objects.new(N + '_giro', None)
        for e, tipo, tam in ((raiz, 'CIRCLE', .11), (giro, 'SPHERE', .018)):
            for c in o.users_collection: c.objects.link(e)
            e.empty_display_type = tipo; e.empty_display_size = tam
        raiz.matrix_world = mw; giro.parent = raiz; giro.location = piv
        o.parent = giro; o.matrix_parent_inverse = Matrix.Translation(-piv); o.matrix_basis = Matrix.Identity(4)
    raiz = raiz_de(o); cu = D.objects.get(N + '_cuello')
    if cu is not None: cu.parent = raiz; cu.matrix_parent_inverse = Matrix.Identity(4); cu.matrix_basis = Matrix.Identity(4)
    return raiz


def _libre(name):
    old = bpy.data.objects.get(name)
    if old is None: return True
    if old.get('bloqueado'): return False
    od = old.data; bpy.data.objects.remove(old)
    if od and od.users == 0: bpy.data.meshes.remove(od)
    return True


def _obj(name, me, parent, mats):
    o = bpy.data.objects.new(name, me); me.name = name
    for c in parent.users_collection: c.objects.link(o)
    o.parent = parent
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o


def _mesh(verts, faces, idx=None):
    me = bpy.data.meshes.new('tmp'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if idx:
        for p, mi in zip(me.polygons, idx): p.material_index = mi
    return me


def _elipsoides(items, seg=(20, 12)):
    bm = bmesh.new()
    for c, s, mi, rot in items:
        n0 = len(bm.faces)
        bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1, matrix=Matrix.Translation(c) @ rot @ Matrix.Diagonal((*s, 1)))
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index = mi
    me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); bm.free(); return me


def _esfera_quads(n=6):
    """Esfera unidad hecha de quads (cubo subdividido e inflado): sin polos de muchos lados ni triángulos."""
    V = []; ix = {}; F = []
    def vert(p):
        k = tuple(round((c + 1) * n / 2) for c in p)
        if k not in ix: ix[k] = len(V); V.append(Vector(p).normalized())
        return ix[k]
    for ax in range(3):
        for sg in (1, -1):
            for i in range(n):
                for j in range(n):
                    q = []
                    for a_, b_ in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        p = [0, 0, 0]; p[ax] = sg; p[(ax + 1) % 3] = 2 * a_ / n - 1; p[(ax + 2) % 3] = 2 * b_ / n - 1; q.append(vert(p))
                    F.append(q if sg > 0 else q[::-1])
    return V, F


def _casquete(eje, ang, n=6, kz=1.0):
    """Disco de quads tendido sobre la esfera unidad alrededor de eje, de radio angular ang (kz lo alarga en vertical)."""
    eje = eje.normalized(); e1 = eje.cross(Vector((0, 0, 1))).normalized(); e2 = e1.cross(eje); V = []
    for i in range(n + 1):
        for j in range(n + 1):
            a_ = 2 * i / n - 1; b_ = 2 * j / n - 1; t = (e1 * (a_ * math.sqrt(1 - b_ * b_ / 2)) + e2 * (b_ * math.sqrt(1 - a_ * a_ / 2) * kz)) * ang
            la = min(t.length, 1.45); V.append(eje * math.cos(la) + (t.normalized() * math.sin(la) if la > 1e-9 else Vector()))
    F = [[i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1] for i in range(n) for j in range(n)]
    if (V[F[0][1]] - V[F[0][0]]).cross(V[F[0][3]] - V[F[0][0]]).dot(eje) < 0: F = [f[::-1] for f in F]
    return V, F


def _tubo(path, rad, closed=False, seg=8, flat=(1, 1), up=Vector((0, -1, 0)), base=0):
    n = len(path); V = []; F = []
    for i in range(n):
        a = path[(i - 1) % n] if (closed or i > 0) else path[i]; b = path[(i + 1) % n] if (closed or i < n - 1) else path[i]
        t = (b - a).normalized(); bb = t.cross(up).normalized(); nn = bb.cross(t)
        for k in range(seg):
            an = 2 * math.pi * k / seg
            V.append(path[i] + (nn * math.cos(an) * flat[0] + bb * math.sin(an) * flat[1]) * rad[i])
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(seg):
            k2 = (k + 1) % seg
            F.append([base + i * seg + k, base + i * seg + k2, base + j * seg + k2, base + j * seg + k])
    if not closed:
        F.append([base + k for k in range(seg)][::-1]); F.append([base + (n - 1) * seg + k for k in range(seg)])
    return V, F


def _claves(o, head, variantes):
    o.shape_key_add(name='Basis')
    for nm, verts in variantes.items():
        sk = o.shape_key_add(name=nm); sk.slider_min, sk.slider_max = 0, 2          # hasta 2: exageración
        for d, v in zip(sk.data, verts): d.co = v
        dr = sk.driver_add('value').driver; dr.type = 'AVERAGE'
        var = dr.variables.new(); var.type = 'SINGLE_PROP'; var.targets[0].id = head; var.targets[0].data_path = '["expr_%s"]' % nm



def _clave(o, head, nombre, verts, ctrl, lo=0, hi=1, puntos=None, lado=0):
    """Clave de forma gobernada por la suma de los controles expr_<ctrl> de la cabeza.
    lado = +1/-1 deja solo la mitad izquierda/derecha del personaje (x > 0 / x < 0). puntos = [(control, valor)…] remapea el control."""
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    base = [d.co.copy() for d in o.data.shape_keys.key_blocks[0].data]
    sk = o.shape_key_add(name=nombre); sk.slider_min, sk.slider_max = lo, hi
    for d, v, b in zip(sk.data, verts, base): d.co = v if lado == 0 or b.x * lado > 0 else b
    fc = sk.driver_add('value'); dr = fc.driver; dr.type = 'SUM'
    for c in ctrl:
        var = dr.variables.new(); var.type = 'SINGLE_PROP'; var.targets[0].id = head; var.targets[0].data_path = '["expr_%s"]' % c
    if puntos:
        for m in list(fc.modifiers): fc.modifiers.remove(m)
        while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
        for x, y in puntos: fc.keyframe_points.insert(x, y).interpolation = 'LINEAR'
        fc.extrapolation = 'CONSTANT'



def _expr(o, head, f):
    """Claves de las expresiones de un objeto. f(e) da los vértices para una entrada de EXPR o de EXAG.
    Cada expresión tiene dos tramos: de 0 a 1 llega a la pose normal y de 1 a 2 sigue hasta la pose exagerada (EXAG), diseñada aparte."""
    normal = {nm: f(e) for nm, e in EXPR.items()}
    for nm, k1 in normal.items(): _clave(o, head, nm, k1, [nm], puntos=[(0, 0), (1, 1)])
    base = [d.co.copy() for d in o.data.shape_keys.key_blocks[0].data]
    for nm, k1 in normal.items(): _clave(o, head, nm + '_max', [b + (x - k) for b, x, k in zip(base, f(EXAG[nm]), k1)], [nm], puntos=[(1, 0), (2, 1)])


def _puntos(B, M, me=None):
    a = me.attributes.get('est_punto') if me else None
    if a:                                   # jaula con puntos marcados
        cod = [d.value for d in a.data]; de = lambda c: [M[i] for i, v in enumerate(cod) if v == c]
        ojo = [q for q in de(1) if q.x > 0]
        return {'eye_c': sum(ojo, Vector()) / len(ojo), 'tip': de(2)[0], 'mouth': de(3)[0], 'corner': max(de(4), key=lambda q: q.x), 'chin': de(5)[0],
                'forehead': de(6)[0], 'chin_bot': de(7)[0], 'hairline': de(8)[0]}
    R = range(len(B))
    def sel(f): return [i for i in R if f(B[i])]
    seam = lambda p: abs(p.x) < 1e-4
    eye = sel(lambda p: p.x > 0 and abs(p.x - .032) < .02 and p.y < -.10 and .095 < p.z < .118)
    L = {'eye_c': sum((M[i] for i in eye), Vector()) / len(eye)}
    L['tip'] = M[min(sel(lambda p: seam(p) and .058 < p.z < .09), key=lambda i: B[i].y)]
    L['mouth'] = M[min(sel(lambda p: seam(p) and p.y < -.125), key=lambda i: abs(B[i].z - .044))]
    L['corner'] = M[max(sel(lambda p: 0 < p.x < .035 and p.y < -.115 and abs(p.z - .044) < .008), key=lambda i: B[i].x)]
    L['chin'] = M[min(sel(lambda p: seam(p) and p.z < .03 and p.y < -.10), key=lambda i: B[i].y)]
    fh = sel(lambda p: seam(p) and p.y < -.07 and .15 < p.z < .17)
    L['forehead'] = sum((M[i] for i in fh), Vector()) / len(fh)
    return L


# --- piezas de la cara, trazadas sobre _ref/estilizada_planos.png
# Cada punto del contorno: ('f', x, z) leído en la vista de frente o ('s', y, z) leído en el perfil. Medidas en metros, lado derecho.
# medio=True: se da la mitad derecha, de arriba abajo por el eje, y se refleja. par=True: contorno completo de la pieza derecha; se duplica reflejada.
K = .001157     # metros por píxel de la vista de frente (ojo a z=.107, mentón a z=0)
def _f(dx, py): return ('f', dx * K, (262.5 - py) * K)
PIEZAS = {
    'antifaz': dict(masa='Antifaz', sep=.0015, junta=.0009, gr=.0030, medio=True, pts=[_f(0, 145.5), _f(30, 144.5), _f(55.5, 145.5), _f(58, 150), _f(58.5, 182.5), _f(49, 191), _f(13, 190), _f(0, 190)]),
    'patillas': dict(masa='Antifaz', sep=.0012, gr=.0026, par=True, pts=[_f(58.6, 169.5), ('s', -.050, .1075), ('s', -.030, .1075), ('s', -.030, .1015), ('s', -.050, .1015), _f(58.6, 175)]),
    'pomulos': dict(masa='Pomulo', sep=.0019, junta=.0009, gr=.0030, par=True, pts=[_f(13, 190.6), _f(49, 191.6), _f(56.5, 184.5), _f(56.5, 198.5), _f(31.5, 215.5), _f(15.5, 209), _f(15, 203)]),
    'mandibula': dict(masa='Mandibula', sep=.0011, junta=.0009, gr=.0030, par=True, pts=[_f(31.5, 217.2), _f(50, 206.5), ('s', -.072, .079), ('s', -.064, .088), ('s', -.044, .087), ('s', -.050, .062),
                      ('s', -.059, .040), ('s', -.085, .024), _f(29.5, 253), _f(20, 250.5), _f(25.5, 236), _f(29.5, 222.5)]),
    'hocico': dict(masa='Hocico', sep=.0015, junta=.0009, gr=.0030, medio=True, pts=[_f(0, 210.5), _f(15, 209.6), _f(31, 216.6), _f(29, 222.5), _f(25, 236), _f(19, 250), _f(14, 255), _f(0, 256.5)]),
    'cuencas': dict(masa='Ojo', sep=.0048, gr=.0030, par=True, redondo=2, pts=[_f(48, 156.3), _f(22, 156.3), _f(16.5, 170), _f(23, 183), _f(47, 183), _f(55.5, 170)]),
    'menton': dict(masa='Menton', sep=.0048, gr=.0030, entero=True, redondo=1, pts=[('f', .0185 * math.cos(math.radians(a)), .0170 + .0120 * math.sin(math.radians(a))) for a in range(0, 360, 30)]),
}
# nariz: rejilla de quads de la raíz a la base (filas) y del eje al apoyo en la cara (columnas del lado derecho), con cara inferior.
# Columnas: 0 eje / columela · 1 arista del dorso / borde de la columela · 2 centro de la fosa · 3 ala · 4 apoyo en la cara (metido bajo las placas)
# Las fosas nasales se abren en la cara inferior: filas 5-7, columnas 1-3 (ver FOSA), con un bucle de borde y un fondo hundido.
NARIZ = [
    [(0, -.1385, .114), (.0035, -.1380, .114), (.0065, -.1368, .114), (.0085, -.1350, .114), (.0105, -.1310, .114)],     # 0 raíz
    [(0, -.1445, .103), (.0040, -.1440, .103), (.0075, -.1415, .103), (.0100, -.1380, .103), (.0125, -.1320, .103)],     # 1 dorso alto
    [(0, -.1510, .091), (.0045, -.1500, .091), (.0090, -.1460, .091), (.0120, -.1410, .091), (.0150, -.1340, .091)],     # 2 dorso medio
    [(0, -.1580, .081), (.0055, -.1570, .081), (.0110, -.1510, .081), (.0155, -.1440, .080), (.0185, -.1350, .079)],     # 3 sobre la punta
    [(0, -.1630, .074), (.0065, -.1610, .074), (.0125, -.1540, .073), (.0180, -.1450, .072), (.0200, -.1360, .071)],     # 4 punta y alto del ala
    [(0, -.1600, .0675), (.0050, -.1585, .0670), (.0110, -.1530, .0655), (.0175, -.1450, .0660), (.0195, -.1370, .0660)], # 5 bajo la punta: empieza la cara inferior
    [(0, -.1530, .0640), (.0035, -.1520, .0635), (.0090, -.1490, .0630), (.0150, -.1430, .0640), (.0170, -.1370, .0640)], # 6 centro de la cara inferior
    [(0, -.1440, .0625), (.0030, -.1435, .0625), (.0080, -.1420, .0625), (.0125, -.1395, .0625), (.0140, -.1365, .0625)], # 7 base, sobre el labio
]
FOSA = dict(filas=(5, 7), cols=(1, 3), borde=.0011, fondo=Vector((0, .0018, .0050)), cierre=.55)


def _nariz(adaptar=None, apoyar=None):
    """Malla de la nariz con las fosas nasales: (malla, nº de caras de fosa). adaptar(Vector) -> Vector la ajusta a la cabeza."""
    C = len(NARIZ[0]); nc = 2 * C - 1; nf = len(NARIZ); bm = bmesh.new(); G = []
    for fila in NARIZ: G.append([bm.verts.new((-x, y, z)) for x, y, z in fila[:0:-1]] + [bm.verts.new(q) for q in fila])
    caras = {}
    for r_ in range(nf - 1):
        for c_ in range(nc - 1): caras[r_, c_] = bm.faces.new([G[r_][c_], G[r_][c_ + 1], G[r_ + 1][c_ + 1], G[r_ + 1][c_]])
    if adaptar:
        for v in bm.verts: v.co = adaptar(v.co)
    if apoyar:          # el contorno se asienta sobre la cara: la nariz nace de ella sin escalón
        for r_ in range(nf):
            for c_ in range(nc):
                if r_ in (0, nf - 1) or c_ in (0, nc - 1): G[r_][c_].co = apoyar(G[r_][c_].co)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if caras[nf // 2, C - 1].normal.y > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    (f0, f1), (c0, c1) = FOSA['filas'], FOSA['cols']; n_fosa = 0
    for lado in (1, -1):
        cols = range(C - 1 + c0, C - 1 + c1) if lado > 0 else range(C - 1 - c1, C - 1 - c0)
        fs = [caras[r_, c_] for r_ in range(f0, f1) for c_ in cols]
        bmesh.ops.inset_region(bm, faces=fs, thickness=FOSA['borde'], depth=0, use_even_offset=True, use_boundary=True)       # bucle que sujeta el borde
        bmesh.ops.inset_region(bm, faces=fs, thickness=FOSA['borde'] * .8, depth=0, use_even_offset=True, use_boundary=True)  # pared de la fosa
        vs = {v for f in fs for v in f.verts}; cen = sum((v.co for v in vs), Vector()) / len(vs)
        for v in vs: v.co = cen + (v.co - cen) * FOSA['cierre'] + FOSA['fondo']
        for f in fs: f.material_index = 1
        n_fosa += len(fs)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); bm.free(); return me, n_fosa


# --- piezas que una capa posterior puede sustituir (refinado.py lo hace): se buscan por nombre al construir, así que basta redefinirlas.
OJO = dict(cierre=112., tope=110.)      # cierre: grados del párpado en el parpadeo completo · tope: máximo que admite el borde de arriba
def _parpado_abajo(theta):
    """Grados a los que queda el borde del párpado de abajo cuando el de arriba está cerrado theta grados."""
    return -50 + (theta - 52) * .3
def _asentar_parpado(V, sup, NA):
    """Último retoque de los vértices del párpado sin cuenca (V, por columnas de NA + 1 vértices, del contorno al borde). Aquí no hace nada."""
    return V
def _labio_anillos(pr, fondo):
    """Anillos del labio, de fuera a dentro: (ensanche, parte del alto del labio, saliente, junta). pr: saliente del labio; fondo: el de la pared.
    El último es la pared interior; los demás son labio."""
    return [(.0022, 1, .0002), (.0010, .55, pr), (0, 0, pr * .45, -.0003), (-.0005, 0, fondo)]      # borde · cresta · filo interior · pared
def _labio_volumen(g): return 1., 1.      # cuánto sale el labio de arriba y el de abajo respecto a lo que da est_labio
def _hay_pestanas(g): return g('pestanas') > 0
def _pestana(arc, abajo, g, r, centro, base, sup=None):
    """Malla (vértices, caras) de las pestañas de un ojo. arc, abajo: borde libre del párpado de arriba y del de abajo; g: propiedades est_*;
    r: radio del ojo; centro: el del globo; sup: la superficie de la cabeza (closest_point_on_mesh). Aquí solo la de arriba."""
    grosor, rabillo = g('pestanas'), g('rabillo'); m = len(arc); rad = [grosor * (.25 + .75 * math.sin(math.pi * i / (m - 1))) for i in range(m)]
    if rabillo > 0:            # rabillo: la pestaña sigue más allá de la comisura, hacia fuera y hacia arriba, y se afila
        arc = list(arc)
        if abs(arc[0].x) > abs(arc[-1].x): arc.reverse()
        t_ = (arc[-1] - arc[-3]).normalized(); d_r = (t_ * .75 + Vector((0, -.15, .55))).normalized(); lr = r * .42 * rabillo; r0 = grosor * .62; rad[-1] = r0; rad[-2] = max(rad[-2], r0)
        for k_ in (1, 2, 3): arc.append(arc[m - 1] + d_r * (lr * k_ / 3) + Vector((0, 0, lr * .12 * (k_ / 3) ** 2))); rad.append(r0 * (1 - k_ / 3.2))
    return _tubo(arc, rad, seg=6, base=base, up=Vector((0, 0, 1)))
def _oreja(g, lado, cz):
    """Malla (vértices, caras) de las dos orejas. lado(y, z): x de la piel en el costado; cz: altura del ojo."""
    h = g('oreja'); W = h * g('oreja_ancho'); an = math.radians(g('oreja_angulo')); zc = cz - .013; yc = -.020; xs = lado(yc - W, zc); det = g('oreja_detalle'); n = 14 if det > 0 else 8; Df = .0065 * h / .031
    sm = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t)))
    V = []; F = []
    for sg in (1, -1):
        b0 = len(V)
        for i in range(n + 1):
            for j_ in range(n + 1):
                a_ = 2 * i / n - 1; b_ = 2 * j_ / n - 1; da = a_ * math.sqrt(1 - b_ * b_ / 2); db = b_ * math.sqrt(1 - a_ * a_ / 2); rho = math.hypot(da, db)
                u = da * W * (1 + .25 * db) + .14 * W * db; v = db * h                    # más ancha arriba, lóbulo estrecho, inclinada hacia atrás
                w = Df * (.12 + .88 * rho ** 2.2) * (.2 + .8 * (da + 1) / 2) + Df * .5 * sm((rho - .6) / .25) * sm((da + .85) / .6)      # cuenco + hélix
                if det > 0:      # relieve: hélix (reborde arriba y detrás), antihélix (segundo pliegue, más suave), concha (cuenco hondo junto al conducto), trago y lóbulo liso y redondo
                    gau = lambda x, y, cx_, cy_, sx_, sy_: math.exp(-(((x - cx_) / sx_) ** 2 + ((y - cy_) / sy_) ** 2))
                    w2 = (.10 + .45 * rho ** 2) * (.25 + .75 * (da + 1) / 2)
                    w2 += .60 * sm((rho - .70) / .16) * sm((db + .50) / .35) * sm((da + .80) / .35)
                    w2 += .42 * math.exp(-((rho - .46) / .11) ** 2) * sm((da + .15) / .30) * sm((db + .55) / .30)
                    w2 -= .30 * gau(da, db, -.20, -.08, .30, .34)
                    w2 += .40 * gau(da, db, -.80, -.10, .15, .20)
                    w = w * (1 - det) + Df * w2 * det
                    u = u * (1 - det) + (da * W * (1 + .16 * db) + .10 * W * db) * det; v = db * h * (1 - .05 * det * max(0., -db))
                d = u + W
                V.append(Vector((sg * (xs - .0025 + d * math.sin(an) + w * math.cos(an)), yc - W + d * math.cos(an) - w * math.sin(an), zc + v)))
        fs = [[b0 + i * (n + 1) + k, b0 + (i + 1) * (n + 1) + k, b0 + (i + 1) * (n + 1) + k + 1, b0 + i * (n + 1) + k + 1] for i in range(n) for k in range(n)]
        q = fs[len(fs) // 2]
        if (V[q[1]] - V[q[0]]).cross(V[q[3]] - V[q[0]]).x * sg < 0: fs = [f[::-1] for f in fs]
        F += fs
    return V, F


# --- pelo: cada peinado es una línea de nacimiento + una lista de mechones. Añadir una entrada aquí crea un peinado nuevo.
# linea(F): por dónde nace el pelo. Lista de (ángulo, altura z): ángulo 0 = frente, 90 = lado, 180 = nuca; F = est_pelo_frente.
# mechones: cada uno un volumen barrido a lo largo de un camino de puntos (ángulo, t, despegue):
#     ángulo como arriba (negativo = lado izquierdo) · t = 0 coronilla, 1 línea de nacimiento, >1 cuelga por debajo · despegue en metros sobre el cráneo
#     w = medio ancho · g = medio grosor · punta=True acaba afilado · par=True añade el reflejado
def _linea(F, sien=.128, patilla=.112, nuca=.075): return [(0, F), (40, F + .005), (62, sien), (80, patilla), (96, .130), (124, .120), (150, nuca + .012), (180, nuca)]
PEINADOS = {
    1: dict(nombre='corto', grosor=.5, linea=_linea, mechones=[]),
    2: dict(nombre='tupe', grosor=1, linea=_linea, mechones=[
        dict(p=[(0, 1.00, .006), (0, .90, .030), (0, .70, .046), (0, .45, .032), (0, .22, .010)], w=.050, g=.020),        # onda central hacia atrás
        dict(p=[(56, .96, .004), (50, .72, .012), (40, .46, .013), (28, .24, .006)], w=.030, g=.011, par=True)]),
    3: dict(nombre='melena', grosor=.8, linea=lambda F: _linea(F, patilla=.118), mechones=[
        dict(p=[(-34, .55, .006), (-12, .88, .012), (14, 1.04, .013), (40, 1.14, .009)], w=.024, g=.009),
        dict(p=[(180, .40, .004), (180, .85, .009), (180, 1.25, .013), (180, 2.05, .014)], w=.042, g=.014),
        dict(p=[(150, .40, .004), (150, .85, .009), (150, 1.25, .013), (150, 2.05, .014)], w=.042, g=.014, par=True),
        dict(p=[(118, .40, .004), (118, .85, .010), (118, 1.20, .017), (120, 2.00, .017)], w=.040, g=.013, par=True),
        dict(p=[(88, .45, .004), (86, .85, .008), (84, 1.20, .011), (88, 1.85, .012)], w=.028, g=.011, par=True)]),
    4: dict(nombre='flequillo', grosor=.8, linea=lambda F: _linea(F, patilla=.105, nuca=.068), mechones=[
        dict(p=[(a, .50, .004), (a, .85, .009), (a, 1.02, .012), (a, 1.30, .010)], w=.026, g=.009) for a in (-48, -24, 0, 24, 48)]),
    5: dict(nombre='mono', grosor=.45, linea=lambda F: _linea(F, patilla=.120, nuca=.085), mechones=[
        dict(p=[(180, .30, .016), (180, .42, .040), (180, .54, .016)], w=.030, g=.030),
        dict(p=[(-20, .70, .004), (0, .92, .008), (22, .99, .007)], w=.016, g=.007)]),
    6: dict(nombre='punta', grosor=.5, linea=_linea, mechones=
        [dict(p=[(0, .00, .004), (0, .04, .036), (0, .10, .066)], w=.020, g=.020, punta=True)] +
        [dict(p=[(a, .32, .004), (a, .46, .030), (a, .56, .058)], w=.019, g=.019, punta=True) for a in (0, 60, 120, 180, -120, -60)] +
        [dict(p=[(a, .66, .004), (a, .80, .024), (a, .90, .046)], w=.016, g=.016, punta=True) for a in (30, 150, -150, -30)]),
    7: dict(nombre='raya', grosor=.7, linea=_linea, mechones=[
        dict(p=[(-62, .36, .006), (-22, .62, .017), (22, .86, .021), (58, 1.06, .014)], w=.040, g=.013),
        dict(p=[(-66, .40, .005), (-78, .78, .008), (-84, 1.10, .008)], w=.026, g=.009)]),
    8: dict(nombre='afro', grosor=2.3, linea=lambda F: _linea(F, sien=.132, patilla=.122, nuca=.082), mechones=[]),                 # casco grueso y redondo: el volumen lo da pelo_grosor
    9: dict(nombre='rapado', grosor=.3, linea=_linea, mechones=[]),
    10: dict(nombre='trenzas', grosor=.55, linea=lambda F: _linea(F, patilla=.118), mechones=
        [dict(p=[(a, .30, .004), (a, .75, .007), (a, 1.15, .010), (a, 1.95, .010)], w=.013, g=.010, par=True) for a in (84, 104, 124, 144, 164)] +
        [dict(p=[(180, .30, .004), (180, .75, .007), (180, 1.15, .010), (180, 1.95, .010)], w=.013, g=.010)]),
    11: dict(nombre='raya_en_medio', grosor=.6, recoge=.022, linea=lambda F: _linea(F, patilla=.118), mechones=[                  # melena lisa con raya al medio
        dict(p=[(8, .16, .002), (28, .42, .005), (60, .72, .008), (82, .98, .010), (90, 1.35, .010), (92, 2.10, .009)], w=.024, g=.009, par=True, fino=True)] +     # cortina que enmarca la cara
        [dict(p=[(a, .14, .002), (a, .55, .006), (a, .95, .009), (a, 1.30, .011), (a, 1.75, .011), (a, l_, .010)], w=.027, g=.011, par=True, fino=True)        # mechones finos y solapados, peinados desde la coronilla
         for a, l_ in ((100, 2.15), (116, 2.20), (132, 2.25), (148, 2.30), (164, 2.30), (178, 2.30))]),
}
# 12: la melena de raya en medio con medio flequillo a la izquierda del personaje (la derecha de quien mira). No es un mechón añadido: es la propia
# cortina de ese lado, que baja barriendo la frente antes de irse a la sien y caer con el resto de la melena
PEINADOS[12] = dict(PEINADOS[11], nombre='raya_medio_flequillo', mechones=[
    dict(p=[(-a, t, d) for a, t, d in PEINADOS[11]['mechones'][0]['p']], w=.024, g=.009, fino=True),                                                   # cortina del otro lado, como en el 11
    # flequillo: bajo en la coronilla (sin cresta), despegado sobre la frente (volumen) y, al caer, por delante de la melena y más corto que ella:
    # así se lee como una capa propia y no como parte del mechón de al lado
    dict(p=[(8, .16, .002), (18, .48, .005), (34, .80, .011), (54, .96, .020), (74, 1.01, .022), (88, 1.16, .021), (93, 1.42, .019), (95, 1.72, .016)], w=.024, g=.011, fino=True)] +
    # el flequillo cae donde en el 11 cae el primer mechón lateral: en ese lado ocupa su sitio (si estuvieran los dos se atravesarían)
    [dict(m, par=False, p=[(-a, t, d) for a, t, d in m['p']]) if m['p'][0][0] == 100 else m for m in PEINADOS[11]['mechones'][1:]])
# 13: pelo corto de punta. Todo el pelo son pinchos: triángulos cortos de base ancha, casi perpendiculares al cráneo, densos y por filas,
# de modo que las bases se funden en una sola masa y solo asoman las puntas (silueta dentada). El flequillo nace en la línea de la frente.
# El casquete solo cierra huecos y hace las sienes. Cada pincho va algo torcido y con largo y altura propios: no un peine.
def _pinchos():
    M = []
    def azar(a, b): return math.sin(a * 12.9898 + b * 78.233) * 43758.5453 % 1          # variación fija: el peinado sale igual cada vez
    for fila, (t0, t1, alza, w, angs) in enumerate((
            (.985, .935, .040, .023, range(-48, 49, 12)),               # flequillo: nace en el borde de la frente; pinchos cortos
            (.87, .81, .050, .025, range(-70, 71, 14)),
            (.69, .63, .056, .025, range(-85, 86, 17)),
            (.49, .43, .056, .025, range(-88, 89, 22)),
            (.26, .18, .054, .024, (-150, -100, -50, 0, 50, 100, 150)), # coronilla
            (.30, .22, .050, .023, range(108, 253, 24)),                # cierra la coronilla por detrás
            (.40, .25, .042, .024, range(102, 259, 14)),                # detrás: la punta sube hacia la coronilla (t baja), así el pincho apunta arriba y atrás
            (.56, .41, .040, .024, range(96, 265, 13)),                 #   y no sale horizontal: visto desde atrás no enseña la base (escamas)
            (.72, .57, .036, .024, range(100, 261, 14)),
            (.87, .73, .030, .022, range(108, 253, 16)),
            (.97, .85, .022, .020, range(116, 245, 16)))):
        for k, a in enumerate(angs):
            r1, r2, r3 = azar(fila, k), azar(k + 7, fila), azar(fila + 3, k + 11)
            fin = t0 + (t1 - t0) * (.7 + .7 * r1); alto = alza * (.72 + .6 * r2) * (1 - .35 * (abs(a) / 90) ** 2 if fila < 4 else 1)     # a los lados, más cortos
            tuerce = (r3 - .5) * 20 + (5 if a >= 0 else -5)                                                                           # grados que se desvía hacia la punta
            M.append(dict(p=[(a + tuerce * f * f, t0 + (fin - t0) * f, .002 + (alto - .002) * f ** .9) for f in (0, .25, .5, .75, 1)], w=w * .84, g=w * .50, llama=True))       # triángulos cortos de base ancha, casi perpendiculares al cráneo
    return M
PEINADOS[13] = dict(nombre='pincho_corto', grosor=.5, linea=lambda F: _linea(F, sien=.136, patilla=.124, nuca=.080), mechones=_pinchos())

# 14: pelo corto a capas. Mechones anchos y planos en forma de hoja, tumbados sobre el cráneo, que salen en abanico desde la coronilla en tres capas
# solapadas (como tejas). La de abajo rebasa la línea de nacimiento: por delante cae sobre la frente como flequillo de picos y a los lados
# se abre hacia fuera. Nada de pinchos de pie: el volumen lo dan las capas y la silueta dentada, las puntas.
def _capas():
    M = []
    def azar(a, b): return math.sin(a * 12.9898 + b * 78.233) * 43758.5453 % 1
    def con_nuca(paso, ini): return sorted(set(range(ini, 181, paso)) | {a + paso // 2 for a in range(ini, 181, paso) if abs(a + paso // 2) > 105 and a + paso // 2 <= 180})   # detrás, el doble de mechones
    for fila, (t0, t1, medio, punta, w, angs) in enumerate((
            (.04, .56, .036, .038, .040, range(-168, 181, 24)),          # coronilla
            (.28, .88, .028, .032, .036, con_nuca(20, -170)),
            (.58, 1.00, .019, .022, .032, con_nuca(15, -172)))):           # borde: flequillo, sienes y, detrás, la capa que acaba justo encima de la cinta
        for k, a in enumerate(angs):
            r1, r2, r3, r4 = azar(fila + 5, k), azar(k + 3, fila), azar(fila + 1, k + 17), azar(k + 29, fila + 2)
            frente = max(0., 1 - abs(a) / 65); lado = math.exp(-((abs(a) - 95) / 35) ** 2); atras = max(0., min(1., (abs(a) - 105) / 25))
            t0_ = t0 - .08 * atras * (fila == 2); t1_ = t1 - (.26 * (fila == 2) + .16 * (fila == 1)) * atras     # detrás las capas son más cortas: escalonadas y sin tapar la cinta
            fin = t0_ + (t1_ + (.22 + .14 * r2) * frente * (fila == 2) - t0_) * (.80 + .36 * r1)
            tuerce = (r3 - .5) * 34 * (1 - .5 * atras) + 9                  # todo el pelo gira un poco hacia el mismo lado, como peinado con la mano
            alto = (.70 + .60 * r4) * (1 - .30 * lado) * (1 - .25 * atras)  # cada mechón a su altura (si van todos iguales forman una cáscara lisa: casco) y menos bulto en las sienes
            lt = punta * alto + .016 * lado * (fila > 0) - .006 * frente * (fila == 2)
            if r2 > .62 and fila < 2: lt += .018                           # mechones rebeldes: uno de cada tres levanta la punta y rompe la silueta
            M.append(dict(p=[(a + tuerce * f * f, t0_ + (fin - t0_) * f, l) for f, l in ((0, .003), (.25, medio * alto * .7), (.5, medio * alto), (.75, medio * alto), (1, lt))],
                          w=w * (.85 + .4 * r2) * (1 - .30 * atras), g=w * .36 * (1 - .30 * atras), llama=True))
    for k, a in enumerate(range(-150, 181, 30)):                           # mechones cortos casi de pie en lo alto: la silueta de arriba queda dentada, no en cúpula
        r1, r2 = azar(k + 41, 7), azar(k + 53, 11); t0 = .10 + .22 * r1
        M.append(dict(p=[(a + 18 * f * f, t0 + (.10 + .08 * r2) * f, l) for f, l in ((0, .004), (.25, .020), (.5, .034), (.75, .045), (1, .052 + .014 * r2))], w=.032, g=.014, llama=True))
    for k, a in enumerate(range(118, 243, 11)):                            # nuca: mechones finos pegados al cuello bajo la cinta, más largos en el centro (pico de la nuca)
        r1, r2 = azar(k + 61, 13), azar(k + 71, 5); centro = 1 - abs(a - 180) / 62
        fin = 1.0 + .10 * centro + .04 * r1
        M.append(dict(p=[(a + (r2 - .5) * 14 * f * f, .78 + (fin - .78) * f, l) for f, l in ((0, .003), (.25, .010), (.5, .012), (.75, .011), (1, .008 + .006 * r2))], w=.024, g=.009, llama=True))
    return M
PEINADOS[14] = dict(nombre='capas_flequillo', grosor=.5, linea=lambda F: _linea(F, sien=.136, patilla=.124, nuca=.080), mechones=_capas())


def _camino(pts, m=5):
    """Curva suave (Catmull-Rom) que pasa por los puntos de control; m muestras por tramo."""
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        for k in range(m):
            u = k / m; out.append(tuple(.5 * (2 * P[i][c] + (P[i + 1][c] - P[i - 1][c]) * u + (2 * P[i - 1][c] - 5 * P[i][c] + 4 * P[i + 1][c] - P[i + 2][c]) * u * u
                                              + (3 * P[i][c] - P[i - 1][c] - 3 * P[i + 1][c] + P[i + 2][c]) * u ** 3) for c in range(len(pts[0]))))
    return out + [tuple(pts[-1])]


def _mechon(puntos, centro, w, g, punta=False, seg=8, fino=False, llama=False):
    """Volumen de quads barrido por los puntos: sección elíptica (w a lo ancho, g hacia fuera), extremos cerrados con quads."""
    n = len(puntos); V = []; F = []
    for i, p in enumerate(puntos):
        u = i / (n - 1); t = (puntos[min(i + 1, n - 1)] - puntos[max(i - 1, 0)]).normalized(); nr = p - centro; nr = (nr - t * nr.dot(t)).normalized(); la = t.cross(nr)
        k = ((.38 + .62 * math.sin(math.pi * min(1, u * 1.15 + .1)) ** .7) * (1 - u) ** .55 * 1.15 if punta else .5 + .5 * math.sin(math.pi * min(1, u * .9 + .12)) ** .6) + .04
        if llama: k = (1 - u) ** 1.15 * (1 + .6 * u) + .02          # mechón en llama: lleno en la raíz y afilado de forma continua hasta la punta, sin botón
        if fino: k *= min(1., .22 + u * 3.2)          # raíz afilada: el mechón nace del casquete en vez de empezar con un canto romo
        V += [p + la * (w * k * math.cos(2 * math.pi * a / seg)) + nr * (g * k * math.sin(2 * math.pi * a / seg)) for a in range(seg)]
    F += [[i * seg + a, i * seg + (a + 1) % seg, (i + 1) * seg + (a + 1) % seg, (i + 1) * seg + a] for i in range(n - 1) for a in range(seg)]
    for i, sg in ((0, -1), (n - 1, 1)):       # tapa: un punto central y cuatro quads
        t = (puntos[1] - puntos[0]).normalized() if i == 0 else (puntos[-1] - puntos[-2]).normalized()
        c = len(V); V.append(puntos[i] + t * (sg * min(w, g) * .25))
        for a in range(0, seg, 2):
            q = [i * seg + a, i * seg + (a + 1) % seg, i * seg + (a + 2) % seg, c]; F.append(q if sg < 0 else q[::-1])
    return V, F


def _dentro(p, poly):
    c = False; j = len(poly) - 1
    for i in range(len(poly)):
        a, b = poly[i], poly[j]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
        j = i
    return c


def _lado(pts, n):
    """Remuestrea una polilínea en n tramos iguales."""
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out = []; k = 0
    for i in range(n + 1):
        d = L[-1] * i / n
        while k < len(L) - 2 and L[k + 1] < d: k += 1
        t = (d - L[k]) / max(L[k + 1] - L[k], 1e-12); out.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t))
    return out


def _placa(contorno, sup, sep, paso=.006):
    """Malla que rellena el contorno (en coordenadas ángulo·R, z) y se apoya sobre la cabeza; sup(u, z) -> (punto, dirección).
    Rejilla de quads sin polos: el contorno se parte en cuatro lados y el interior se interpola entre ellos (parche de Coons)."""
    borde = []
    for i, a in enumerate(contorno):
        b = contorno[(i + 1) % len(contorno)]; n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / .0015))
        borde += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n)]
    n = len(borde)
    for _ in range(3):      # esquinas ligeramente redondeadas y trazo continuo
        borde = [tuple(borde[i - 1][k] * .25 + borde[i][k] * .5 + borde[(i + 1) % n][k] * .25 for k in (0, 1)) for i in range(n)]
    us = [p[0] for p in borde]; zs = [p[1] for p in borde]; W = max(us) - min(us); H = max(zs) - min(zs)
    if n < 8 or W < .002 or H < .002: return [], []        # contorno aplastado (deslizadores muy extremos): no hay placa que hacer
    # cuatro esquinas: los puntos más extremos en las diagonales de la caja del contorno
    esq = sorted({max(range(n), key=lambda i: sx * borde[i][0] / W + sz * borde[i][1] / H) for sx in (1, -1) for sz in (1, -1)})
    if len(esq) < 4: esq = [n * k // 4 for k in range(4)]
    lados = [[borde[(esq[k] + t) % n] for t in range(((esq[(k + 1) % 4] - esq[k]) % n or n) + 1)] for k in range(4)]
    lon = [sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(l, l[1:])) for l in lados]
    N = max(2, int(max(lon[0], lon[2]) / paso)); M = max(2, int(max(lon[1], lon[3]) / paso))
    B = _lado(lados[0], N); R = _lado(lados[1], M); T = _lado(lados[2], N)[::-1]; Lz = _lado(lados[3], M)[::-1]
    V = []; D0 = None
    for jm in range(M + 1):
        t = jm / M
        for im in range(N + 1):
            s_ = im / N
            p = [(1 - t) * B[im][k] + t * T[im][k] + (1 - s_) * Lz[jm][k] + s_ * R[jm][k]
                 - ((1 - s_) * (1 - t) * B[0][k] + s_ * (1 - t) * B[N][k] + (1 - s_) * t * T[0][k] + s_ * t * T[N][k]) for k in (0, 1)]
            loc, d = sup(p[0], p[1]); V.append(loc + d * sep)
            if D0 is None: D0 = d
    F = [[jm * (N + 1) + im, jm * (N + 1) + im + 1, (jm + 1) * (N + 1) + im + 1, (jm + 1) * (N + 1) + im] for jm in range(M) for im in range(N)]
    q = F[0]
    if (V[q[1]] - V[q[0]]).cross(V[q[3]] - V[q[0]]).dot(D0) < 0: F = [f[::-1] for f in F]
    return V, F


def _encoger(poly, d):
    """Mete el contorno d hacia dentro, para dejar una junta limpia entre piezas vecinas."""
    n = len(poly); area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)); sg = 1 if area > 0 else -1; out = []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1 = (p1 - p0).normalized(); e2 = (p2 - p1).normalized(); n1 = Vector((-e1.y, e1.x)) * sg; n2 = Vector((-e2.y, e2.x)) * sg
        q = p1 + (n1 + n2) * (d / max(.5, 1 + n1.dot(n2))); out.append((q.x, q.y))
    return out


def _chaikin(pts, n):
    for _ in range(n):
        pts = [q for i, a in enumerate(pts) for q in (tuple(a[k] * .75 + pts[(i + 1) % len(pts)][k] * .25 for k in (0, 1)), tuple(a[k] * .25 + pts[(i + 1) % len(pts)][k] * .75 for k in (0, 1)))]
    return pts


def _con_pelo(vs, est):
    """Cara del cráneo cubierta por el pelo: por encima de la nuca y sin tapar la oreja."""
    c = sum(vs, Vector()) / len(vs)
    if abs(c.x) > .045 and -.07 < c.y < -.005: return c.z > .13         # sobre la oreja
    return c.z > (.115 if est == 1 else .085)


def construir(o):
    """Regenera las piezas de la cabeza o a partir de sus deslizadores y propiedades est_*."""
    if not o.data.shape_keys: raise RuntimeError('%s no tiene deslizadores (shape keys): las piezas se colocan con ellos' % o.name)
    if bpy.context.mode != 'OBJECT':        # en modo edición la malla no está al día y borrar o crear piezas puede cerrar Blender
        try: bpy.ops.object.mode_set(mode='OBJECT')
        except Exception: pass
        if bpy.context.mode != 'OBJECT': raise RuntimeError('Sal del modo edición (Tab) antes de regenerar las piezas')
    tapas_quads(o); claves_forma(o); claves_mandibula(o); preparar(o); g = lambda k: o['est_' + k]; N = o.name
    kb = o.data.shape_keys.key_blocks; B = [d.co.copy() for d in kb[0].data]
    mix = o.shape_key_add(name='__mix', from_mix=True); Mx = [d.co.copy() for d in mix.data]; o.shape_key_remove(mix)
    L = _puntos(B, Mx, o.data); zonas = bool(g('ver_zonas'))
    L['eye_c'] = L['eye_c'] + Vector((g('ojo_dx'), 0, 0))         # ajuste fino de la separación de los ojos, además del deslizador ojos_separados
    # --- materiales de la cabeza: piel + masas
    piel = mat('MAT_Piel_' + N, COLOR_PIEL); me = o.data; me.materials.clear(); me.materials.append(piel)
    for nm, col in MASAS: me.materials.append(mat('MAT_EST_' + nm, col))
    a = me.attributes.get('est_zona')
    if a is None: marcar_zonas(o); a = me.attributes['est_zona']
    planos = bool(g('planos')); sub = o.modifiers.get('Subdivision')
    if sub: sub.levels = sub.render_levels = 0 if planos else 2
    for p in me.polygons: p.material_index = a.data[p.index].value if zonas else 0; p.use_smooth = not planos
    m_parp = me.materials[3] if zonas else piel
    # La superficie de la cabeza se copia a un árbol propio: así las consultas no dependen de un objeto evaluado de Blender,
    # que deja de ser válido en cuanto se crean o borran piezas (causa típica de cierres inesperados).
    def sup_mand(j):                        # superficie de la cabeza con la mandíbula abierta j (0 = cerrada)
        kb['mandibula_abre'].value = j; o.data.update_tag(); bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get()
        return BVHTree.FromObject(o, dg_), [v.co.copy() for v in o.evaluated_get(dg_).data.vertices]
    MAND = {j: sup_mand(j) for j in sorted({1.} | {e.get('jaw', 0.) for e in list(EXPR.values()) + list(EXAG.values())}, reverse=True)}       # la última es j = 0
    arbol, E0 = MAND[0.]; E1 = MAND[1.][1]; kd_ = KDTree(len(E0))
    for i_, p_ in enumerate(E0): kd_.insert(p_, i_)
    kd_.balance()
    def sigue(p):                           # cuánto se mueve la piel junto al punto p al abrir del todo la mandíbula
        r_ = kd_.find_n(p, 4); w_ = [1 / (d_ + 1e-4) for _c, _i, d_ in r_]; t_ = Vector((0, 0, 0))
        for (_c, i_, _d), wi in zip(r_, w_): t_ += (E1[i_] - E0[i_]) * wi
        return t_ / sum(w_)
    def sigue_mandibula(ob):                # la pieza ob acompaña a la mandíbula (mentón y alrededores)
        vs = [v.co.copy() for v in ob.data.vertices]; ds = [sigue(v) for v in vs]
        _clave(ob, o, 'mandibula', [v + d for v, d in zip(vs, ds)], ['mandibula'])
        _clave(ob, o, 'mandibula_sorpresa', [v + d * MAND_SORPRESA for v, d in zip(vs, ds)], ['sorpresa'], 0, 2, puntos=[(0, 0), (2, 2)])
    class _Sup:
        def ray_cast(self, orig, d):
            loc, nor, idx, dist = arbol.ray_cast(orig, d); return loc is not None, loc, nor, idx
        def closest_point_on_mesh(self, p):
            loc, nor, idx, dist = arbol.find_nearest(p); return loc is not None, loc, nor, idx
    ev = _Sup()
    def rayo(orig, d, defecto):
        hit, loc, nor, idx = ev.ray_cast(Vector(orig), Vector(d))
        return loc if hit else defecto
    def surf(x, z): return rayo((x, -1, z), (0, 1, 0), Vector((x, -.13, z))).y
    top = max(Mx, key=lambda q: q.z); back = max(q.y for q in Mx); wide = max(q.x for q in Mx)
    chin_bot = L['chin_bot'].z if 'chin_bot' in L else min(q.z for q, b in zip(Mx, B) if b.y < -.09 and abs(b.x) < .02)
    def lado(y, z): return rayo((1, y, z), (-1, 0, 0), Vector((wide, y, z))).x
    def detras(z): return rayo((0, 1, z), (0, -1, 0), Vector((0, back, z))).y
    # --- piezas de la cara: placas con grosor apoyadas sobre la cabeza, una por masa
    piezas = bool(g('piezas')); RC = .08; YC = -.05; col_masa = dict(MASAS)
    def cil(u, z):
        th = u / RC; d = Vector((math.sin(th), -math.cos(th), 0))
        for k in range(80):        # bajo el borde de la mandíbula el rayo no toca: se sube poco a poco hasta encontrar la cabeza
            hit, loc, nor, idx = ev.ray_cast(Vector((0, YC, z + .0005 * k)) + d, -d)
            if hit: return loc, d
        return Vector((0, YC, z)) + d * .07, d
    def punto(tag, a_, z):
        for k in range(12):
            if tag == 'f': q = rayo((a_ * (1 - .03 * k), -1, z), (0, 1, 0), None)
            else: q = rayo((1, a_, z + .003 * k), (-1, 0, 0), None)
            if q is not None: return (math.atan2(q.x, -(q.y - YC)) * RC, q.z)
        return (0, z)
    for nombre, pz in PIEZAS.items():
        if not _libre(N + '_' + nombre) or not piezas: continue
        c2 = [punto(*p) for p in pz['pts']]
        if pz.get('medio'): c2 = c2 + [(-u, z) for u, z in reversed(c2[1:-1])]
        if pz.get('redondo'): c2 = _chaikin(c2, pz['redondo'])
        if pz.get('junta'): c2 = _encoger(c2, pz['junta'])
        V, F = _placa(c2, cil, pz['sep'])
        if not F: continue
        if pz.get('par'): nv = len(V); V = V + [Vector((-q.x, q.y, q.z)) for q in V]; F = F + [[i + nv for i in reversed(f)] for f in F]
        po = _obj(N + '_' + nombre, _mesh(V, F), o, [mat('MAT_EST_' + pz['masa'], col_masa[pz['masa']])])
        su = po.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else (2 if pz.get('redondo') else 1)
        sw = po.modifiers.new('Apoyo', 'SHRINKWRAP'); sw.target = o; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'ABOVE_SURFACE'; sw.offset = pz['sep']
        so = po.modifiers.new('Grosor', 'SOLIDIFY'); so.thickness = pz['gr']; so.offset = 1
        bv = po.modifiers.new('Canto', 'BEVEL'); bv.width = .0006; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(50)
    if _libre(N + '_nariz') and g('nariz_bola') <= 0:
        # la nariz sigue a la cabeza: se desplaza con tres puntos de la jaula (raíz, punta, base) y se ensancha con el ala
        def cerca(q): return min(range(len(B)), key=lambda i: (B[i] - Vector(q)).length)
        anc = [cerca(q) for q in ((0, -.146, .064), (0, -.145, .076), (0, -.136, .123))]; ala = cerca((.019, -.139, .076))
        dz = [(B[i].z, Mx[i] - B[i]) for i in anc]; sx = Mx[ala].x / max(B[ala].x, 1e-6)
        na_, np_, nar, npu, nbu = g('nariz_alas'), g('nariz_puente'), g('nariz_arco'), g('nariz_punta'), g('nariz_bulbo')
        kv = {k.name: k.value for k in o.data.shape_keys.key_blocks} if o.data.shape_keys else {}       # las claves de nariz de la cabeza también dan forma a la nariz modelada
        na_ *= 1 + .22 * kv.get('nariz_ancha', 0); np_ *= 1 + .10 * kv.get('nariz_ancha', 0); npu += .5 * kv.get('nariz_respingona', 0); nar += .35 * kv.get('puente_alto', 0)
        nl_ = kv.get('nariz_larga', 0); kl = max(.62, min(1.35, 1 + (.09 if nl_ > 0 else .17) * nl_))        # acortar pesa más que alargar: una nariz pequeña tiene que poder serlo de verdad
        na_ = max(.5, min(1.9, na_)); np_ = max(.5, min(1.9, np_)); npu = max(-1.5, min(1.5, npu)); nar = max(-1.5, min(1.5, nar))
        def forma(p):           # da carácter a la nariz en las coordenadas de la tabla NARIZ, antes de ajustarla a la cabeza
            x, y, z = p; z = .114 - (.114 - z) * kl; t = max(0., min(1., (.114 - z) / (.040 * kl))); st = t * t * (3 - 2 * t); pr = max(0., min(1., (-.136 - y) / .027))
            cen = max(0., 1 - abs(x) / .016)
            y -= nar * .0060 * math.sin(math.pi * t) ** 1.2 * cen * (1 if z >= .074 else 0)                        # arco del dorso
            ab_ = max(0., min(1., (.094 - z) / .020)); wp = pr * ab_ * ab_ * (3 - 2 * ab_)
            z += npu * .0065 * wp; y -= npu * .0015 * wp                                                              # punta arriba o abajo
            bl = math.exp(-((z - .072) / .011) ** 2)
            y -= nbu * .0030 * bl * cen; x *= 1 + nbu * .22 * bl                                                     # punta carnosa o fina
            x *= np_ + (na_ - np_) * st
            if z > .074: z = .074 + (z - .074) * (1 - .7 * g('nariz_raiz'))                                          # raíz baja: el dorso se recoge hacia la punta
            return Vector((x, y, z))
        def adaptar(p):
            p = forma(p)
            if p.z <= dz[0][0]: d = dz[0][1]
            elif p.z >= dz[2][0]: d = dz[2][1]
            else:
                k = 0 if p.z < dz[1][0] else 1; u = (p.z - dz[k][0]) / (dz[k + 1][0] - dz[k][0]); d = dz[k][1].lerp(dz[k + 1][1], u)
            kt = g('nariz_tamano') * max(.6, 1 + .10 * kv.get('nariz_proyectada', 0)); yr = -.138 + d.y
            return Vector((p.x * sx * kt, yr + (p.y + d.y - yr) * kt, p.z + d.z))
        def apoyar(p):
            hit, loc, nor, idx = ev.closest_point_on_mesh(p)
            return loc - nor * .0008 if hit else p
        cn = col_masa['Nariz'] if piezas else tuple(piel.diffuse_color[:3])
        no_ = _obj(N + '_nariz', _nariz(adaptar, apoyar)[0], o, [mat('MAT_EST_Nariz', cn) if piezas else piel, color('MAT_EST_Fosa' if piezas else 'MAT_Fosa_' + N, tuple(c * .3 for c in cn))])
        su = no_.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 2
        for p in no_.data.polygons: p.use_smooth = not planos
    capa = .0050 if piezas else 0
    cx, cz = L['eye_c'].x, L['eye_c'].z; r = g('ojo_radio'); sy, sz = g('ojo_fondo'), g('ojo_alto')
    ey = surf(cx, cz) + (r * sy * .55 - .0082 if piezas else r * sy * .78)
    # El ojo entero (globo, párpados) se construye en un marco girado hacia fuera, siguiendo la inclinación de la cara en ese punto:
    # así lo que asoma de la piel queda centrado y los párpados salen simétricos. La mirada sigue yendo al frente (ver marco()).
    d_ = r * .7; giro = max(0., min(math.radians(30), .65 * math.atan2(surf(cx + d_, cz) - surf(cx - d_, cz), 2 * d_)))
    EF = {sg: Vector((sg * math.sin(giro), -math.cos(giro), 0)) for sg in (1, -1)}        # frente del ojo
    EX = {sg: Vector((sg * math.cos(giro), math.sin(giro), 0)) for sg in (1, -1)}         # lateral del ojo, hacia fuera
    def globo(sg, q, f=1.0):
        """Punto del globo. q en el marco del ojo: x hacia fuera (sien), y = -1 al frente, z arriba."""
        return Vector((sg * cx, ey, cz)) + EX[sg] * (q.x * r * f) - EF[sg] * (q.y * r * sy * f) + Vector((0, 0, q.z * r * sz * f))
    gm = giro * .3 - math.radians(g('mirada_abre'))      # mirada_abre lo lleva hacia la sien; el iris solo se desvía hacia el lagrimal una parte del giro: si no, la cara parece bizca
    def marco(sg, d): return Vector((d.dot(Vector((sg * math.cos(gm), math.sin(gm), 0))), -d.dot(Vector((sg * math.sin(gm), -math.cos(gm), 0))), d.z)).normalized()        # dirección de la mirada → marco del ojo
    # --- ojos: globo de quads + iris, pupila y brillo como casquetes apoyados sobre el globo
    if _libre(N + '_ojos'):
        ap = math.asin(min(.95, g('pupila'))) * .62; ai = min(1.2, ap * g('iris')); kz = max(.7, min(1.6, 1 / sz))
        def ojos(dx=0., dz=0.):
            V = []; F = []; mi = []
            ya, pi_ = math.radians(g('mirada_x')) + dx, math.radians(g('mirada_z')) + dz
            mira = Vector((math.sin(ya) * math.cos(pi_), -math.cos(ya) * math.cos(pi_), math.sin(pi_)))
            e1 = mira.cross(Vector((0, 0, 1))).normalized(); brillo = (mira + (e1 * -.5 + e1.cross(mira) * .55) * math.sin(ap)).normalized()
            for sg in (1, -1):
                mi_, br_ = marco(sg, mira), marco(sg, brillo)
                capas_ = [(_esfera_quads(8), 1.0, 0)] + ([(_casquete(mi_, ai, 8, kz), 1.045, 3)] if ai > ap * 1.01 else []) + [(_casquete(mi_, ap, 6, kz), 1.055, 1), (_casquete(br_, ap * .3, 4, kz), 1.065, 2)]
                for (v, f), fac, m_ in capas_:
                    b0 = len(V); V += [globo(sg, q, fac) for q in v]; F += [[b0 + k for k in (q if sg > 0 else q[::-1])] for q in f]; mi += [m_] * len(f)
            return V, F, mi
        V, F, mi = ojos()
        oo = _obj(N + '_ojos', _mesh(V, F, mi), o, [mat('MAT_EST_OjoBlanco', (.96, .96, .96)), mat('MAT_EST_Pupila', (.03, .03, .04)), mat('MAT_EST_Brillo', (1, 1, 1)), mat('MAT_Iris_' + N, (.28, .42, .55))])
        # mirada animable: una clave por sentido (el iris resbala sobre el globo); expr_mirada_x / expr_mirada_z van de -1 a 1
        gx, gz = math.radians(25), math.radians(20)
        _clave(oo, o, 'mirada_izq', ojos(gx, 0)[0], ['mirada_x'], puntos=[(0, 0), (1, 1)]); _clave(oo, o, 'mirada_der', ojos(-gx, 0)[0], ['mirada_x'], puntos=[(-1, 1), (0, 0)])
        _clave(oo, o, 'mirada_arriba', ojos(0, gz)[0], ['mirada_z'], puntos=[(0, 0), (1, 1)]); _clave(oo, o, 'mirada_abajo', ojos(0, -gz)[0], ['mirada_z'], puntos=[(-1, 1), (0, 0)])
    # --- párpados: un solo anillo de quads por ojo (bucles alrededor del ojo, sin costura): del contorno escondido al borde libre,
    #     que es una almendra con lagrimal y comisura. Con grosor (Solidify) para que tengan canto.
    NB, NA = 12, 5; th0 = g('parpado'); f_parp = 1.115
    def asoma(dirf):
        """Ángulo hasta el que el globo asoma por delante de la piel en la dirección dirf(ángulo) del marco del ojo."""
        a0 = 0.0
        for k in range(1, 46):
            q = globo(1, dirf(math.radians(2 * k)), f_parp)
            if q.y > surf(q.x, q.z): break
            a0 = math.radians(2 * k)
        return a0
    as_fuera = asoma(lambda a: Vector((math.sin(a), -math.cos(a), 0))); as_dentro = asoma(lambda a: Vector((-math.sin(a), -math.cos(a), 0)))
    asoma_up = asoma(lambda a: Vector((0, -math.cos(a), math.sin(a)))); asoma_dn = asoma(lambda a: Vector((0, -math.cos(a), -math.sin(a))))
    def parp(theta, hueco=6., sesgo=0.):        # sesgo: grados que baja el párpado de arriba hacia el lagrimal (+, ceño) o hacia la comisura (-, pena)
        V = []; F = []; borde = []; bajo = []
        ae = math.radians(78 - max(12, min(OJO['tope'], theta))); ab = min(math.radians(_parpado_abajo(theta)), ae - math.radians(hueco))
        bo = bi = math.radians(64); rr = math.radians(108)      # bo, bi: comisura y lagrimal; rr: contorno, escondido dentro de la cuenca o de la piel
        if not piezas:      # sin cuenca: el párpado enmarca justo la parte del globo que asoma de la piel
            lim = lambda a_: max(math.radians(22), min(math.radians(64), a_ - math.radians(5)))
            bo, bi = lim(as_fuera), lim(as_dentro); ae = min(ae, asoma_up - math.radians(6)); ab = max(ab, -asoma_dn + math.radians(6)); ab = min(ab, ae - math.radians(hueco))
        medio = (ae + ab) / 2; NC = 2 * NB
        for sg in (1, -1):
            b0 = len(V)
            for j in range(NC):
                t = j / NB if j <= NB else (j - NB) / NB; s_ = 1 - 2 * t if j <= NB else 2 * t - 1          # s_: 1 en la comisura (fuera), -1 en el lagrimal
                be = (bo - bi) / 2 + s_ * (bo + bi) / 2; ae_j = max(ab + math.radians(hueco), ae + math.radians(sesgo) * s_); lg_ = g('lagrimal') * max(0., -s_); md_ = medio - math.radians(7) * lg_ * lg_; al_ = md_ + ((ae_j if j <= NB else ab) - md_) * max(0, 1 - s_ * s_) ** (.6 + .9 * lg_)      # lagrimal: hacia la nariz el ojo se afila y baja
                e = Vector((math.sin(be), -math.cos(be) * math.cos(al_), math.cos(be) * math.sin(al_)))          # borde libre del párpado
                fi = 2 * math.pi * j / NC; c = Vector((math.sin(rr) * math.cos(fi), -math.cos(rr), math.sin(rr) * math.sin(fi)))    # contorno
                for k in range(NA + 1): V.append(globo(sg, c.slerp(e, (k / NA) ** .8), f_parp))
            fs = [[b0 + j * (NA + 1) + k, b0 + ((j + 1) % NC) * (NA + 1) + k, b0 + ((j + 1) % NC) * (NA + 1) + k + 1, b0 + j * (NA + 1) + k + 1] for j in range(NC) for k in range(NA)]
            q = fs[NB // 2 * NA + NA - 1]
            if (V[q[1]] - V[q[0]]).cross(V[q[3]] - V[q[0]]).dot(V[q[0]] - Vector((sg * cx, ey, cz))) < 0: fs = [f[::-1] for f in fs]
            F += fs; borde.append([V[b0 + j * (NA + 1) + NA] for j in range(NB + 1)]); bajo.append([V[b0 + (j % NC) * (NA + 1) + NA] for j in range(NB, NC + 1)])
        if not piezas: _asentar_parpado(V, ev, NA)
        return V, F, borde, bajo      # borde, bajo: el borde libre de arriba y el de abajo de cada ojo
    def parpadeo(ob, f):                    # f(theta, hueco) da los vértices. Dos poses intermedias: el párpado baja rodeando el globo en vez de cortarlo en línea recta
        t1, t2 = th0 + (OJO['cierre'] - th0) / 3, th0 + (OJO['cierre'] - th0) * 2 / 3
        for lado, sfx, guino in ((1, 'izq', 'guino_izq'), (-1, 'der', 'guino_der')):
            _clave(ob, o, 'parpadeo_a_' + sfx, f(t1, 4.), ['parpadeo', guino], lado=lado, puntos=[(0, 0), (1 / 3, 1), (2 / 3, 0)])
            _clave(ob, o, 'parpadeo_b_' + sfx, f(t2, 2.), ['parpadeo', guino], lado=lado, puntos=[(1 / 3, 0), (2 / 3, 1), (1, 0)])
            _clave(ob, o, 'parpadeo_' + sfx, f(OJO['cierre'], .5), ['parpadeo', guino], lado=lado, puntos=[(2 / 3, 0), (1, 1)])
    if _libre(N + '_parpados'):
        V, F = parp(th0)[:2]; po = _obj(N + '_parpados', _mesh(V, F), o, [mat('MAT_EST_Parpado', tuple(c * .70 for c in col_masa['Ojo'])) if piezas else m_parp])
        _expr(po, o, lambda e: parp(th0 + e['lid'], sesgo=e.get('sesgo', 0.))[0])
        parpadeo(po, lambda th, hu: parp(th, hu)[0])
        su = po.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 1
        so = po.modifiers.new('Grosor', 'SOLIDIFY'); so.thickness = .0009 if piezas else .0006; so.offset = 1
        if not piezas and not planos:      # sin cuenca el párpado es una cúpula posada en la cara y su contorno se lee como un aro: allí toma las normales de la piel y el sombreado se funde
            vg = po.vertex_groups.new(name='contorno')
            for i in range(len(po.data.vertices)): vg.add([i], (1., 1., .7, .35, 0., 0.)[i % (NA + 1)], 'REPLACE')
            uv = po.data.uv_layers.new(name='contorno')      # el mismo peso viaja al GLB como UV: el visor lo usa para que el fundido no se pierda al parpadear (ver main.js)
            for l in po.data.loops: uv.data[l.index].uv = ((1., 1., .7, .35, 0., 0.)[l.vertex_index % (NA + 1)], 0.)
            dt = po.modifiers.new('Fundido', 'DATA_TRANSFER'); dt.object = o; dt.use_loop_data = True; dt.data_types_loops = {'CUSTOM_NORMAL'}; dt.loop_mapping = 'POLYINTERP_NEAREST'; dt.vertex_group = 'contorno'
    if _libre(N + '_lagrimal') and g('lagrimal') > 0:      # carúncula: un huso rosado en el rincón del ojo, entre el blanco y la piel
        bi_ = math.radians(64)
        if not piezas: bi_ = max(math.radians(22), min(math.radians(64), as_dentro - math.radians(5)))
        ae = math.radians(78 - max(12, min(OJO['tope'], th0))); ab = min(math.radians(_parpado_abajo(th0)), ae - math.radians(6))
        if not piezas: ae = min(ae, asoma_up - math.radians(6)); ab = max(ab, -asoma_dn + math.radians(6)); ab = min(ab, ae - math.radians(6))
        # Un parche rosado tendido sobre el globo en el rincón: los párpados lo recortan, así que llena la esquina y su borde hacia el iris es una curva.
        # (Un huso o una bolita encima del párpado parece un grano pegado: rechazado.)
        al_ = (ae + ab) / 2 - math.radians(7) * g('lagrimal'); V = []; F = []; NS, NR = 24, 4; rx, rz = math.radians(6 + 7 * g('lagrimal')), math.radians(26)
        for sg in (1, -1):
            b0 = len(V); pt = lambda be, al: globo(sg, Vector((math.sin(be), -math.cos(be) * math.cos(al), math.cos(be) * math.sin(al))), 1.08)      # por encima del iris y por debajo del párpado (1.115)
            V.append(pt(-bi_, al_))
            for k in range(1, NR + 1):
                for q in range(NS):
                    fi = 2 * math.pi * q / NS; V.append(pt(-bi_ + rx * k / NR * math.cos(fi), al_ + rz * k / NR * math.sin(fi)))
            fs = [[b0, b0 + 1 + q, b0 + 1 + (q + 1) % NS] for q in range(NS)]
            fs += [[b0 + 1 + (k - 1) * NS + q, b0 + 1 + k * NS + q, b0 + 1 + k * NS + (q + 1) % NS, b0 + 1 + (k - 1) * NS + (q + 1) % NS] for k in range(1, NR) for q in range(NS)]
            if (V[fs[0][1]] - V[b0]).cross(V[fs[0][2]] - V[b0]).dot(V[b0] - Vector((sg * cx, ey, cz))) < 0: fs = [f_[::-1] for f_ in fs]
            F += fs
        lg_o = _obj(N + '_lagrimal', _mesh(V, F), o, [color('MAT_Lagrimal_' + N, (.80, .47, .42))])
        for p in lg_o.data.polygons: p.use_smooth = not planos
    if _libre(N + '_pliegue') and g('pliegue') > 0:      # surco del párpado de arriba: una línea fina de sombra paralela al borde, que muere antes de las comisuras
        def plg(theta, hueco=6., sesgo=0.):       # mismo borde que parp() y unos grados por encima: así acompaña al párpado en el parpadeo y en los gestos
            ae = math.radians(78 - max(12, min(OJO['tope'], theta))); ab = min(math.radians(_parpado_abajo(theta)), ae - math.radians(hueco)); bo = bi = math.radians(64)
            if not piezas:
                lim = lambda a_: max(math.radians(22), min(math.radians(64), a_ - math.radians(5)))
                bo, bi = lim(as_fuera), lim(as_dentro); ae = min(ae, asoma_up - math.radians(6)); ab = max(ab, -asoma_dn + math.radians(6)); ab = min(ab, ae - math.radians(hueco))
            medio = (ae + ab) / 2; V = []; F = []; n_ = 14
            for sg in (1, -1):
                arc = []
                for i in range(n_ + 1):
                    s_ = -.82 + 1.64 * i / n_; be = (bo - bi) / 2 + s_ * (bo + bi) / 2; ae_j = max(ab + math.radians(hueco), ae + math.radians(sesgo) * s_)
                    lg_ = g('lagrimal') * max(0., -s_); md_ = medio - math.radians(7) * lg_ * lg_; borde = md_ + (ae_j - md_) * max(0, 1 - s_ * s_) ** (.6 + .9 * lg_)
                    al_ = borde + math.radians(g('pliegue')) * (.35 + .65 * max(0, 1 - s_ * s_) ** .5)
                    if not piezas: al_ = min(al_, asoma_up - math.radians(1.5))
                    arc.append(globo(sg, Vector((math.sin(be), -math.cos(be) * math.cos(al_), math.cos(be) * math.sin(al_))), f_parp * 1.035))
                v, f = _tubo(arc, [r * .036 * (.2 + .8 * math.sin(math.pi * i / n_)) for i in range(n_ + 1)], seg=6, base=len(V), up=Vector((0, 0, 1))); V += v; F += f
            return V, F
        V, F = plg(th0); pl_ = _obj(N + '_pliegue', _mesh(V, F), o, [color('MAT_Pliegue_' + N, tuple(c * .6 for c in piel.diffuse_color[:3]))])
        _expr(pl_, o, lambda e: plg(th0 + e['lid'], sesgo=e.get('sesgo', 0.))[0])
        parpadeo(pl_, lambda th, hu: plg(th, hu)[0])
    if _libre(N + '_pestanas') and _hay_pestanas(g):
        def pest(theta, hueco=6., sesgo=0.):
            V = []; F = []
            P_ = parp(theta, hueco, sesgo)
            for sg, arc, arc2 in zip((1, -1), P_[2], P_[3]):
                v, f = _pestana(arc, arc2, g, r, Vector((sg * cx, ey, cz)), len(V), ev); V += v; F += f
            return V, F
        V, F = pest(th0); lo_ = _obj(N + '_pestanas', _mesh(V, F), o, [mat('MAT_EST_Pestana', (.05, .04, .04))])
        _expr(lo_, o, lambda e: pest(th0 + e['lid'], sesgo=e.get('sesgo', 0.))[0])
        parpadeo(lo_, lambda th, hu: pest(th, hu)[0])
    pelo_m = mat('MAT_Pelo_' + N, COLOR_PELO)
    # --- cejas: cinta de quads apoyada en la frente (cabeza gruesa, cola afilada) con grosor y subdivisión
    if _libre(N + '_cejas'):
        z0 = cz + r * sz + .008; hl = min(min(r * 1.05, .016) * g('ceja_largo'), cx - .004); th = g('ceja_grosor');        # la ceja no cruza el entrecejo
        hondo = max(.0005, capa - .0003)
        def cejas(bi, bo):
            V = []; F = []
            a_ = Vector((cx - hl, 0, z0 + g('ceja_int') + bi)); c_ = Vector((cx + hl * 1.15, 0, z0 + g('ceja_ext') + bo)); m_ = (a_ + c_) / 2 + Vector((0, 0, g('ceja_arco') * 2))
            n = 11; eje = [a_.lerp(m_, i / (n - 1)).lerp(m_.lerp(c_, i / (n - 1)), i / (n - 1)) for i in range(n)]; fila = []
            for i, q in enumerate(eje):
                t = i / (n - 1); tg = (eje[min(i + 1, n - 1)] - eje[max(i - 1, 0)]).normalized(); nr = Vector((-tg.z, 0, tg.x))
                hw = th * .85 * (1 - .9 * t ** 1.3) * (.5 + .5 * min(1, t / .2))
                fila.append([(q + nr * (k * hw), -.0007 * (1 - abs(k))) for k in (-1, 0, 1)])
            for sg in (1, -1):
                b0 = len(V)
                for f_ in fila: V += [Vector((sg * p.x, surf(p.x, p.z) - hondo + dy, p.z)) for p, dy in f_]
                fs = [[b0 + i * 3 + k, b0 + (i + 1) * 3 + k, b0 + (i + 1) * 3 + k + 1, b0 + i * 3 + k + 1] for i in range(n - 1) for k in range(2)]
                if (V[fs[0][1]] - V[fs[0][0]]).cross(V[fs[0][3]] - V[fs[0][0]]).y > 0: fs = [f[::-1] for f in fs]
                F += fs
            return V, F
        V, F = cejas(0, 0); co_ = _obj(N + '_cejas', _mesh(V, F), o, [pelo_m])
        _expr(co_, o, lambda e: cejas(e['bi'], e['bo'])[0])
        sube = cejas(.006, .006)[0]
        _clave(co_, o, 'ceja_izq', sube, ['ceja_izq'], -1, 1, lado=1); _clave(co_, o, 'ceja_der', sube, ['ceja_der'], -1, 1, lado=-1)
        so = co_.modifiers.new('Grosor', 'SOLIDIFY'); so.thickness = max(.0012, th * .5); so.offset = 1
        su = co_.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 2
        for p in co_.data.polygons: p.use_smooth = not planos
    # --- líneas de edad: cordones finos hundidos a medias en la piel, en un tono más oscuro (surco nasogeniano, frente, ojeras)
    na = int(g('arrugas'))
    if _libre(N + '_arrugas') and na > 0:
        V = []; F = []; zt = L['tip'].z; zm = L['mouth'].z; wb = L['corner'].x * g('boca_ancho'); fz = L['forehead'].z
        def linea(p0, p1, p2, rad, m=9):          # Bézier cuadrática sobre la cara
            pts = []
            for i in range(m):
                t = i / (m - 1); x = (1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0]; z = (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]
                pts.append(Vector((x, surf(x, z) - capa - .0002, z)))
            v, f = _tubo(pts, [rad * (.25 + .75 * math.sin(math.pi * i / (m - 1))) for i in range(m)], seg=6, flat=(.6, 1), base=len(V)); V.extend(v); F.extend(f)
        for sg in (1, -1):
            linea((sg * .017, zt + .002), (sg * .025, (zt + zm) / 2 + .004), (sg * (wb + .007), zm + .001), .0010)
            if na >= 3:
                linea((sg * (cx - r * .75), cz - r * sz * .95 - .002), (sg * cx, cz - r * sz * 1.35 - .003), (sg * (cx + r * .85), cz - r * sz * .9 - .002), .0008)
        if na >= 2:
            for dz, an in ((-.006, .034), (.005, .028)): linea((-an, fz + dz - .0015), (0, fz + dz + .0025), (an, fz + dz - .0015), .0009, 13)
        ao = _obj(N + '_arrugas', _mesh(V, F), o, [color('MAT_Arruga_' + N, tuple(c * .74 for c in piel.diffuse_color[:3]))])
        for p in ao.data.polygons: p.use_smooth = not planos
    # --- boca: labios modelados (borde, cresta y filo interior en anillos de quads), interior oscuro y dientes.
    #     Todo va por delante de la piel (la cabeza no tiene agujero de boca): los labios sobresalen y el interior queda pegado a la piel.
    mz = L['mouth'].z
    if _libre(N + '_boca'):
        w0 = L['corner'].x * g('boca_ancho'); m = 12; hs = g('labio') * 3.0; hi = hs * g('labio_inf'); pr = g('labio') * 1.6; ar = g('arco_cupido'); base = .0004 + capa; nd = int(g('dientes'))
        caida = max(0., -sigue(Vector((0, surf(0, mz - .014), mz - .014))).z)
        def boca(smile, op, wf, lad=0., j=0.):
            w = w0 * wf * (1 - .08 * j); oj = j * caida * .85; arb = MAND[j][0]; fondo = min(.0010, pr * .36); vs_, vi_ = _labio_volumen(g)        # el interior va por delante de la piel, detrás del filo del labio
            def sf(x, z):
                loc = arb.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]; return loc.y if loc is not None else surf(x, z)
            def zb(x): return mz + smile * ((x / w) ** 2 - .5) + lad * .0045 * x / w
            def anillo(dw, ks, lift, junta=.00015):
                wl = w + dw; pts = []
                for arriba, i in [(1, i) for i in range(m + 1)] + [(0, i) for i in range(m - 1, 0, -1)]:
                    x = -wl + 2 * wl * i / m; t = x / wl; u = max(0, 1 - t * t); xc = max(-w, min(w, x)); uu = max(0, 1 - (xc / w) ** 2)
                    if arriba: z = zb(xc) + op * .35 * uu + junta + ks * hs * u ** .5 * (1 - ar * .45 * math.exp(-(t / .16) ** 2)) * (1 + .18 * ar * math.exp(-((abs(t) - .32) / .2) ** 2))
                    else: z = zb(xc) - (op + oj) * uu - junta - ks * hi * u ** .45
                    pts.append(Vector((x, sf(x, z) - base - lift * (vs_ if arriba else vi_), z)))
                return pts
            AN = _labio_anillos(pr, fondo); na_ = len(AN); V = [q for a_ in AN for q in anillo(*a_)]      # del borde a la pared, hacia dentro
            R = 2 * m; F = [[r_ * R + k, r_ * R + (k + 1) % R, (r_ + 1) * R + (k + 1) % R, (r_ + 1) * R + k] for r_ in range(na_ - 1) for k in range(R)]; mi = [0] * ((na_ - 2) * R) + [1] * R
            up = lambda i: (na_ - 1) * R + i; lo = lambda i: (na_ - 1) * R + (R - i) % R; M0 = len(V); KF = 3
            # interior: KF filas entre el labio de arriba y el de abajo, cada una apoyada en la superficie (si no, al abrir la boca se hunde bajo la piel)
            for r_ in range(1, KF + 1):
                for i in range(1, m):
                    q = V[up(i)].lerp(V[lo(i)], r_ / (KF + 1)); V.append(Vector((q.x, sf(q.x, q.z) - base - fondo + .0002, q.z)))
            def fil(r_, i): return up(i) if r_ == 0 else lo(i) if r_ == KF + 1 else M0 + (r_ - 1) * (m - 1) + i - 1
            for r_ in range(KF + 1):
                for i in range(1, m - 1):
                    F.append([fil(r_, i), fil(r_, i + 1), fil(r_ + 1, i + 1), fil(r_ + 1, i)]); mi.append(1)
            F += [[up(0), up(1), fil(1, 1), fil(2, 1)], [up(0), fil(2, 1), fil(3, 1), lo(1)], [up(m), fil(2, m - 1), fil(1, m - 1), up(m - 1)], [up(m), lo(m - 1), fil(3, m - 1), fil(2, m - 1)]]; mi += [1] * 4
            # lengua: un montículo de borde redondo que nace tras el labio de abajo y abulta hacia delante. Es una pieza con su contorno, no caras del
            # interior pintadas de rosa: pintada salía como una banda de esquinas cuadradas pegada al labio, que se leía como encía o dientes de abajo.
            # Con la boca cerrada tiene alto cero y queda escondida tras el labio; nunca pasa de media abertura ni toca el labio de arriba.
            def corte(f, x):                    # altura de la pared interior del labio (f = up o lo) en x
                x = max(V[f(0)].x, min(V[f(m)].x, x))
                for i in range(m):
                    a_, b_ = V[f(i)], V[f(i + 1)]
                    if x <= b_.x or i == m - 1: return a_.z + (b_.z - a_.z) * (x - a_.x) / max(b_.x - a_.x, 1e-9)
            if int(g('lengua')):
                wt = .58 * w; alto = min(.0080, .6 * max(0., corte(up, 0) - corte(lo, 0) - .0030)); b0 = len(V); NX, NZ = 8, 4; zl0 = corte(lo, 0)      # no asoma hasta que la boca abre 3 mm: en una rendija se leía como un tercer labio
                for j_ in range(NX + 1):
                    x = wt * (-1 + 2 * j_ / NX); e_ = max(0., 1 - (x / wt) ** 2) ** .5; zl = corte(lo, x); ht = min(max(0., zl0 + alto * (1 - .3 * (x / wt) ** 2) - zl) * e_ ** .6, .8 * max(0., corte(up, x) - zl))      # el borde de arriba es un arco, aunque el labio de abajo haga una U
                    # la rejilla baja 2 mm por detrás del labio de abajo (entre el labio y la piel, no se ve): así sus caras nunca tienen área cero. Con la boca
                    # cerrada la lengua no tiene alto y, si la rejilla se aplastara en una línea, sus normales serían basura y en el visor web saldría moteada.
                    for r_ in range(NZ + 1):
                        z = zl - .002 + (.002 + ht) * r_ / NZ; fr_ = (z - zl) / ht if ht > 1e-6 else 0.
                        if fr_ <= 0: V.append(Vector((x, sf(x, z) - base * .5, z))); continue
                        lomo = .0004 + .0008 * e_ * math.sin(math.pi * (.1 + .8 * fr_)) * min(1., alto / .002)      # los .4 mm fijos la separan del fondo
                        if nd > 1: lomo = min(lomo, min(.0016, pr * .42) - fondo - .0002)                # con dientes abajo, la lengua queda detrás de ellos
                        V.append(Vector((x, sf(x, z) - base - fondo + .0002 - lomo, z)))
                F += [[b0 + j_ * (NZ + 1) + r_, b0 + (j_ + 1) * (NZ + 1) + r_, b0 + (j_ + 1) * (NZ + 1) + r_ + 1, b0 + j_ * (NZ + 1) + r_ + 1] for j_ in range(NX) for r_ in range(NZ)]; mi += [3] * (NX * NZ)
            for fila in range(nd):              # dientes: banda curva escondida tras el labio, asoma al abrir la boca
                b0 = len(V)
                for j_ in range(9):
                    x = -.8 * w + 1.6 * w * j_ / 8; uu = max(0, 1 - (x / w) ** 2)
                    if fila == 0: z0_ = zb(x) + op * .35 * uu + .0012; hh = -(.0010 + min(op * .42 * uu ** .5, .0055)) * g('dientes_alto')
                    else: z0_ = zb(x) - (op + oj) * uu - .0012; hh = (.0010 + min((op + oj) * .28 * uu ** .5, .004)) * g('dientes_alto')
                    for r_ in range(3):
                        z = z0_ + hh * r_ / 2; V.append(Vector((x, sf(x, z) - base - min(.0016, pr * .42), z)))
                F += [[b0 + j_ * 3 + r_, b0 + (j_ + 1) * 3 + r_, b0 + (j_ + 1) * 3 + r_ + 1, b0 + j_ * 3 + r_ + 1] for j_ in range(8) for r_ in range(2)]; mi += [2] * 16
            return V, F, mi
        V, F, mi = boca(g('sonrisa'), g('boca_abierta'), 1)
        bo_ = _obj(N + '_boca', _mesh(V, F, mi), o, [mat('MAT_Labio_' + N, (.55, .25, .24)), mat('MAT_EST_BocaInterior', (.040, .006, .010)), mat('MAT_EST_Dientes', (.95, .94, .90)), mat('MAT_EST_Lengua', (.40, .085, .11))])
        bm_ = bmesh.new(); bm_.from_mesh(bo_.data); bm_.faces.ensure_lookup_table()
        for f in bm_.faces:                    # todas las caras miran hacia delante
            if f.normal.y > 0: f.normal_flip()
        bm_.to_mesh(bo_.data); bm_.free()
        _expr(bo_, o, lambda e: boca(g('sonrisa') + e['smile'], g('boca_abierta') + e['open'], e['mw'], j=e.get('jaw', 0.))[0])
        _clave(bo_, o, 'mandibula', boca(g('sonrisa'), g('boca_abierta'), 1, j=1.)[0], ['mandibula'])
        _clave(bo_, o, 'ladeo', boca(g('sonrisa'), g('boca_abierta'), 1, 1.)[0], ['boca_lado'], -1, 1)
        # formas para hablar: sin ellas la boca solo se abre y se cierra y el habla queda mecánica
        vo = boca(g('sonrisa') * .3, g('boca_abierta') + .0035, .56)[0]; R_ = 2 * 12
        _clave(bo_, o, 'boca_o', [v + Vector((0, -.0008 if i < R_ else -.0026, 0)) for i, v in enumerate(vo)], ['boca_o'])
        _clave(bo_, o, 'boca_e', boca(g('sonrisa') + .003, g('boca_abierta') + .0018, 1.16)[0], ['boca_e'])
        su = bo_.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 2
        for p in bo_.data.polygons: p.use_smooth = not planos
    # --- nariz de bola
    if g('nariz_bola') > 0 and _libre(N + '_nariz'):
        t = L['tip']; nr = g('nariz_bola')
        _obj(N + '_nariz', _elipsoides([(Vector((0, t.y + nr * .35, t.z + .003)), (nr,) * 3, 0, I4)]), o, [me.materials[4] if zonas else mat('MAT_Nariz_' + N, tuple(min(1, v * f) for v, f in zip(piel.diffuse_color[:3], (1.0, .82, .80))))])
    # --- pelo: casquete propio (rejilla de quads tendida sobre el cráneo hasta la línea de nacimiento) + mechones del peinado elegido
    est = int(g('pelo')); fr = g('pelo_frente'); gr = g('pelo_grosor'); pe = PEINADOS.get(est); CP = Vector((0, -.055, .105)); ZU = Vector((0, 0, 1))
    if pe:
        linea = [(a, z + g('pelo_nuca') * max(0., min(1., (a - 124) / 26)) + g('pelo_lados') * max(0., 1 - abs(a - 93) / 45)) for a, z in pe['linea'](fr)]      # pelo_nuca: de detrás de la oreja a la nuca · pelo_lados: sobre la oreja y la sien
        def z_linea(fi):
            fi = abs((fi + 180) % 360 - 180)
            for (a0, z0_), (a1, z1_) in zip(linea, linea[1:]):
                if fi <= a1: u = (fi - a0) / max(a1 - a0, 1e-9); u = u * u * (3 - 2 * u); return z0_ + (z1_ - z0_) * u
            return linea[-1][1]
        def en_pelo(fi, t, despegue):
            """Punto del espacio para (ángulo, t, despegue): sobre el cráneo si t <= 1, colgando bajo la línea de nacimiento si t > 1."""
            fr_ = math.radians(fi); hz = Vector((math.sin(fr_), -math.cos(fr_), 0)); zl = z_linea(fi)
            H = rayo(Vector((CP.x, CP.y, zl)) + hz * .5, -hz, Vector((CP.x, CP.y, zl)) + hz * .07)
            lim = math.atan2(H.z - CP.z, math.hypot(H.x - CP.x, H.y - CP.y)); el = math.pi / 2 - min(t, 1) * (math.pi / 2 - lim)
            d = hz * math.cos(el) + ZU * math.sin(el); q = rayo(CP + d * .5, -d, CP + d * .09)
            if t <= 1: return q + d * despegue
            rec = pe.get('recoge', 0.); u_ = min(1., (t - 1) / 1.2)                # una melena larga no cae a plomo: se recoge hacia el cuello
            return q - ZU * ((t - 1) * .10 * g('pelo_largo')) + hz * (despegue - rec * u_ * u_ * (3 - 2 * u_))
    if _libre(N + '_pelo') and pe:
        n = 16; V = []
        for i in range(n + 1):
            for k in range(n + 1):
                a_ = 2 * i / n - 1; b_ = 2 * k / n - 1; da = a_ * math.sqrt(1 - b_ * b_ / 2); db = b_ * math.sqrt(1 - a_ * a_ / 2)
                V.append(en_pelo(math.degrees(math.atan2(da, -db)), math.hypot(da, db), .0006))
        F = [[i * (n + 1) + k, (i + 1) * (n + 1) + k, (i + 1) * (n + 1) + k + 1, i * (n + 1) + k + 1] for i in range(n) for k in range(n)]
        q = F[len(F) // 2]
        if (V[q[1]] - V[q[0]]).cross(V[q[3]] - V[q[0]]).z < 0: F = [f[::-1] for f in F]
        ho = _obj(N + '_pelo', _mesh(V, F), o, [pelo_m]); ho['peinado'] = pe['nombre']
        so = ho.modifiers.new('Grosor', 'SOLIDIFY'); so.thickness = gr * pe['grosor']; so.offset = 1
        su = ho.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 2
        for p in ho.data.polygons: p.use_smooth = not planos
    if _libre(N + '_cuero') and pe:        # cuero cabelludo del color del pelo, pegado al cráneo: si el casquete se mueve al animar no se ve piel
        n = 16; V = []
        for i in range(n + 1):
            for k in range(n + 1):
                a_ = 2 * i / n - 1; b_ = 2 * k / n - 1; da = a_ * math.sqrt(1 - b_ * b_ / 2); db = b_ * math.sqrt(1 - a_ * a_ / 2)
                V.append(en_pelo(math.degrees(math.atan2(da, -db)), math.hypot(da, db) * .985, .00035))
        F = [[i * (n + 1) + k, (i + 1) * (n + 1) + k, (i + 1) * (n + 1) + k + 1, i * (n + 1) + k + 1] for i in range(n) for k in range(n)]
        q = F[len(F) // 2]
        if (V[q[1]] - V[q[0]]).cross(V[q[3]] - V[q[0]]).z < 0: F = [f[::-1] for f in F]
        co_ = _obj(N + '_cuero', _mesh(V, F), o, [pelo_m])
        so = co_.modifiers.new('Grosor', 'SOLIDIFY'); so.thickness = .004; so.offset = 1       # la rejilla subdividida se hunde un poco bajo el cráneo: el grosor la saca
        su = co_.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 2
        for p in co_.data.polygons: p.use_smooth = not planos
    if _libre(N + '_mechones') and pe and pe['mechones']:
        V = []; F = []; kg = gr / .016
        for m_ in pe['mechones']:
            for sg in ((1, -1) if m_.get('par') else (1,)):
                pts = [en_pelo(sg * a_, t, l * kg) for a_, t, l in _camino(m_['p'])]
                v, f = _mechon(pts, CP, m_['w'], m_['g'] * kg, m_.get('punta', False), fino=m_.get('fino', False), llama=m_.get('llama', False)); b0 = len(V); V += v; F += [[b0 + x for x in q] for q in f]
        mo = _obj(N + '_mechones', _mesh(V, F), o, [pelo_m])
        bm_ = bmesh.new(); bm_.from_mesh(mo.data); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:]); bm_.to_mesh(mo.data); bm_.free()
        # arrastre: lo que cuelga o se despega del cráneo se dobla con los controles pelo_x / pelo_y; la raíz no se mueve
        pv = [v.co.copy() for v in mo.data.vertices]; pw = [min(1., max(0., (arbol.find_nearest(v)[3] - .006) / .07)) ** 1.4 for v in pv]
        # cuatro claves (una por sentido) para que cada una esquive la piel por su cuenta: lo que al doblarse entraría en la cara se queda apoyado encima
        def fuera(p):
            loc, nor, idx, dist = arbol.find_nearest(p); return (p - loc).dot(nor), loc, nor
        d0 = [fuera(v)[0] for v in pv]
        rcu = g('cuello_radio') if g('cuello_largo') > 0 else 0.; cza = chin_bot + .03; czb = chin_bot - g('cuello_largo')
        def cuello_d(q):                    # distancia a la columna del cuello (misma forma que la pieza: eje inclinado, algo más honda que ancha)
            if not rcu or q.z > cza or q.z < czb: return None
            t = (q.z - czb) / (cza - czb); cy = -.024 + (-.046 + .024) * t; a_ = (1 - t) ** 3; r = math.hypot(q.x / (1 + .21 * a_), (q.y - cy) / (1.08 * (1 + .086 * a_)))
            return r, cy
        n0 = [cuello_d(v) for v in pv]
        def doblado(dx, dy):
            out = []
            for v, w, d, c0 in zip(pv, pw, d0, n0):
                q = v + Vector((dx * w, dy * w, 0))
                if w > 0:
                    dq, loc, nor = fuera(q); minimo = min(d, .0015)
                    if dq < minimo: q = loc + nor * minimo
                    c = cuello_d(q)
                    if c and c[0] > 1e-6:
                        rmin = min(c0[0] if c0 else 1., rcu + .0015)
                        if c[0] < rmin: k = rmin / c[0]; q = Vector((q.x * k, c[1] + (q.y - c[1]) * k, q.z))
                out.append(q)
            return out
        for nm, ctrl, dx, dy, pts in (('pelo_x', 'pelo_x', .035, 0, [(0, 0), (2, 2)]), ('pelo_x_neg', 'pelo_x', -.035, 0, [(-2, 2), (0, 0)]),
                                      ('pelo_y', 'pelo_y', 0, .035, [(0, 0), (2, 2)]), ('pelo_y_neg', 'pelo_y', 0, -.035, [(-2, 2), (0, 0)])):
            _clave(mo, o, nm, doblado(dx, dy), [ctrl], 0, 2, puntos=pts)
        su = mo.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 2
        for p in mo.data.polygons: p.use_smooth = not planos
    if _libre(N + '_pelo_extra'):
        ex = []; ch = L['chin']
        if g('bigote'): ex += [(Vector((sg * .013, surf(.013, mz + .012) - .003, mz + .011)), (.014, .005, .005), 0, Matrix.Rotation(math.radians(-14 * sg), 4, 'Y')) for sg in (1, -1)]
        if g('perilla'):
            pt_ = min((q for q in E0 if abs(q.x) < .008 and q.y < -.08), key=lambda q: q.z, default=Vector((0, ch.y, chin_bot)))        # punta real del mentón
            ex.append((Vector((0, pt_.y + .006, pt_.z + .003)), (.008, .007, .014), 0, Matrix.Rotation(math.radians(-12), 4, 'X')))
        if ex:
            xo = _obj(N + '_pelo_extra', _elipsoides(ex, (8, 5) if planos else (20, 12)), o, [pelo_m])
            for p in xo.data.polygons: p.use_smooth = not planos
            if g('perilla'): sigue_mandibula(xo)
    # --- orejas: pabellón de quads con borde levantado (hélix), cuenco interior y lóbulo; pegado a la cabeza por delante y despegado por detrás
    # --- patillas: cuña de pelo pegada a la piel delante de la oreja; nace bajo el casquete y acaba en pico hacia delante
    if _libre(N + '_patillas') and g('patillas') > 0 and g('pelo') > 0:
        h_ = max(.02, g('oreja')); ya = -.020 - h_ * g('oreja_ancho') + .005; z1 = cz + .024; z0 = cz + .012 - g('patillas') * h_ * 1.05; na, nb = 4, 8      # ya: donde la oreja se une a la cabeza
        V = []; F = []
        for sg in (1, -1):
            b0 = len(V)
            for i in range(nb + 1):
                u = i / nb; z = z1 + (z0 - z1) * u; an_ = .027 * (1 - .50 * u ** 1.5)                    # ancho: 27 mm arriba, se estrecha hacia abajo
                for k in range(na + 1):
                    v_ = k / na; y = ya - an_ * v_; zz = z + .012 * (1 - v_) * u * u                        # corte en bisel: el pico queda delante
                    V.append(Vector((sg * (lado(y, zz) + .0004), y, zz)))
            fs = [[b0 + i * (na + 1) + k, b0 + (i + 1) * (na + 1) + k, b0 + (i + 1) * (na + 1) + k + 1, b0 + i * (na + 1) + k + 1] for i in range(nb) for k in range(na)]
            if (V[fs[0][1]] - V[fs[0][0]]).cross(V[fs[0][3]] - V[fs[0][0]]).x * sg < 0: fs = [f_[::-1] for f_ in fs]
            F += fs
        pa_ = _obj(N + '_patillas', _mesh(V, F), o, [mat('MAT_Pelo_' + N, COLOR_PELO)])
        so = pa_.modifiers.new('Grosor', 'SOLIDIFY'); so.thickness = .0026; so.offset = 1
        su = pa_.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 2
        for p in pa_.data.polygons: p.use_smooth = not planos
    if _libre(N + '_orejas') and g('oreja') > 0:
        h = g('oreja'); V, F = _oreja(g, lado, cz)
        eo = _obj(N + '_orejas', _mesh(V, F), o, [me.materials[7] if zonas or piezas else piel])
        so = eo.modifiers.new('Grosor', 'SOLIDIFY'); so.thickness = .0038 * h / .031; so.offset = -1
        su = eo.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 2
        for p in eo.data.polygons: p.use_smooth = not planos
    # --- cuello: tubo de quads; cada columna sube hasta tocar la cabeza por debajo y se mete en ella, así no asoma ningún corte
    if _libre(N + '_cuello') and g('cuello_largo') > 0:
        rc = g('cuello_radio'); lg = g('cuello_largo'); mq = 6; NR = 5; zmin = min(q.z for q in Mx)
        per = [(i, 0) for i in range(mq)] + [(mq, k) for k in range(mq)] + [(i, mq) for i in range(mq, 0, -1)] + [(0, k) for k in range(mq, 0, -1)]      # perímetro de la tapa
        def disco(i, k):
            a_ = 2 * i / mq - 1; b_ = 2 * k / mq - 1; return Vector((a_ * math.sqrt(1 - b_ * b_ / 2), b_ * math.sqrt(1 - a_ * a_ / 2) * 1.08, 0))
        cb = Vector((0, -.024, chin_bot - lg)); ct = Vector((0, -.046, 0)); V = []; n = len(per)
        arriba = []
        for i, k in per:
            d = disco(i, k); top = None
            for paso in range(14):          # si la columna cae fuera de la cabeza, se mete hacia dentro hasta encontrarla
                p0 = ct + d * (rc * (1 - .06 * paso)); hit, loc, nor, idx = ev.ray_cast(Vector((p0.x, p0.y, zmin - .05)), Vector((0, 0, 1)))
                if hit: top = loc; break
            arriba.append(top if top is not None else Vector((ct.x + d.x * rc * .3, ct.y + d.y * rc * .3, chin_bot + .03)))
        # forma: la base se abre hacia los hombros (más a los lados que de delante atrás) y el canto de abajo va redondeado con un anillo propio,
        # así el cuello no acaba en un cilindro cortado con la arista a la vista
        def pie(d, t, f=1.):
            a_ = (1 - t) ** 3; return cb + Vector((d.x * rc * (1.05 + .22 * a_) * f, d.y * rc * (1.05 + .09 * a_) * f, 0))
        V += [pie(disco(i, k), 0, .84) for i, k in per]                       # borde de la tapa, metido hacia dentro
        for r_ in range(NR + 1):
            t = r_ / NR
            V += [pie(disco(i, k), t).lerp(arriba[q], t) + Vector((0, 0, .004 if r_ == 0 else 0)) for q, (i, k) in enumerate(per)]
        V += [a_ + Vector((0, 0, .008)) for a_ in arriba]              # anillo ya dentro de la cabeza
        # cúpula: el cuello acaba dentro de la cabeza en una bóveda cerrada, así al cabecear o ladear la cabeza nunca asoma un corte
        zm = sum(a_.z for a_ in arriba) / n + .008; hd = min(rc * .9, .045)
        for fi_ in (30, 60):
            c_ = math.cos(math.radians(fi_)); s_ = math.sin(math.radians(fi_))
            V += [Vector((ct.x + (a_.x - ct.x) * c_, ct.y + (a_.y - ct.y) * c_, a_.z + .008 + hd * s_)) for a_ in arriba]
        F = [[r_ * n + q, r_ * n + (q + 1) % n, (r_ + 1) * n + (q + 1) % n, (r_ + 1) * n + q] for r_ in range(NR + 4) for q in range(n)]
        it = {ik: (NR + 4) * n + q for q, ik in enumerate(per)}
        for i in range(1, mq):
            for k in range(1, mq):
                d = disco(i, k); it[i, k] = len(V); V.append(Vector((ct.x + d.x * rc * .5, ct.y + d.y * rc * .5, zm + hd * (.866 + .134 * (1 - min(1, d.length_squared))))))
        F += [[it[i, k], it[i + 1, k], it[i + 1, k + 1], it[i, k + 1]] for i in range(mq) for k in range(mq)]
        o['est_giro'] = (ct.x, ct.y, zm)                                # punto de giro de la cabeza sobre el cuello (lo usa montar)
        # tapa inferior en rejilla de quads
        ix = {ik: q for q, ik in enumerate(per)}
        for i in range(1, mq):
            for k in range(1, mq): ix[i, k] = len(V); V.append(pie(disco(i, k), 0, .84))
        F += [[ix[i, k], ix[i + 1, k], ix[i + 1, k + 1], ix[i, k + 1]] for i in range(mq) for k in range(mq)]
        no = _obj(N + '_cuello', _mesh(V, F), o, [mat('MAT_EST_Cuello', COLOR_CUELLO) if zonas or piezas else piel])
        bm_ = bmesh.new(); bm_.from_mesh(no.data); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:]); bm_.to_mesh(no.data); bm_.free()
        su = no.modifiers.new('Subdivision', 'SUBSURF'); su.levels = su.render_levels = 0 if planos else 2
        for p in no.data.polygons: p.use_smooth = not planos
        if raiz_de(o) is not o: montar(o)                                # cabeza montada para animar: el cuello cuelga de la raíz, no de la cabeza
    for nombre, (k_, ctrl, tope, puntos) in MANDIBULA.items(): _gobernar(kb[nombre], o, [ctrl], puntos)
    return N


def reajustar_seleccion():
    """Regenera las piezas de las cabezas seleccionadas (vale seleccionar una pieza: se toma su cabeza). Sin selección, todas.
    OJO al llamar a construir() desde otro guion: reunir antes las cabezas en una lista. Recorrer bpy.data.objects mientras
    construir() crea y borra objetos cierra Blender (violación de acceso)."""
    sel = list(bpy.context.selected_objects); cabezas = []
    for x in sel:
        c = x if x.get('est_base') else x.parent
        if x.type == 'EMPTY' and x.name.endswith(('_raiz', '_giro')): c = bpy.data.objects.get(x.name[:-5])
        if x.name.endswith('_cuello'): c = bpy.data.objects.get(x.name[:-7])
        if c is not None and c.get('est_base') and c not in cabezas: cabezas.append(c)
    if not cabezas: cabezas = [x for x in bpy.data.objects if x.get('est_base')]
    hechas, fallos = [], []
    for x in cabezas:
        try: hechas.append(construir(x))
        except Exception as e: fallos.append((x.name, repr(e)))
    print('piezas regeneradas:', ', '.join(hechas) or 'ninguna')
    for nm, err in fallos: print('NO se pudo regenerar %s -> %s' % (nm, err))
    return hechas, fallos


if __name__ == '__main__': reajustar_seleccion()
