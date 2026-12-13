# PÁGINAS WEB DE LOS PERSONAJES: monta la página three.js de un personaje a partir de su GLB y el índice de todos (PERSONAJES.html).
# Las dos van sobre SYX (syx.min.css) con el CSS y la identidad del proyecto (rostros.css, fuentes.min.css), todo dentro del HTML: se abren con doble clic.
# No necesita Blender ni Node. exportar_web.py lo llama al terminar; suelto sirve para rehacer las páginas tras cambiar una plantilla,
# el CSS o el visor sin volver a exportar:
#   python scripts/web/pagina.py                 rehace todas las páginas de _salidas/web/ y el índice
#   python scripts/web/pagina.py priya           solo la de priya (y el índice)
#   python scripts/web/pagina.py --capturas      además saca con Chrome la captura de frente que enseña el índice
import os, sys, re, base64, html, subprocess, shutil, datetime
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
import rutas as R

def _lee(nombre): return open(os.path.join(AQUI, nombre), encoding='utf-8').read()

def _rellena(plantilla, valores):
    h = _lee(plantilla)
    for marca in valores: assert marca in h, marca
    return re.sub('|'.join(map(re.escape, valores)), lambda m: valores[m.group(0)], h)      # de una pasada: lo ya puesto no se vuelve a mirar

def _estilos(): return {'__SYX__': _lee('syx.min.css'), '__CSS__': _lee('fuentes.min.css') + _lee('rostros.css')}

def montar(salida, titulo, objeto, caras=''):
    """Escribe _salidas/web/<salida>/<salida>.html con el GLB que ya está a su lado. Devuelve la ruta."""
    glb = R.web(salida, None, 'glb'); destino = R.web(salida, None, 'html')
    h = _rellena('plantilla.html', dict(_estilos(), __TITULO__=html.escape(titulo), __OBJETO__=html.escape(objeto), __CARAS__=str(caras),
        __GLB__=base64.b64encode(open(glb, 'rb').read()).decode(), __JS__=_lee('visor.min.js').replace('</script', '<\\/script')))
    open(destino, 'w', encoding='utf-8').write(h); return destino

def datos(salida):
    """Título, objeto y caras de una página ya escrita: se leen de su cabecera, sin cargar el GLB que lleva dentro."""
    ruta = R.web(salida, None, 'html')
    if not os.path.exists(ruta): return None
    c = open(ruta, encoding='utf-8').read(4000); busca = lambda patron: (re.search(patron, c) or [None, ''])[1]
    return {'titulo': html.unescape(busca(r'<title>(.*?) · ')) or salida,
            'objeto': html.unescape(busca(r'rostros:objeto" content="([^"]*)"')) or busca(r'window\.PERSONAJE = "([^"]*)"') or _objeto_antiguo(ruta),
            'caras': busca(r'rostros:caras" content="(\d+)"')}

def _objeto_antiguo(ruta):      # páginas de antes de SYX: el nombre del objeto va después del GLB, al final del archivo
    with open(ruta, 'rb') as f:
        f.seek(0, 2); f.seek(max(0, f.tell() - 2 ** 21)); cola = f.read().decode('utf-8', 'replace')
    return (re.search(r'window\.PERSONAJE = "([^"]*)"', cola) or [None, ''])[1]

def personajes(): return sorted(d for d in os.listdir(os.path.join(R.SALIDAS, 'web')) if os.path.exists(os.path.join(R.SALIDAS, 'web', d, d + '.glb')))

def chrome():
    for c in (os.environ.get('CHROME'), shutil.which('chrome'), shutil.which('chromium'), r'C:\Program Files\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe', '/mnt/c/Program Files/Google/Chrome/Application/chrome.exe'):
        if c and os.path.exists(c): return c

