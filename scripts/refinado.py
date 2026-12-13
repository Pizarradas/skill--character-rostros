# BASE-ESTILIZADA-REFINADA: capa de refinado sobre estilizado.py. No se ejecuta sola: va DESPUÉS de estilizado.py, en su mismo espacio de nombres
# (scripts/base_refinada.py los une; dentro de BASE-ESTILIZADA-REFINADA.blend viajan juntos en el texto EST_reajustar.py).
# Añade a cualquier cabeza de la base, sin cambiar las piezas ni la jaula:
#   1. PIEL: la piel de la cara se deforma con las expresiones y los gestos (mejillas, ceño, frente), y las piezas apoyadas en ella la siguen.
#   2. expr_estirar: estirar y encoger la cabeza conservando el volumen, desde un control de la propia cabeza (antes había que escalar a mano).
#   3. expr_mofletes: hinchar o chupar las mejillas.
#   4. Deslizadores de forma nuevos (tabla FORMAS): cuencas, cara_corazon, occipital, carrillos, perfil_convexo, hocico, asimetria.
_construir_base = construir; _montar_base = montar

# --- 4. deslizadores de FORMA nuevos (de diseño, rango -2..2; claves_forma() los añade a la cabeza)
def _f_cuencas(p):
    sg = 1 if p.x > 0 else -1; w = _campana(p, (sg * .036, -.120, .107), (.022, .030, .017)); return Vector((0, .0055 * w, 0))
def _f_cara_corazon(p):
    w = _rampa(-p.y, .02, .07); return Vector((p.x * w * (.085 * _rampa(p.z, .075, .125) * (1 - _rampa(p.z, .165, .200)) - .13 * (1 - _rampa(p.z, .020, .075))), 0, 0))
def _f_occipital(p):
    w = _rampa(p.y, -.030, .030) * _rampa(p.z, .050, .110) * (1 - _rampa(p.z, .175, .205)); return Vector((0, .011 * w, 0))
def _f_carrillos(p):
    sg = 1 if p.x > 0 else -1; w = _campana(p, (sg * .042, -.108, .024), (.018, .030, .017)); return Vector((sg * .0035, -.002, -.006)) * w
def _f_perfil_convexo(p):
    w = math.exp(-.5 * ((p.z - .078) / .034) ** 2) * _rampa(-p.y, .085, .125) * (1 - _rampa(abs(p.x), .022, .062)); return Vector((0, -.007 * w, 0))
def _f_hocico(p):
    w = _campana(p, (0, -.142, .042), (.036, .030, .026)); return Vector((0, -.0075 * w, 0))
def _f_asimetria(p):
    bajo = (1 - _rampa(p.z, .000, .070)) * _rampa(-p.y, .04, .09); lado = max(-1., min(1., p.x / .05))
    return Vector((.0030 * bajo, 0, .0030 * lado * bajo))
FORMAS.update({
    'cuencas': (_f_cuencas, 'Cuencas de los ojos hundidas (+) o a ras de la cara (-); el ojo y los párpados las siguen'),
    'cara_corazon': (_f_cara_corazon, 'Cara de corazón: ancha arriba y estrecha abajo (+), o de pera: estrecha arriba y ancha abajo (-)'),
    'occipital': (_f_occipital, 'Cráneo alargado hacia atrás (+) o nuca plana (-)'),
    'carrillos': (_f_carrillos, 'Carrillos caídos a los lados del mentón (+) o recogidos (-)'),
    'perfil_convexo': (_f_perfil_convexo, 'Perfil convexo, con el centro de la cara adelantado (+), o cara plana o cóncava (-)'),
    'hocico': (_f_hocico, 'Zona de la boca adelantada, en hocico (+), o retirada (-)'),
    'asimetria': (_f_asimetria, 'Asimetría de la parte baja de la cara: mentón desviado y un lado de la mandíbula más alto que el otro'),
})

# --- 2 y 3. gestos nuevos
GESTOS.update({
    'estirar': (-1, 1, 'Estira (+) o encoge (-) la cabeza conservando el volumen (la cabeza tiene que estar montada: raíz -> giro -> cabeza)'),
    'mofletes': (-1, 1, 'Hincha (+) o chupa (-) las mejillas'),
})
ESTIRA = 1.38        # alto de la cabeza con expr_estirar = 1 (con -1, su inverso); el ancho y el fondo compensan para conservar el volumen

# --- 1. PIEL: claves ANIMABLES de la cabeza (no son de forma). Cada una es un campo de desplazamiento sobre la posición del vértice.
def _bajo_ojo(p): return 1 - .75 * _rampa(p.z, .080, .098)       # la mejilla se frena al llegar al borde inferior del ojo: si no, lo tapa
def _mej(p, sg, k=1.):          # la mejilla del lado sg sube y se abomba (sonrisa, guiño, boca ladeada)
    return Vector((sg * .0065, -.0060, .0095)) * (k * _bajo_ojo(p) * _campana(p, (sg * .050, -.112, .066), (.022, .030, .017)))
def _p_alegre(p): return _mej(p, 1) + _mej(p, -1)
def _p_enfado(p):               # el ceño baja y se junta; las mejillas suben un poco
    d = Vector((0, 0, 0))
    for sg in (1, -1): d += Vector((-sg * .0045, -.0030, -.0060)) * _campana(p, (sg * .024, -.136, .133), (.026, .030, .012)) + _mej(p, sg, .3)
    return d
def _p_sorpresa(p):             # la frente y las cejas suben; las mejillas se estiran hacia abajo
    d = Vector((0, 0, .0065)) * (_rampa(p.z, .118, .134) * (1 - _rampa(p.z, .150, .172)) * _rampa(-p.y, .07, .11))
    for sg in (1, -1): d += Vector((-sg * .0040, .0015, -.0045)) * _campana(p, (sg * .050, -.110, .056), (.020, .030, .020))
    return d
def _p_triste(p):               # sube el extremo interior de la ceja, baja el exterior y las mejillas caen
    d = Vector((0, 0, 0))
    for sg in (1, -1):
        d += Vector((0, 0, .0048)) * _campana(p, (sg * .016, -.138, .134), (.014, .030, .012)) + Vector((0, 0, -.0032)) * _campana(p, (sg * .052, -.116, .132), (.016, .030, .012))
        d += Vector((-sg * .0015, .0010, -.0050)) * _campana(p, (sg * .046, -.115, .050), (.020, .030, .020))
    return d
