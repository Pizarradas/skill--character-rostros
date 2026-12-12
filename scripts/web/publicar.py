# PUBLICAR LA WEB en GitHub Pages: lleva las páginas de _salidas/web/ a la rama gh-pages del repositorio.
#   python scripts/web/publicar.py            prepara la rama gh-pages en local y enseña qué lleva (no sube nada)
#   python scripts/web/publicar.py --subir    además la sube a origin: es lo que publica la web
#
# La rama gh-pages no comparte historia con main y tiene siempre UN solo commit: cada publicación la sustituye entera (push forzado
# solo de esa rama). Así las páginas, que pesan 10–60 MB cada una y cambian enteras al regenerarse, no engordan la historia de main,
# y `_salidas/` sigue sin subirse. No toca la carpeta de trabajo ni la rama en la que estés: el commit se monta con un índice aparte.
# Van el índice (también como index.html, que es lo que abre la dirección del sitio) y, de cada personaje, la página, la captura y el GLB:
# quien descarga la rama se lleva los personajes listos para usar en otro motor.
import os, sys, shutil, subprocess
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
import rutas as R, pagina

RAMA = 'gh-pages'; AVISO = 50 * 2 ** 20; TOPE = 100 * 2 ** 20      # GitHub avisa a partir de 50 MB por archivo y rechaza a partir de 100

LEEME = '''# Personajes de character-rostros

Web: %s

Esta rama la genera `scripts/web/publicar.py` desde la rama `main` y se sustituye entera en cada publicación: no se edita a mano.
Cada carpeta es un personaje: `<nombre>.glb` (el modelo, con sus claves de forma), `<nombre>.html` (página three.js suelta, con el modelo
y el visor dentro: se abre con doble clic) y `<nombre>__web-frente.png` (captura).

%s

El GLB no trae animación: las expresiones son claves de forma y las reglas que el visor añade (parpadeo en tres tramos, expresiones de 0 a 2,
gravedad del pelo…) están en `docs/guias/web-threejs.md` de la rama `main`.
'''

def git(*a, **k):
    r = subprocess.run(('git',) + a, cwd=R.RAIZ, capture_output=True, text=True, encoding='utf-8', **k)
    if r.returncode: raise SystemExit('git %s\n%s' % (' '.join(a), r.stderr.strip() or r.stdout.strip()))
    return r.stdout.strip()

def reunir():
    """Copia a _salidas/tmp/publicar/ lo que se publica. Devuelve la carpeta y la lista (ruta relativa, bytes)."""
    d = os.path.join(R.tmp(), 'publicar'); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    indice = pagina.indice(); lista = []
    def lleva(origen, *destino):
        n = os.path.getsize(origen)
        if n >= TOPE: print('NO VA  %s  (%d MB: GitHub rechaza archivos de 100 MB o más)' % ('/'.join(destino), n // 2 ** 20)); return
        os.makedirs(os.path.join(d, *destino[:-1]), exist_ok=True); shutil.copyfile(origen, os.path.join(d, *destino)); lista.append(('/'.join(destino), n))
    lleva(indice, 'index.html'); lleva(indice, os.path.basename(indice))      # las páginas enlazan a ../PERSONAJES.html
    for s in pagina.personajes():
        for f in (R.web(s), R.web(s, 'web-frente', 'png'), R.web(s, None, 'glb')):
            if os.path.exists(f): lleva(f, s, os.path.basename(f))
    open(os.path.join(d, '.nojekyll'), 'w').close()      # que GitHub sirva los archivos tal cual, sin pasarlos por Jekyll
    open(os.path.join(d, 'README.md'), 'w', encoding='utf-8').write(LEEME % (direccion(), '\n'.join('- `%s/%s.glb` · [verlo](%s%s/%s.html)' % (s, s, direccion(), s, s) for s in pagina.personajes())))
    return d, lista

def direccion():
    u = git('remote', 'get-url', 'origin'); u = u[:-4] if u.endswith('.git') else u
    quien, repo = u.replace(':', '/').split('/')[-2:]
    return 'https://%s.github.io/%s/' % (quien.lower(), repo)

if __name__ == '__main__':
    d, lista = reunir()
    if len(lista) < 3: raise SystemExit('No hay páginas que publicar: exporta algún personaje con exportar_web.py')
    for f, n in lista: print('%8.1f MB  %s%s' % (n / 2 ** 20, f, '   (GitHub avisará: pasa de 50 MB)' if n >= AVISO else ''))
    print('%8.1f MB  en total, %d archivos' % (sum(n for _, n in lista) / 2 ** 20, len(lista)))
    ind = os.path.join(R.tmp(), 'publicar.index')
    if os.path.exists(ind): os.remove(ind)
    e = dict(os.environ, GIT_INDEX_FILE=ind, GIT_WORK_TREE=d)
    git('add', '-A', '.', env=e); arbol = git('write-tree', env=e); os.remove(ind)
    desde = git('rev-parse', '--short', 'HEAD')
    commit = git('commit-tree', arbol, '-m', 'Web de personajes (generada desde %s con scripts/web/publicar.py)' % desde)
    git('update-ref', 'refs/heads/' + RAMA, commit)
    print('OK RAMA %s -> %s (un solo commit, sin historia)' % (RAMA, commit[:8]))
    if '--subir' in sys.argv:
        git('push', '--force', 'origin', '%s:%s' % (RAMA, RAMA))
        print('OK SUBIDA a origin/%s. La web tarda uno o dos minutos en actualizarse: %s' % (RAMA, direccion()))
    else:
        print('No se ha subido nada. Para publicar: python scripts/web/publicar.py --subir   ->   %s' % direccion())
