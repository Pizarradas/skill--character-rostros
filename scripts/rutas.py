# RUTAS Y NOMBRES DE SALIDA del proyecto. Todos los guiones escriben a través de este módulo: ninguno compone rutas por su cuenta.
#
#   <raíz>/BASE-MAESTRA.blend, BASE-ESTILIZADA-REFINADA.blend      las bases (lo único que se guarda en la raíz)
#   <raíz>/_salidas/bases/<BASE>/                          vistas y láminas de cada base
#   <raíz>/_salidas/tipos/                                 catálogo de tipos de rostro
#   <raíz>/_salidas/personajes/<personaje>/                .blend, etapas y vistas de cada personaje
#   <raíz>/_salidas/web/<personaje>/                       página three.js y GLB
#   <raíz>/_salidas/web/PERSONAJES.html                    índice de las páginas three.js
#   <raíz>/_salidas/pruebas/<AAAA-MM-DD>_<tema>/           pruebas con fecha
#   <raíz>/_salidas/tmp/                                   intermedios (se pueden borrar siempre)
#
# Nombre de archivo:  <sujeto>[__<contenido>].<ext>
#   sujeto     BASE-MAESTRA, BASE-ESTILIZADA-REFINADA, TIPOS-MAESTRA (mayúsculas con guion) o el personaje en minúsculas_con_guion_bajo
#   contenido  minúsculas-con-guiones: etapa (esculpida), vista (frente, tres-cuartos, perfil, detras, cara, ojos, boca, detalle)
#              o lámina (lamina, lamina-tipos, esculpida-lamina); tema-vista si hacen falta los dos (peinados-frente)
#   El doble guion bajo separa sujeto de contenido. Sin números de versión: una salida se regenera y se sobrescribe.
import os, re, datetime

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDAS = os.path.join(RAIZ, '_salidas')
BASE_REALISTA = 'BASE-MAESTRA'
BASE_ESTILIZADA = 'BASE-ESTILIZADA-REFINADA'      # la base estilizada es la refinada: no hay otra
MALLAS_BLENDER_STUDIO = os.path.join(RAIZ, '_base', 'human-base-meshes-bundle-v1.4.1', 'human_base_meshes_bundle.blend')
REFERENCIAS = os.path.join(RAIZ, '_ref')
TEXTURAS = os.path.join(RAIZ, 'texturas')

_SUJETO = re.compile(r'^[A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)*$')
_CONTENIDO = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')

def carpeta(*partes):
    d = os.path.join(*partes); os.makedirs(d, exist_ok=True); return d

def nombre(sujeto, contenido=None, ext='png'):
    """Nombre de archivo según la norma: <sujeto>[__<contenido>].<ext>"""
    if not _SUJETO.match(sujeto): raise ValueError('sujeto no válido (letras, cifras, - o _ sencillos): %r' % sujeto)
    if contenido is not None and not _CONTENIDO.match(contenido): raise ValueError('contenido no válido (minúsculas-con-guiones): %r' % contenido)
    return sujeto + ('__' + contenido if contenido else '') + '.' + ext.lstrip('.')

def slug(texto):
    """Nombre de personaje válido a partir de un texto libre: 'Chica Gato' -> 'chica_gato'"""
    s = re.sub(r'[^a-z0-9]+', '_', texto.lower().translate(str.maketrans('áéíóúüñ', 'aeiouun'))).strip('_')
    if not s: raise ValueError('nombre vacío: %r' % texto)
    return s

def base_blend(sujeto):
    """El .blend de una base, en la raíz del proyecto."""
    return os.path.join(RAIZ, nombre(sujeto, None, 'blend'))

def base(sujeto, contenido, ext='png'):
    return os.path.join(carpeta(SALIDAS, 'bases', sujeto), nombre(sujeto, contenido, ext))

def tipos(sujeto, contenido=None, ext='png'):
    return os.path.join(carpeta(SALIDAS, 'tipos'), nombre(sujeto, contenido, ext))

def personaje(nombre_personaje, contenido=None, ext='png'):
    """_salidas/personajes/<personaje>/<personaje>[__<contenido>].<ext>"""
    return os.path.join(carpeta(SALIDAS, 'personajes', nombre_personaje), nombre(nombre_personaje, contenido, ext))

def web(nombre_personaje, contenido=None, ext='html'):
    return os.path.join(carpeta(SALIDAS, 'web', nombre_personaje), nombre(nombre_personaje, contenido, ext))

def web_indice():
    """_salidas/web/PERSONAJES.html: el índice de las páginas three.js."""
    return os.path.join(carpeta(SALIDAS, 'web'), nombre('PERSONAJES', None, 'html'))

def prueba(tema, fecha=None):
    """Carpeta de una prueba: _salidas/pruebas/<AAAA-MM-DD>_<tema>/ (tema en minúsculas-con-guiones)."""
    if not _CONTENIDO.match(tema): raise ValueError('tema no válido (minúsculas-con-guiones): %r' % tema)
    return carpeta(SALIDAS, 'pruebas', '%s_%s' % (fecha or datetime.date.today().isoformat(), tema))

def tmp(archivo=None):
    d = carpeta(SALIDAS, 'tmp'); return os.path.join(d, archivo) if archivo else d