def _p_mofletes(p):
    d = Vector((0, 0, 0))
    for sg in (1, -1): d += Vector((sg * .0140, -.0095, -.0010)) * (_bajo_ojo(p) * _campana(p, (sg * .050, -.106, .052), (.024, .034, .024)))
    return d
def _p_ceja(sg): return lambda p: Vector((0, 0, .0042)) * _campana(p, (sg * .036, -.130, .134), (.026, .032, .014))
_UNO = [(0, 0), (1, 1)]; _EXA = [(0, 0), (1, .6), (2, 1)]; _PAR = [(-1, -1), (1, 1)]
# clave: (campo, control expr_*, mínimo, máximo, puntos (control, valor) del remapeo). Izquierda = x > 0 (la del personaje).
PIEL = {
    'piel_alegre': (_p_alegre, 'alegre', 0, 1, _EXA), 'piel_enfado': (_p_enfado, 'enfado', 0, 1, _EXA),
    'piel_sorpresa': (_p_sorpresa, 'sorpresa', 0, 1, _EXA), 'piel_triste': (_p_triste, 'triste', 0, 1, _EXA),
    'piel_mofletes': (_p_mofletes, 'mofletes', -1, 1, _PAR),
    'piel_guino_izq': (lambda p: _mej(p, 1, .55), 'guino_izq', 0, 1, _UNO), 'piel_guino_der': (lambda p: _mej(p, -1, .55), 'guino_der', 0, 1, _UNO),
    'piel_ladeo_izq': (lambda p: _mej(p, 1, .6), 'boca_lado', 0, 1, _UNO), 'piel_ladeo_der': (lambda p: _mej(p, -1, .6), 'boca_lado', 0, 1, [(-1, 1), (0, 0)]),
    'piel_ceja_izq': (_p_ceja(1), 'ceja_izq', -1, 1, _PAR), 'piel_ceja_der': (_p_ceja(-1), 'ceja_der', -1, 1, _PAR),
}
# piezas apoyadas en la piel que la acompañan. Ojos, párpados y cejas no: tienen sus propias claves de gesto y márgenes muy justos sobre el globo.
# Las placas (est_piezas = 1) la siguen solas por su modificador «Apoyo».
SIGUEN = ('_boca', '_nariz', '_arrugas', '_pelo_extra', '_patillas')


def claves_piel(o):
    """Añade a la cabeza las claves de PIEL que falten y las deja a cero y sin gobernar (construir() las vuelve a gobernar al final)."""
    kb = o.data.shape_keys.key_blocks; base = [d.co.copy() for d in kb[0].data]
    for nombre, (f, ctrl, lo, hi, puntos) in PIEL.items():
        sk = kb.get(nombre)
        if sk is None:
            sk = o.shape_key_add(name=nombre, from_mix=False)
            for d, b in zip(sk.data, base): d.co = b + f(b)
        try: sk.driver_remove('value')
        except Exception: pass
        sk.slider_min, sk.slider_max = lo, hi; sk.value = 0


