# COMPROBACIÓN DEL PROYECTO antes de subir cambios: que las bases son las que generan los guiones y que la raíz está limpia.
# Uso (desde la raíz del proyecto):  blender -b BASE-ESTILIZADA-REFINADA.blend --python-exit-code 1 -P scripts/comprobar.py
# No escribe nada. Termina con «COMPROBADO» o con la lista de fallos y código de salida 1.
import bpy, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rutas as R

D = bpy.data; fallos = []; avisos = []
def comprobar(ok, texto):
    print('  %s  %s' % ('bien ' if ok else 'FALLO', texto))
    if not ok: fallos.append(texto)

# raíz: solo las bases
bases = {R.nombre(R.BASE_REALISTA, None, 'blend'), R.nombre(R.BASE_ESTILIZADA, None, 'blend')}
blends = {f for f in os.listdir(R.RAIZ) if f.lower().endswith('.blend')}
comprobar(blends == bases, 'en la raíz solo están las dos bases' + ('' if blends == bases else ' (sobran o faltan: %s)' % ', '.join(sorted(blends ^ bases))))
restos = [f for f in os.listdir(R.RAIZ) if re.search(r'\.blend\d+$', f)]
if restos: avisos.append('copias de seguridad de Blender en la raíz (no se suben, se pueden borrar): ' + ', '.join(restos))

# BASE-ESTILIZADA-REFINADA: es el archivo cargado
comprobar(os.path.normcase(os.path.abspath(D.filepath)) == os.path.normcase(R.base_blend(R.BASE_ESTILIZADA)), 'el archivo cargado es BASE-ESTILIZADA-REFINADA.blend')
cab = D.objects.get('EST_cabeza')
comprobar(cab is not None and len(cab.data.vertices) == 770 and all(len(p.vertices) == 4 for p in cab.data.polygons),
          'EST_cabeza tiene 770 vértices y solo quads' + ('' if cab is None else ' (tiene %d vértices)' % len(cab.data.vertices)))
def guion(f): return open(os.path.join(R.RAIZ, 'scripts', f), encoding='utf-8').read()
FIN = "if __name__ == '__main__': reajustar_seleccion()"; txt = D.texts.get('EST_reajustar.py')
fuente = guion('estilizado.py').rstrip(); fuente = (fuente[:-len(FIN)] if fuente.endswith(FIN) else fuente) + '\n' + guion('refinado.py')      # como lo monta base_refinada.py
comprobar(txt is not None and txt.as_string().strip() == fuente.strip(), 'el texto EST_reajustar.py de dentro coincide con scripts/estilizado.py + scripts/refinado.py (si no: regenerar la base)')
comprobar(cab is not None and {'piel_alegre', 'piel_mofletes'} <= set(cab.data.shape_keys.key_blocks.keys()), 'EST_cabeza lleva las claves de piel')
cabezas = [o for o in D.objects if o.get('est_base')]
sin = [o.name for o in cabezas if not (o.parent and o.parent.parent)]
comprobar(cabezas and not sin, '%d cabezas, todas con montaje raíz -> giro -> cabeza' % len(cabezas) + ('' if not sin else ' (sin montaje: %s)' % ', '.join(sin)))
movidas = [o.name for o in cabezas for k in o.data.shape_keys.key_blocks[1:] if o.name == 'EST_cabeza' and abs(k.value) > 1e-6]
comprobar(not movidas, 'EST_cabeza tiene todos los deslizadores a cero')
ext = [i.filepath for i in D.images if i.filepath]
comprobar(not ext, 'BASE-ESTILIZADA-REFINADA no depende de imágenes externas')

# BASE-MAESTRA: se mira dentro sin abrirla
try:
    with D.libraries.load(R.base_blend(R.BASE_REALISTA)) as (origen, _):
        nombres = set(origen.objects)
    comprobar({'BASE_cabeza', 'BASE_busto'} <= nombres, 'BASE-MAESTRA.blend contiene BASE_cabeza y BASE_busto')
except Exception as e:
    comprobar(False, 'BASE-MAESTRA.blend se puede leer (%s)' % e)
for f in ('refinado.py', 'base_refinada.py'): comprobar(os.path.exists(os.path.join(R.RAIZ, 'scripts', f)), 'existe scripts/' + f)
comprobar(os.path.exists(os.path.join(R.TEXTURAS, 'zonas_cabeza.png')), 'existe texturas/zonas_cabeza.png (la usa BASE-MAESTRA)')

# documentación y visor
leeme = open(os.path.join(R.RAIZ, 'README.md'), encoding='utf-8').read()
rotas = [m for m in re.findall(r'\]\((docs/[^)]+)\)', leeme) if not os.path.exists(os.path.join(R.RAIZ, m))]
comprobar(not rotas, 'las imágenes del README existen' + ('' if not rotas else ' (faltan: %s)' % ', '.join(rotas)))
w = os.path.join(R.RAIZ, 'scripts', 'web')
comprobar(os.path.exists(os.path.join(w, 'visor.min.js')), 'existe scripts/web/visor.min.js')
for f in ('syx.min.css', 'fuentes.min.css', 'rostros.css', 'plantilla.html', 'plantilla_indice.html'): comprobar(os.path.exists(os.path.join(w, f)), 'existe scripts/web/' + f)
if os.path.getmtime(os.path.join(w, 'main.js')) > os.path.getmtime(os.path.join(w, 'visor.min.js')) + 2:
    avisos.append('scripts/web/main.js es más reciente que visor.min.js: si lo has cambiado, recompila (cd scripts/web && npm install && npm run build)')

# guías: fuente única en docs/guias, enlazadas desde AGENTS.md; los adaptadores de cada herramienta solo apuntan
def leer(*partes): return open(os.path.join(R.RAIZ, *partes), encoding='utf-8').read()
gd = os.path.join(R.RAIZ, 'docs', 'guias'); guias = sorted(f[:-3] for f in os.listdir(gd) if f.endswith('.md')); agentes = leer('AGENTS.md')
falta = [g for g in guias if 'docs/guias/%s.md' % g not in agentes]
comprobar(guias and not falta, 'las %d guías de docs/guias están en la tabla de AGENTS.md' % len(guias) + ('' if not falta else ' (faltan: %s)' % ', '.join(falta)))
sk = os.path.join(R.RAIZ, '.claude', 'skills'); punteros = sorted(os.listdir(sk)) if os.path.isdir(sk) else []
malos = [s for s in punteros if s not in guias or 'docs/guias/%s.md' % s not in leer('.claude', 'skills', s, 'SKILL.md') or len(leer('.claude', 'skills', s, 'SKILL.md').splitlines()) > 8]
comprobar(not malos, 'los adaptadores de .claude/skills solo apuntan a su guía' + ('' if not malos else ' (revisar: %s)' % ', '.join(malos)))
if punteros and set(guias) - set(punteros): avisos.append('guías sin puntero en .claude/skills (Claude Code no las verá como skill): ' + ', '.join(sorted(set(guias) - set(punteros))))
if os.path.exists(os.path.join(R.RAIZ, 'CLAUDE.md')): comprobar('@AGENTS.md' in leer('CLAUDE.md') and len(leer('CLAUDE.md').splitlines()) <= 8, 'CLAUDE.md solo importa AGENTS.md')

for a in avisos: print('  aviso  ' + a)
if fallos: print('NO COMPROBADO: %d fallo(s)' % len(fallos)); raise SystemExit(1)
print('COMPROBADO')