def capturar(salida):
    """Capturas de frente, sin panel, para la ficha del índice: una en claro y otra en oscuro. Devuelve la ruta de la clara o None si no hay Chrome."""
    c = chrome()
    if not c: return None
    win = (lambda r: subprocess.run(['wslpath', '-w', r], capture_output=True, text=True).stdout.strip()) if c.startswith('/mnt/') else (lambda r: r)     # desde WSL, el Chrome de Windows quiere rutas de Windows
    for tema, contenido in (('claro', 'web-frente'), ('oscuro', 'web-frente-oscuro')):
        png = R.web(salida, contenido, 'png')
        subprocess.run([c, '--headless=new', '--window-size=720,720', '--virtual-time-budget=8000', '--hide-scrollbars', '--screenshot=' + win(png),
                        'file:///' + win(R.web(salida)).replace(os.sep, '/').replace('\\', '/') + '#t=0&ui=0&cam=frente&tema=' + tema], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    png = R.web(salida, 'web-frente', 'png'); return png if os.path.exists(png) else None

MESES = ('ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic')
def _fecha(t):
    """(texto, ISO con huso) de un instante: «13 dic 2026 · 12:14», en la hora local de la máquina."""
    d = datetime.datetime.fromtimestamp(t).astimezone(); return '%d\u00a0%s\u00a0%d\u00a0·\u00a0%02d:%02d' % (d.day, MESES[d.month - 1], d.year, d.hour, d.minute), d.isoformat(timespec='minutes')      # espacios duros: la fecha no se parte
def _cuando(t): return '<time datetime="%s">%s</time>' % tuple(reversed(_fecha(t)))
def _miles(n): return '{:,}'.format(int(n)).replace(',', '.')

def indice():
    """Escribe _salidas/web/PERSONAJES.html: una ficha por personaje con página, enlazada a ella. «Actualizado» es la fecha del GLB (la última exportación)."""
    fichas = []; ultima = 0
    for s in personajes():
        d = datos(s)
        if not d: continue
        t = html.escape(d['titulo']); png = R.web(s, 'web-frente', 'png'); osc = R.web(s, 'web-frente-oscuro', 'png'); glb = R.web(s, None, 'glb')
        mb = os.path.getsize(glb) / 2 ** 20; mt = os.path.getmtime(glb); ultima = max(ultima, mt)
        if os.path.exists(png):
            fuente = '<source media="(prefers-color-scheme: dark)" srcset="%s/%s">' % (s, os.path.basename(osc)) if os.path.exists(osc) else ''
            media = '<picture class="rostros-ficha__marco">%s<img class="rostros-ficha__imagen" src="%s/%s" alt="" width="720" height="720" loading="lazy"></picture>' % (fuente, s, os.path.basename(png))
        else: media = '<div class="rostros-ficha" aria-hidden="true">%s</div>' % t[:1].upper()
        filas = [('Actualizado', _cuando(mt) + ' <span class="rostros-ficha__hace" data-hace="%d"></span>' % int(mt))]
        if d['caras']: filas.append(('Caras', _miles(d['caras'])))
        filas.append(('Modelo GLB', ('%.1f' % mb).replace('.', ',') + ' MB'))
        fichas.append('''    <article class="mol-card layout-grid__col-xs-12 layout-grid__col-sm-6 layout-grid__col-lg-4">
      <div class="mol-card__media">%s</div>
      <h2 class="mol-card__title"><a class="mol-card__link" href="%s/%s.html">%s</a></h2>
      <p class="rostros-ficha__objeto">%s</p>
      <div class="mol-card__body"><dl class="rostros-ficha__datos">%s</dl></div>
      <footer class="mol-card__footer"><div class="layout-cluster"><a class="atom-btn atom-btn--secondary atom-btn--size-sm" href="%s/%s.glb" download aria-label="Descargar el GLB de %s">Descargar GLB</a></div></footer>
    </article>''' % (media, s, s, t, html.escape(d['objeto']), ''.join('<div class="rostros-ficha__dato"><dt>%s</dt><dd>%s</dd></div>' % f for f in filas), s, s, t))
    if not fichas:
        fichas = ['''    <div class="mol-empty-state mol-empty-state--bordered layout-grid__col-xs-12">
      <h2 class="mol-empty-state__title">Todavía no hay ningún personaje exportado</h2>
      <p class="mol-empty-state__text">Exporta uno con <code>blender -b BASE-ESTILIZADA-REFINADA.blend -P scripts/web/exportar_web.py -- REP_Priya Priya</code> y aparecerá aquí.</p>
    </div>''']; resumen = 'Cabezas de BASE-ESTILIZADA-REFINADA exportadas a three.js.'
    else:
        resumen = '%d %s de BASE-ESTILIZADA-REFINADA en three.js. Cada página es un archivo suelto con el modelo, el visor y sus pruebas de animación dentro. Última exportación: %s.' % (
            len(fichas), 'cabeza exportada' if len(fichas) == 1 else 'cabezas exportadas', _cuando(ultima))
    destino = R.web_indice(); open(destino, 'w', encoding='utf-8').write(_rellena('plantilla_indice.html', dict(_estilos(), __RESUMEN__=resumen, __FICHAS__='\n'.join(fichas))))
    return destino

if __name__ == '__main__':
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]; capturas = '--capturas' in sys.argv
    for s in arg or personajes():
        d = datos(s)
        if not d or not d['objeto']: print('SIN DATOS', s, '(no tiene página de la que leer título y objeto: expórtalo con exportar_web.py)'); continue
        print('OK PÁGINA', montar(s, d['titulo'], d['objeto'], d['caras']))
        if capturas: print('   captura', capturar(s) or 'no hecha (no encuentro Chrome: variable CHROME)')
    print('OK ÍNDICE', indice())