def seguir_piel(o):
    """Gobierna las claves de PIEL de la cabeza y da a las piezas de SIGUEN una clave por cada una, con el movimiento de la piel que tienen debajo."""
    kb = o.data.shape_keys.key_blocks; N = o.name
    ctl = {k: o[k] for k in o.keys() if k.startswith('expr_')}                 # los controles se ponen a cero para medir desde la cara en reposo
    for k in ctl: o[k] = 0.0
    def evaluada():
        o.update_tag(); o.data.update_tag(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        return [v.co.copy() for v in o.evaluated_get(dg).data.vertices]
    E0 = evaluada(); mov = {}
    for nombre in PIEL:
        kb[nombre].value = 1; E1 = evaluada(); kb[nombre].value = 0; mov[nombre] = [b - a for a, b in zip(E0, E1)]
    kd = KDTree(len(E0))
    for i, p in enumerate(E0): kd.insert(p, i)
    kd.balance()
    for suf in SIGUEN:
        ob = bpy.data.objects.get(N + suf)
        if ob is None or ob.type != 'MESH' or not len(ob.data.vertices): continue
        if ob.data.shape_keys:
            for k in [k for k in ob.data.shape_keys.key_blocks if k.name.startswith('piel_')]: ob.shape_key_remove(k)
        vs = [d.co.copy() for d in ob.data.shape_keys.key_blocks[0].data] if ob.data.shape_keys else [v.co.copy() for v in ob.data.vertices]
        cerca = []
        for v in vs:
            r_ = kd.find_n(v, 4); w = [1 / (d_ + 1e-4) for _c, _i, d_ in r_]; s = sum(w); cerca.append([(i_, wi / s) for (_c, i_, _d), wi in zip(r_, w)])
        for nombre, (f, ctrl, lo, hi, puntos) in PIEL.items():
            dd = mov[nombre]; nv = []; mx = 0.
            for v, c in zip(vs, cerca):
                t = Vector((0, 0, 0))
                for i_, wi in c: t += dd[i_] * wi
                nv.append(v + t); mx = max(mx, t.length)
            if mx > 1e-4: _clave(ob, o, nombre, nv, [ctrl], lo, hi, puntos)
    for nombre, (f, ctrl, lo, hi, puntos) in PIEL.items(): _gobernar(kb[nombre], o, [ctrl], puntos)
    for k, v in ctl.items(): o[k] = v
    o.update_tag()


# --- 5. MAPA ANATÓMICO DE PARCHES. Las siete placas de la base se parten por líneas anatómicas, sin mover su contorno exterior (el de la referencia):
#     cada parche es una unidad con hueso, grasa o músculo propio, y por eso es a la vez una unidad de modelado (deslizadores P_<parche>_*)
#     y de animación (qué controles lo mueven: ver docs/guias/base-estilizada.md). est_parches = 0 vuelve a las siete placas de la base.
PROPS['parches'] = (1, 0, 1, 'Placas de la cara (con est_piezas = 1): mapa anatómico de parches (1) o las siete placas de la base (0)')
MASAS += [('Entrecejo', (.60, .48, .72)), ('Arco', (.82, .62, .80)), ('Ojera', (.68, .60, .80)), ('Sien', (.84, .80, .88)), ('Mejilla', (.82, .78, .50)), ('Masetero', (.56, .64, .42)),
          ('Carrillo', (.74, .64, .38)), ('LabioSup', (.74, .78, .76)), ('LabioInf', (.56, .66, .62)), ('Comisura', (.92, .52, .30))]
PIEZAS_BASE = dict(PIEZAS)
_J = dict(sep=.0015, junta=.0009, gr=.0030)
PIEZAS_ANAT = {
    # tercio superior
    'frente': dict(masa='Frente', medio=True, **_J, pts=[_f(0, 113), _f(26, 113), _f(42, 118), _f(46, 130), _f(46, 143.6), _f(0, 143.6)]),
    'sien': dict(masa='Sien', par=True, **_J, pts=[_f(47.5, 130), _f(44.5, 119.5), ('s', -.078, .158), ('s', -.045, .152), ('s', -.036, .128), ('s', -.050, .122), ('s', -.082, .118), _f(57, 143.9), _f(47.5, 143.9)]),
    # tercio medio: el antifaz de la referencia, partido en entrecejo, arco de la ceja y ojera; la cuenca va encima
    'entrecejo': dict(masa='Entrecejo', medio=True, **_J, pts=[_f(0, 145.5), _f(14, 145.2), _f(13, 158), _f(12, 172), _f(12.5, 190), _f(0, 190)]),
    'arco': dict(masa='Arco', par=True, **_J, pts=[_f(15.2, 145.2), _f(30, 144.5), _f(55.5, 145.5), _f(58, 150), _f(58.2, 157.2), _f(14.4, 157.2)]),
    'ojera': dict(masa='Ojera', par=True, **_J, pts=[_f(14.2, 158.6), _f(58.3, 158.6), _f(58.5, 182.5), _f(49, 191), _f(13.6, 190)]),
    'patillas': PIEZAS_BASE['patillas'], 'cuencas': PIEZAS_BASE['cuencas'], 'pomulos': PIEZAS_BASE['pomulos'],
    # tercio inferior: la mandíbula de la referencia, partida en mejilla (blanda), masetero (dura) y carrillo; el hocico, en labio superior e inferior
    'mejilla': dict(masa='Mejilla', par=True, sep=.0011, junta=.0009, gr=.0030, pts=[_f(31.5, 217.2), _f(50, 206.5), ('s', -.072, .079), ('s', -.0834, .0315), _f(25.5, 236.6), _f(29.5, 222.5)]),
    'masetero': dict(masa='Masetero', par=True, sep=.0011, junta=.0009, gr=.0030, pts=[('s', -.072, .079), ('s', -.064, .088), ('s', -.044, .087), ('s', -.050, .062), ('s', -.059, .040), ('s', -.085, .024)]),
    'carrillo': dict(masa='Carrillo', par=True, sep=.0011, junta=.0009, gr=.0030, pts=[_f(25.5, 237.4), ('s', -.0836, .0295), ('s', -.085, .024), _f(29.5, 253), _f(20, 250.5)]),
    'labio_sup': dict(masa='LabioSup', medio=True, **_J, pts=[_f(0, 210.5), _f(15, 209.6), _f(31, 216.6), _f(29.3, 222.2), _f(0, 222.2)]),
    'labio_inf': dict(masa='LabioInf', medio=True, **_J, pts=[_f(0, 223.4), _f(29, 223.4), _f(25, 236), _f(19, 250), _f(14, 255), _f(0, 256.5)]),
    'comisura': dict(masa='Comisura', par=True, sep=.0048, gr=.0024, redondo=1, pts=[('f', 30 * K + .0050 * math.cos(math.radians(a)), (262.5 - 222.8) * K + .0050 * math.sin(math.radians(a))) for a in range(0, 360, 45)]),
    'menton': PIEZAS_BASE['menton'],
}
_RC = .08; _YC = -.05          # el mismo cilindro en el que construir() desarrolla las placas


def claves_parche(o):
    """Dos deslizadores de diseño por parche del mapa anatómico: P_<parche>_volumen (sale o entra a lo largo de la normal) y P_<parche>_altura
    (sube o baja). El peso de cada vértice de la jaula es 1 dentro del contorno del parche y cae suave fuera (4 mm). Añade los que falten."""
    me = o.data; kb = me.shape_keys.key_blocks; B = [d.co.copy() for d in kb[0].data]
    if all('P_%s_volumen' % n in kb for n in PIEZAS_ANAT): return 0
    arbol = BVHTree.FromPolygons(B, [tuple(p.vertices) for p in me.polygons]); nrm = [v.normal.copy() for v in me.vertices]
    def punto(tag, a_, z):
        for k in range(12):
            q = arbol.ray_cast(Vector((a_ * (1 - .03 * k), -1, z)), Vector((0, 1, 0)))[0] if tag == 'f' else arbol.ray_cast(Vector((1, a_, z + .003 * k)), Vector((-1, 0, 0)))[0]
            if q is not None: return (math.atan2(q.x, -(q.y - _YC)) * _RC, q.z)
        return (0, z)
    def dist(p, poly):
        m = 1e9
        for i in range(len(poly)):
            a = Vector(poly[i]); b = Vector(poly[(i + 1) % len(poly)]); ab = b - a; t = max(0., min(1., (Vector(p) - a).dot(ab) / max(ab.length_squared, 1e-12))); m = min(m, (Vector(p) - a - ab * t).length)
        return m
    uz = [(abs(math.atan2(b.x, -(b.y - _YC))) * _RC, b.z) for b in B]; n = 0
    for nombre, pz in PIEZAS_ANAT.items():
        if 'P_%s_volumen' % nombre in kb: continue
        c2 = [punto(*p) for p in pz['pts']]
        w = [1. if _dentro(q, c2) else math.exp(-.5 * (dist(q, c2) / .004) ** 2) for q in uz]
        w = [wi if wi > .02 and b.y < .0 else 0. for wi, b in zip(w, B)]
        for suf, f in (('volumen', lambda i: nrm[i] * .003), ('altura', lambda i: Vector((0, 0, .003)))):
            sk = o.shape_key_add(name='P_%s_%s' % (nombre, suf), from_mix=False); sk.slider_min, sk.slider_max = -1, 2; sk.value = 0; n += 1
            for i, d in enumerate(sk.data): d.co = B[i] + f(i) * w[i]
    return n


def _elegir_parches(o):
    """Deja en PIEZAS el juego de placas que pide est_parches y borra las placas del otro juego."""
    sel = PIEZAS_ANAT if int(o.get('est_parches', 1)) else PIEZAS_BASE
    for nombre in (set(PIEZAS_ANAT) | set(PIEZAS_BASE)) - set(sel): _libre(o.name + '_' + nombre)
    PIEZAS.clear(); PIEZAS.update(sel)


# --- 6. JAULA DENSA. La jaula de 194 vértices se subdivide una vez (Catmull-Clark) y el suavizado de la cabeza baja de 2 niveles a 1:
#     la superficie final es la misma, pero los campos de forma, de piel y de parche se calculan sobre cuatro veces más puntos, así que
#     un parche pequeño (comisura, entrecejo, cuenca) ya tiene vértices propios debajo. Conserva todos los deslizadores.
_tapas_base = tapas_quads
def densificar(o):
    """Subdivide una vez la jaula de la cabeza, con todas sus claves. No hace nada si ya está hecho. Devuelve los vértices nuevos."""
    me = o.data
    if me.get('est_densa') or not me.shape_keys: return 0
    kb = me.shape_keys.key_blocks
    if me.shape_keys.animation_data: me.shape_keys.animation_data_clear()        # los gobiernos de las claves animables los repone construir()
    info = [(k.name, k.slider_min, k.slider_max, k.value, k.mute) for k in kb]; viejos = [d.co.copy() for d in kb[0].data]
    pa = me.attributes.get('est_punto'); marcas = [d.value for d in pa.data] if pa else []
    for k in kb[1:]: k.value = 0
    vis = [(m, m.show_viewport) for m in o.modifiers]
    for m, _v in vis: m.show_viewport = False
    tmp = o.modifiers.new('__densa', 'SUBSURF'); tmp.levels = 1; tmp.use_limit_surface = False     # puntos de Catmull-Clark, no su proyección al límite
    def ev():
        o.update_tag(); me.update_tag(); bpy.context.view_layer.update(); return o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    m0 = ev(); V0 = [v.co.copy() for v in m0.vertices]; F = [tuple(q.vertices) for q in m0.polygons]
    za = m0.attributes.get('est_zona'); zona = [d.value for d in za.data] if za else None; claves = []
    for k in kb[1:]:
        k.value = 1; claves.append([c for v in ev().vertices for c in v.co]); k.value = 0
    o.modifiers.remove(tmp)
    for m, v in vis: m.show_viewport = v
    mats = list(me.materials); o.shape_key_clear(); me.clear_geometry(); me.from_pydata([tuple(v) for v in V0], [], F); me.update()
    if not len(me.materials):
        for m in mats: me.materials.append(m)
    if zona: me.attributes.new('est_zona', 'INT', 'FACE').data.foreach_set('value', zona)
    if marcas:                                  # los puntos de referencia pasan al vértice nuevo más cercano a cada vértice marcado
        kd = KDTree(len(V0))
        for i, v in enumerate(V0): kd.insert(v, i)
        kd.balance(); a = me.attributes.new('est_punto', 'INT', 'POINT')
        for i, m in enumerate(marcas):
            if m: a.data[kd.find(viejos[i])[1]].value = m
    o.shape_key_add(name=info[0][0])
    for (nm, lo, hi, val, mute), co in zip(info[1:], claves):
        sk = o.shape_key_add(name=nm, from_mix=False); sk.slider_min, sk.slider_max = lo, hi; sk.data.foreach_set('co', co); sk.value = val; sk.mute = mute
    me['est_densa'] = 1; me.update(); return len(V0) - len(viejos)
def tapas_quads(o):
    n = _tapas_base(o); densificar(o); return n


# --- 7. SUBUNIDADES DE LA NARIZ (con placas y mapa anatómico): la nariz sigue siendo una sola malla lisa, pero sus caras se reparten en
#     dorso, paredes, punta, alas y base. Cada subunidad es la zona que gobierna una propiedad: dorso -> nariz_puente y nariz_arco,
#     punta -> nariz_punta y nariz_bulbo, alas -> nariz_alas.
NARIZ_SUB = [('NarizDorso', (.90, .42, .44)), ('NarizPared', (.78, .36, .46)), ('NarizPunta', (.96, .30, .30)), ('NarizAla', (.86, .50, .40)), ('NarizBase', (.62, .26, .30))]
def subunidades_nariz(o):
    no = bpy.data.objects.get(o.name + '_nariz')
    if no is None or no.type != 'MESH' or no.get('bloqueado') or len(no.data.materials) != 2: return
    me = no.data
    for nm, c in NARIZ_SUB: me.materials.append(mat('MAT_EST_' + nm, c))
    zs = [v.co.z for v in me.vertices]; z1 = max(zs); z0 = min(zs); ancho = max(abs(v.co.x) for v in me.vertices)
    for p in me.polygons:
        if p.material_index != 0: continue                                      # las fosas se quedan como están
        t = (z1 - p.center.z) / max(z1 - z0, 1e-6); a = abs(p.center.x) / max(ancho, 1e-6)
        if p.normal.z < -.45: p.material_index = 6                              # cara inferior: columela y suelo
        elif t < .56: p.material_index = 2 if a < .30 else 3                    # dorso y paredes laterales
        else: p.material_index = 4 if a < .52 else 5                            # punta y alas


# --- 8. PÁRPADO, PESTAÑA Y OREJA. Sustituyen a los de estilizado.py (allí son funciones sueltas que construir() busca por nombre).
# Párpado: (a) el parpadeo cierra a media altura del ojo, no en su borde de abajo; (b) el casquete ya no se posa sobre la cara como una
# burbuja con su aro: donde se acerca a la piel se funde con ella en un filete, y lo que quedaba escondido dentro se tiende bajo la piel.
OJO.update(cierre=100., tope=100.)
PARPADO = dict(filete=.0012, piel=.00012, grosor=.0004, sube=70.)      # grosor: lo pone construir() con el de la cabeza; la malla va bajo la piel lo que mide, porque crece hacia fuera
def _parpado_abajo(theta):
    """Como en estilizado.py con el ojo abierto; a partir de `sube` grados el párpado de abajo sube al encuentro del de arriba y cierran juntos."""
    base = lambda t: -50 + (t - 52) * .3; c = OJO['cierre']; s0 = PARPADO['sube']
    return base(theta) + max(0., min(1., (theta - s0) / (c - s0))) * (78 - c - base(c))
def _asentar_parpado(V, sup, NA):
    d0 = PARPADO['filete']; c0 = Vector((0, -.04, .09))
    for i, v in enumerate(V):
        k = i % (NA + 1)
        if k == NA: continue                                    # el borde libre no se toca: de él cuelgan la pestaña y el pliegue
        hit, loc, nor, _i = sup.closest_point_on_mesh(v)
        if not hit: continue
        if nor.dot(loc - c0) < 0: nor = -nor
        d = (v - loc).dot(nor)
        if d >= d0: continue
        x = d / d0; d2 = d0 * ((x + 1) / 2) ** 2 if x > -1 else max(-.0008, (x + 1) * d0 * .5)      # solo levanta, nunca hunde
        if k == NA - 1: d2 = d + (d2 - d) * .5
        v.xyz = loc + nor * (d2 + PARPADO['piel'] - PARPADO['grosor'])
    return V


# PESTAÑAS: arriba y abajo, colgadas del borde libre de cada párpado (se recalculan en cada pose: parpadeo, guiños y gestos las llevan).
# Resueltas como en _ref/pestanas_grafica.png: una banda gráfica, oscura y plana, tendida sobre el párpado a lo largo de su borde, que
# acaba en punta hacia la nariz y en rabillo hacia la sien; abajo, una línea fina; y, si se piden, púas triangulares en la esquina de fuera.
# Medido en la referencia (ojo de 190 px de ancho): banda de 13 px (7 %), rabillo 45 px (24 %), punta interior 20 px (10 %), línea de abajo
# 3 px, púas de 18 px. est_pestanas_estilo las modula de masculinas (-1: banda fina y pareja, sin puntas) a femeninas (+1: gruesa, cargada
# hacia la comisura, con punta interior y rabillo). El número de vértices solo depende de las propiedades, no de la pose.
PROPS.update({
    'pestanas_estilo': (0., -1., 1., 'Carácter de las pestañas: masculinas (-: banda fina y pareja, sin puntas) o femeninas (+: gruesa, cargada hacia la comisura, con punta interior y rabillo)'),
    'pestanas_largo': (1., .3, 2.5, 'Largo de las puntas de la pestaña (rabillo, punta interior y púas)'),
    'pestanas_inf': (0., 0., .003, 'Grosor de la línea de la pestaña de abajo (0 = sin ella)'),
    'pestanas_mechones': (0, 0, 9, 'Púas triangulares por ojo en la esquina exterior de la pestaña de abajo (y la mitad en la de arriba)')})
PESTANA = dict(alza=.0003, relieve=.0005)      # alza: separación sobre el párpado (se suma a su grosor) · relieve: lomo de la banda
def _hay_pestanas(g): return g('pestanas') > 0 or g('pestanas_inf') > 0
def _estaciones(arc, centro, sentido, ejes):
    """Por cada punto del borde (de lagrimal a comisura): punto, normal del globo, dirección sobre el párpado que se aleja del ojo, tangente y u.
    El globo es un elipsoide (ejes = semiejes lateral, de fondo y vertical) girado hacia la sien: su eje lateral va de un rincón del ojo al otro."""
    arc = list(arc)
    if abs(arc[0].x) > abs(arc[-1].x): arc.reverse()
    m = len(arc); E = []; ex = arc[-1] - arc[0]; ex.z = 0; ex.normalize(); ef = Vector((ex.y, -ex.x, 0))
    if ef.y > 0: ef = -ef
    for i, p in enumerate(arc):
        d_ = p - centro; n = (ex * (d_.dot(ex) / ejes[0] ** 2) + ef * (d_.dot(ef) / ejes[1] ** 2) + Vector((0, 0, d_.z / ejes[2] ** 2))).normalized(); t = (arc[min(m - 1, i + 1)] - arc[max(0, i - 1)]).normalized(); s_ = n.cross(t)
        if s_.z * sentido < 0: s_ = -s_
        E.append((p, n, s_, t, i / (m - 1)))
    return E
def _banda(E, centro, grosor, largo, f, sentido, rabillo, r, base):
    """Banda plana sobre el párpado. f: 0 masculina … 1 femenina; sentido: 1 párpado de arriba, -1 el de abajo. Devuelve vértices y caras."""
    est = []      # (punto del borde, normal, dirección de ancho, ancho)
    for p, n, s_, t, u in E:
        if sentido > 0: w = grosor * ((.80 + .10 * u) * (1 - f) + (.62 + .50 * u ** 1.4) * f)
        else: w = grosor * min(1., (u + .04) / .22) ** .7
        est.append((p, n, s_, w))
    p, n, s_, w = est[0]; t0 = E[0][3]; li = r * (.04 + .09 * f) * largo if sentido > 0 else r * .02       # punta hacia la nariz: sigue el borde y baja
    d_i = (-t0 * .85 + Vector((0, 0, -.35 * sentido))).normalized()
    est = [(p + d_i * li, n, s_, 0.), (p + d_i * (li * .5), n, s_, w * .55)] + est
    p, n, s_, w = est[-1]; t1 = E[-1][3]
    if sentido > 0: lr = r * (.10 + .42 * rabillo) * largo; d_r = (t1 * .75 + Vector((0, -.15, .30 + .30 * rabillo))).normalized()
    else: lr = r * .05; d_r = (t1 * .8 + Vector((0, 0, .3))).normalized()                                  # la de abajo sube a cerrar la comisura
    for k_ in (1, 2, 3): est.append((p + d_r * (lr * k_ / 3) + Vector((0, 0, sentido * lr * .12 * (k_ / 3) ** 2)), n, s_, w * (1 - k_ / 3) ** 1.2))
    V = []; al = PESTANA['alza'] + PARPADO['grosor']
    for p, n, s_, w in est: V += [p - s_ * (w * .12) + n * al, p + s_ * w + n * al, p + s_ * (w * .45) + n * (al + min(PESTANA['relieve'], w * .4))]
    F = [[base + 3 * i + a_, base + 3 * i + (a_ + 1) % 3, base + 3 * (i + 1) + (a_ + 1) % 3, base + 3 * (i + 1) + a_] for i in range(len(est) - 1) for a_ in range(3)]
    i = len(est) // 2; q = [V[k - base] for k in F[3 * i + 1]]
    if (q[1] - q[0]).cross(q[3] - q[0]).dot(q[0] - centro) < 0: F = [f_[::-1] for f_ in F]
    return V, F
def _mechones_pestana(E, cuantos, grosor, largo, f, sentido, r, base, u0=.55, u1=.98):
    """Púas: triángulos planos que nacen del canto de fuera de la banda, tendidos sobre la cara y abiertos en abanico hacia la sien."""
    V = []; F = []; m = len(E); al = PESTANA['alza'] + PARPADO['grosor']
    for k in range(cuantos):
        u = u0 + (u1 - u0) * (k + .5) / cuantos; x = u * (m - 1); i = min(m - 2, int(x)); w = x - i
        (p0, n0, s0, t0, _u0), (p1, n1, s1, t1, _u1) = E[i], E[i + 1]
        p = p0.lerp(p1, w); n = n0.lerp(n1, w).normalized(); s_ = s0.lerp(s1, w).normalized(); t = t0.lerp(t1, w).normalized()
        l_ = r * (.10 + .08 * f) * largo * (.75 + .35 * u); a_ = l_ * .30; d = (s_ * .80 + t * (.25 + .75 * u) + n * .22).normalized()
        b0 = base + len(V); q = p + s_ * (grosor * .7) + n * al
        V += [q - t * a_, q + t * a_, q + n * min(PESTANA['relieve'], a_ * .6) + d * (l_ * .15), q + d * l_]
        fs = [[b0, b0 + 1, b0 + 3], [b0 + 1, b0 + 2, b0 + 3], [b0 + 2, b0, b0 + 3], [b0 + 2, b0 + 1, b0]]
        c_ = (V[-4] + V[-3] + V[-2] + V[-1]) / 4; A, B, C = (V[j - base] for j in fs[0])
        if (B - A).cross(C - A).dot((A + B + C) / 3 - c_) < 0: fs = [x_[::-1] for x_ in fs]
        F += fs
    return V, F
def _sobre_piel(V, sup, lomo):
    """Levanta los vértices que quedarían bajo la piel: junto al ojo abierto el párpado visible es estrecho y enseguida empieza la piel
    del arco y de la ojera, así que la banda se apoya en el párpado o en la piel, lo que quede más fuera. lomo: índices del lomo de la banda."""
    if sup is None: return
    c0 = Vector((0, -.04, .09))
    for i, v in enumerate(V):
        hit, loc, nor, _i = sup.closest_point_on_mesh(v)
        if not hit: continue
        if nor.dot(loc - c0) < 0: nor = -nor
        m = PESTANA['alza'] + PARPADO['grosor'] + (PESTANA['relieve'] if i in lomo else 0.)
        if (v - loc).dot(nor) < m: v.xyz = loc + nor * m
def _pestana(arc, abajo, g, r, centro, base, sup=None):
    lomo = set(); f = (g('pestanas_estilo') + 1) / 2; largo = g('pestanas_largo'); V = []; F = []; nm = int(g('pestanas_mechones'))
    for borde, grosor, sentido in ((arc, g('pestanas'), 1), (abajo, g('pestanas_inf'), -1)):
        if grosor <= 0: continue
        E = _estaciones(borde, centro, sentido, (r, r * g('ojo_fondo'), r * g('ojo_alto')))
        v, f_ = _banda(E, centro, grosor, largo, f, sentido, g('rabillo'), r, base + len(V)); lomo |= {len(V) + k for k in range(2, len(v), 3)}; V += v; F += f_
        n_ = nm if sentido < 0 else nm // 2
        if n_:
            v, f_ = _mechones_pestana(E, n_, grosor, largo, f, sentido, r, base + len(V)); lomo |= {len(V) + k for k in range(2, len(v), 4)}; V += v; F += f_
    _sobre_piel(V, sup, lomo)
    return V, F


# Oreja por partes anatómicas: hélix (reborde enrollado), antihélix con sus dos ramas, concha, raíz del hélix, trago, antitrago y lóbulo.
# Cada parte tiene su control y, con el mapa de parches a la vista, su color.
PROPS.update({
    'oreja_helix': (1., 0., 1.6, 'Hélix: grosor del reborde enrollado de la oreja (0 = pabellón sin reborde)'),
    'oreja_lobulo': (.5, -1., 1.5, 'Lóbulo: grande y colgante (+) o pequeño y pegado a la cara (-)'),
    'oreja_punta': (0., 0., 1., 'Oreja en punta: estira el pabellón hacia arriba y hacia atrás (duende, elfo)'),
    'oreja_giro': (8., -15., 30., 'Inclinación de la oreja hacia atrás, en grados'),
    'oreja_altura': (0., -.02, .02, 'Sube (+) o baja (-) la oreja respecto a la línea de los ojos, en metros')})
OREJA_SUB = [('OrejaHelix', (.93, .72, .44)), ('OrejaAntihelix', (.84, .58, .40)), ('OrejaConcha', (.62, .40, .34)), ('OrejaTrago', (.90, .50, .42)), ('OrejaLobulo', (.96, .80, .62))]
_AH = [[(.30, -.48), (.44, -.15), (.42, .15), (.28, .40)], [(.28, .40), (.18, .68)], [(.28, .40), (-.05, .42), (-.35, .36)]]       # antihélix y sus dos ramas
_CH = [[(-.72, .30), (-.36, .12), (-.10, .05)]]                                                                                     # raíz del hélix
_OREJA_IDX = []
def _dlin(x, y, lineas):
    m = 9.
    for l in lineas:
        for (ax, ay), (bx, by) in zip(l, l[1:]):
            dx, dy = bx - ax, by - ay; t = max(0., min(1., ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); m = min(m, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return m
def _oreja(g, lado, cz):
    """Malla radial: un polo en el conducto, anillos hacia el borde y radios. Así cada parte (cuenco, antihélix, trago, reborde, lóbulo)
    es una banda de anillos o un sector de radios y sus límites son aristas de la malla, no un dentado."""
    h = g('oreja'); W = h * g('oreja_ancho'); an = math.radians(g('oreja_angulo')); det = g('oreja_detalle'); hx = g('oreja_helix'); lb = g('oreja_lobulo'); pt = g('oreja_punta')
    gi = math.radians(g('oreja_giro')); zc = cz - .013 + g('oreja_altura'); yc = -.020; xs = lado(yc - W, zc); Df = .0065 * h / .031; NR, NS = 9, 24
    sm = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t)))
    gau = lambda x, y, cx_, cy_, sx_, sy_: math.exp(-(((x - cx_) / sx_) ** 2 + ((y - cy_) / sy_) ** 2))
    def punto(sg, da, db):
        rho = math.hypot(da, db); tl = sm((-db - .45) / .5); fr = (da + 1) / 2                # tl: cuánto es lóbulo · fr: 0 en la unión con la cabeza, 1 en el borde libre
        u = da * W * (1 + .20 * db); v = db * h
        u = u * (1 - tl * (.24 - .22 * lb)) - tl * .05 * W; v *= 1 + tl * .16 * lb            # lóbulo
        gp = math.exp(-((math.atan2(db, da) - 1.05) / .42) ** 2) * rho * rho * pt * .60       # punta
        u += gp * W * math.cos(1.05); v += gp * h * math.sin(1.05)
        u, v = u * math.cos(gi) + v * math.sin(gi), -u * math.sin(gi) + v * math.cos(gi)      # inclinación
        ph = sm((rho - .68) / .14) * (1 - .30 * sm((rho - .90) / .10)); mh = sm((db + .50) / .30) * sm((da + .85 + .15 * sm((db - .2) / .3)) / .30)
        ah = math.exp(-(_dlin(da, db, _AH) / .085) ** 2); ch = math.exp(-(_dlin(da, db, _CH) / .07) ** 2)
        co = gau(da, db, -.14, -.10, .27, .30); tr = gau(da, db, -.80, -.12, .13, .17); at = gau(da, db, .02, -.50, .15, .10)
        w = (.10 + .42 * rho * rho) * (.25 + .75 * fr) + hx * .62 * ph * mh + det * (.36 * ah + .20 * ch - .30 * co + .44 * tr + .26 * at)
        w = w * (1 - tl) + tl * .22; d = u + W
        return Vector((sg * (xs - .0025 + d * math.sin(an) + w * Df * math.cos(an)), yc - W + d * math.cos(an) - w * Df * math.sin(an), zc + v))
    RHO = [(k / NR) ** .85 for k in range(1, NR + 1)]; V = []; F = []; del _OREJA_IDX[:]
    def zona(k, j):      # cara entre los anillos k-1 y k (k = 0: abanico del polo) y los radios j, j+1
        r1 = RHO[k]; fi = 2 * math.pi * (j + .5) / NS; sn, cs = math.sin(fi), math.cos(fi)
        if sn < -.80 and r1 > .50: return 5                                                   # lóbulo: sector de abajo
        if r1 > .74: return 1                                                                 # reborde (hélix)
        if r1 <= .46: return 3                                                                # cuenco (concha)
        return 4 if cs < -.86 or (sn < -.45 and abs(cs) < .5) else 2                          # trago y antitrago · antihélix
    for sg in (1, -1):
        b0 = len(V); V.append(punto(sg, 0., 0.))
        for r_ in RHO:
            for j in range(NS): fi = 2 * math.pi * j / NS; V.append(punto(sg, r_ * math.cos(fi), r_ * math.sin(fi)))
        id_ = lambda k, j: b0 + 1 + k * NS + j % NS
        fs = [[b0, id_(0, j), id_(0, j + 1)] for j in range(NS)] + [[id_(k - 1, j), id_(k, j), id_(k, j + 1), id_(k - 1, j + 1)] for k in range(1, NR) for j in range(NS)]
        _OREJA_IDX.extend([zona(0, j) for j in range(NS)] + [zona(k, j) for k in range(1, NR) for j in range(NS)])
        q = fs[NS + 3 * NS]
        if (V[q[1]] - V[q[0]]).cross(V[q[3]] - V[q[0]]).x * sg < 0: fs = [f[::-1] for f in fs]
        F += fs
    return V, F


# LABIOS: dos volúmenes, el de arriba y el de abajo. El perfil lleva dos anillos más que en estilizado.py (hombro y bajada), así que el labio
# es una masa redonda y no una arista; cada labio tiene su propio saliente y, en el mapa de parches, su color.
PROPS.update({
    'labio_volumen_sup': (1., .2, 2.5, 'Volumen del labio de arriba: cuánto sale de la cara (1 = lo que da est_labio)'),
    'labio_volumen_inf': (1., .2, 2.5, 'Volumen del labio de abajo: cuánto sale de la cara (1 = lo que da est_labio)'),
    'parpado_grosor': (.0004, .0002, .003, 'Grosor del párpado: de una lámina fina a un aro grueso con canto alrededor del ojo')})
def _labio_anillos(pr, fondo):
    return [(.0022, 1, .0002), (.0019, .93, pr * .55), (.0010, .60, pr), (.0003, .24, pr * .88), (0, 0, pr * .45, -.0003), (-.0005, 0, fondo)]      # borde · hombro · cresta · bajada · filo · pared
def _labio_volumen(g): return g('labio_volumen_sup'), g('labio_volumen_inf')
def _grosor_parpado(g):
    """Grosor real del párpado: el de est_parpado_grosor; con placas nunca menos que el de siempre, y en el mapa de parches un aro bien visible."""
    return max(g('parpado_grosor'), (.0018 if g('parches') else .0009) if g('piezas') else 0.)


# --- 9. AROS COLGADOS DEL LÓBULO (accesorio de un personaje; lo llama su guion, no construir()). El aro cuelga del punto más bajo de la oreja
# y se inclina hacia fuera lo justo para no atravesar el pelo, la cara ni el cuello: se mide contra las piezas, no se coloca a ojo.
def colgar_aros(o, radio=.025, hilo=.0015, giro=58., fuera=.009, nm=56, nh=8, holgura=.0008):
    """Malla (vértices, caras) de dos aros colgados de los lóbulos de la cabeza o, en su espacio local. giro: cuánto mira el aro al frente
    (0 = de canto, 90 = de frente). Devuelve también, por lado, la inclinación en grados y los puntos que siguen tocando algo (0 si queda libre)."""
    N = o.name; dg = bpy.context.evaluated_depsgraph_get()
    def ev(ob):
        me = ob.evaluated_get(dg).data; m = Matrix() if ob is o else ob.matrix_local
        return [m @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
    pts = ev(bpy.data.objects[N + '_orejas'])[0]
    estorbos = [BVHTree.FromPolygons(*ev(x)) for x in [o] + [c for c in o.children if c.type == 'MESH' and len(c.data.polygons) and not c.get('bloqueado')
                                                              and c.name not in (N + '_orejas', N + '_ojos', N + '_parpados', N + '_pestanas')]]
    def toca(p):
        for b in estorbos:
            loc, nor, _i, d = b.find_nearest(p)
            if loc is not None and (d < hilo + holgura or ((p - loc).dot(nor) < 0 and d < .02)): return True
        return False
    V = []; F = []; info = []
    for sg in (1, -1):
        lado = [q for q in pts if q.x * sg > 0]; zmin = min(q.z for q in lado); bajos = [q for q in lado if q.z < zmin + .004]
        cuelga = sum(bajos, Vector()) / len(bajos) + Vector((sg * fuera, -.004, .0035)); mejor = None
        for inc in range(0, 44, 4):                             # primero se prueba el aro a plomo; si toca, se inclina hacia fuera, como apoyado en el pelo
            for dg_ in (0, 14, -14, 28):
                a = math.radians(giro + dg_) * sg; t = math.radians(inc)
                ez = Vector((-sg * math.sin(t), 0, math.cos(t))); eu = Vector((math.sin(a), -math.cos(a), 0)); eu = (eu - ez * eu.dot(ez)).normalized(); c = cuelga - ez * radio
                anillo = [(math.cos(2 * math.pi * i / nm), math.sin(2 * math.pi * i / nm)) for i in range(nm)]
                malos = sum(1 for cu, sn in anillo if sn < .75 and toca(c + (eu * cu + ez * sn) * radio))       # el tramo de arriba va metido en el lóbulo
                if mejor is None or malos < mejor[0]: mejor = (malos, inc, c, eu, ez)
                if not malos: break
            if not mejor[0]: break
        malos, inc, c, eu, ez = mejor; en = eu.cross(ez); b0 = len(V); info.append((inc, malos))
        for i in range(nm):
            fi = 2 * math.pi * i / nm; rd = eu * math.cos(fi) + ez * math.sin(fi)
            for k in range(nh):
                th = 2 * math.pi * k / nh; V.append(c + rd * (radio + hilo * math.cos(th)) + en * (hilo * math.sin(th)))
        F += [[b0 + i * nh + k, b0 + ((i + 1) % nm) * nh + k, b0 + ((i + 1) % nm) * nh + (k + 1) % nh, b0 + i * nh + (k + 1) % nh] for i in range(nm) for k in range(nh)]
    return V, F, info


def _retocar_piezas(o):
    """Ajustes de modificadores y colores que dependen de las piezas nuevas (párpado, pestaña y oreja)."""
    N = o.name; D = bpy.data.objects; planos = bool(o['est_planos']); mapa = bool(o['est_piezas'] and o['est_parches'])
    pp = D.get(N + '_parpados')
    if pp and not pp.get('bloqueado'):
        so = pp.modifiers.get('Grosor')
        if so: so.offset = 1; so.thickness = PARPADO['grosor']                  # hacia fuera, para no tocar el iris ni el brillo: el asiento ya lo descuenta
        if mapa: pp.data.materials[0] = mat('MAT_EST_ParpadoAro', (.42, .68, .56))
    bo = D.get(N + '_boca')
    if bo and not bo.get('bloqueado') and mapa:                                 # el labio de abajo, con su color: las caras de labio van por anillos de 2 m, la mitad de arriba primero
        me = bo.data; R_ = 24; nl = (len(_labio_anillos(0, 0)) - 2) * R_; me.materials.append(mat('MAT_EST_LabioAbajo', (.86, .44, .30)))
        for p in me.polygons:
            if p.index < nl and p.material_index == 0 and p.index % R_ >= R_ // 2: p.material_index = len(me.materials) - 1
    # la pestaña no lleva suavizado por subdivisión: su sección es un triángulo plano y la subdivisión lo encoge hasta dejarlo en un hilo
    pe = D.get(N + '_pestanas')
    if pe and not pe.get('bloqueado'):                                          # y es mate: con brillo, el lomo de la banda se lee como una goma gris con dos filos
        for m in pe.data.materials:
            if m is None: continue
            m.roughness = 1.; m.specular_intensity = 0.; b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
            if b: b.inputs['Roughness'].default_value = 1.; b.inputs['Specular IOR Level'].default_value = 0.
    eo = D.get(N + '_orejas')
    if eo and not eo.get('bloqueado') and len(eo.data.polygons) == len(_OREJA_IDX):
        su = eo.modifiers.get('Subdivision')
        if su and not planos: su.levels = su.render_levels = 1                  # la malla de la oreja ya es fina
        if mapa:
            for nm, c in OREJA_SUB: eo.data.materials.append(mat('MAT_EST_' + nm, c))
            for p, z in zip(eo.data.polygons, _OREJA_IDX): p.material_index = z


def construir(o):
    """Como construir() de estilizado.py, sobre la jaula densa, más la piel animable (claves PIEL), las piezas que la siguen,
    el mapa anatómico de parches y las subunidades de la nariz."""
    if not o.data.shape_keys: raise RuntimeError('%s no tiene deslizadores (shape keys): las piezas se colocan con ellos' % o.name)
    tapas_quads(o); claves_forma(o); claves_parche(o); claves_piel(o); _elegir_parches(o)
    preparar(o); PARPADO['grosor'] = _grosor_parpado(lambda k: o['est_' + k])
    N = _construir_base(o)
    sub = o.modifiers.get('Subdivision')
    if sub and sub.levels and o.data.get('est_densa'): sub.levels = sub.render_levels = 1      # la jaula ya lleva un nivel dentro
    if o['est_piezas'] and o['est_parches']: subunidades_nariz(o)
    _retocar_piezas(o)
    seguir_piel(o)
    if raiz_de(o) is not o: montar(o)
    return N


def montar(o):
    """Como montar() de estilizado.py, y además expr_estirar gobierna la escala del punto de giro: estira o encoge la cabeza a lo largo de su
    propio eje (aunque esté girada) conservando el volumen. El cuello, que cuelga de la raíz, no se deforma."""
    raiz = _montar_base(o); giro = o.parent
    if giro is None or giro.name != o.name + '_giro': return raiz
    if 'expr_estirar' not in o: preparar(o)
    for i in range(3):
        try: giro.driver_remove('scale', i)
        except Exception: pass
        fc = giro.driver_add('scale', i); dr = fc.driver; dr.type = 'SUM'
        var = dr.variables.new(); var.type = 'SINGLE_PROP'; var.targets[0].id = o; var.targets[0].data_path = '["expr_estirar"]'
        for m in list(fc.modifiers): fc.modifiers.remove(m)
        while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
        for k in range(-8, 9):
            s = ESTIRA ** (k / 8); fc.keyframe_points.insert(k / 8, s if i == 2 else s ** -.5).interpolation = 'LINEAR'
        fc.extrapolation = 'CONSTANT'
    return raiz


if __name__ == '__main__': reajustar_seleccion()
