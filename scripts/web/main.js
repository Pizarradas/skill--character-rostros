import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { resolveColor } from 'syx-design-system/js/syx-colors.js';      // los colores de SYX son oklch(): three.js los necesita en hex

const N = window.PERSONAJE || 'REP_Priya';        // nombre del objeto cabeza en Blender; lo pone exportar_web.py
const EX = ['alegre', 'enfado', 'sorpresa', 'triste'];
const CONTROLES = [
  ['alegre', 0, 2, 'Alegre'], ['enfado', 0, 2, 'Enfado'], ['sorpresa', 0, 2, 'Sorpresa'], ['triste', 0, 2, 'Triste'],
  ['mandibula', 0, 1, 'Mandíbula'], ['boca_o', 0, 1, 'Boca «o»'], ['boca_e', 0, 1, 'Boca «e»'], ['parpadeo', 0, 1, 'Parpadeo'], ['guino_izq', 0, 1, 'Guiño izq.'], ['guino_der', 0, 1, 'Guiño der.'],
  ['ceja_izq', -1, 1, 'Ceja izq.'], ['ceja_der', -1, 1, 'Ceja der.'], ['boca_lado', -1, 1, 'Boca ladeada'], ['mofletes', -1, 1, 'Mofletes'],
  ['mirada_x', -1, 1, 'Mirada lado'], ['mirada_z', -1, 1, 'Mirada alto'], ['pelo_x', -1, 1, 'Pelo lado'], ['pelo_y', -1, 1, 'Pelo atrás'],
  ['nod', -30, 30, 'Cabeceo °'], ['turn', -60, 60, 'Giro °'], ['tilt', -25, 25, 'Ladeo °'], ['sq', .7, 1.35, 'Estirar todo'], ['sqc', .7, 1.35, 'Estirar cabeza'], ['dz', -.02, .1, 'Altura'],
];
const DEF = Object.fromEntries(CONTROLES.map(c => [c[0], c[0] === 'sq' || c[0] === 'sqc' ? 1 : 0]));
// poses clave en fotogramas a 24 por segundo; lo que no se nombra vuelve a su valor de reposo
const SEQS = {
  bote: { nombre: 'Bote', nota: 'estirar y encoger · tiempos', k: [[0, { alegre: .4 }], [4, { sq: .78, dz: -.012, parpadeo: 1 }], [8, { sq: 1.25, dz: .05, sorpresa: .6, mandibula: .3 }], [12, { dz: .085, alegre: 1, mandibula: .4 }], [16, { sq: 1.2, dz: .04, alegre: .8 }], [19, { sq: .8, dz: -.012, parpadeo: 1, enfado: .3 }], [22, { sq: 1.06, dz: .004, alegre: .5 }], [26, { alegre: .5 }], [34, {}]] },
  sobresalto: { nombre: 'Sobresalto', nota: 'anticipación · exageración · rebote', k: [[0, { alegre: .3 }], [10, { nod: 12, turn: -8, sqc: .88, enfado: .8, ceja_izq: -.6, ceja_der: -.6, mirada_x: -.6 }], [15, { nod: -14, turn: 6, sqc: 1.18, sorpresa: 2, ceja_izq: 1, ceja_der: 1 }], [19, { nod: -6, turn: 3, sqc: .96, sorpresa: 1.8, ceja_izq: .8, ceja_der: .8 }], [23, { nod: -9, turn: 4, sorpresa: 1.6, ceja_izq: .6, ceja_der: .6 }], [36, { nod: -8, turn: 4, sorpresa: 1.2 }], [48, { alegre: .4 }], [56, {}]] },
  giro: { nombre: 'Giro', nota: 'arcos · acción secundaria · arrastre del pelo', k: [[0, { alegre: .3 }], [12, { nod: 10, tilt: 6, turn: 28, parpadeo: 1, alegre: .3 }], [24, { nod: -3, tilt: -4, turn: 52, alegre: 1.5, mirada_x: .5, boca_lado: .8, mandibula: .3 }], [30, { tilt: -3, turn: 46, alegre: 1.2, mirada_x: .4, boca_lado: .6 }], [50, { tilt: -3, turn: 46, alegre: 1, guino_izq: 1 }], [56, { tilt: -3, turn: 46, alegre: 1 }], [70, { alegre: .3 }], [78, {}]] },
  cabeceo: { nombre: 'Cabeceo', nota: 'cuello y punto de giro', k: [[0, {}], [10, { nod: 25, triste: 1.5, mirada_z: -.8 }], [20, { nod: -25, sorpresa: 1, mirada_z: 1 }], [30, { tilt: 20, alegre: 1.2 }], [40, { turn: -45, enfado: 1.2, mandibula: .6 }], [52, {}], [58, {}]] },
  // «¡Hola! ¿Qué tal estás?» en dos capas que no comparten claves. La boca (k) va sílaba a sílaba; la cabeza, las cejas y el gesto (k2) van por frases,
  // con menos claves y algo retrasadas respecto a la boca (acción solapada). Las dos se interpolan con una curva que pasa por las claves sin pararse en ellas:
  // parar en cada clave cada dos o tres fotogramas es lo que daba los saltos.
  habla: { nombre: 'Habla', nota: 'boca por sílabas · cabeza por frases', suave: true,
    k: [[0, {}], [4, { mandibula: .06 }], [8, { boca_o: 1, mandibula: .45 }], [13, { boca_e: .2, mandibula: .8 }], [18, { mandibula: .05 }], [26, { mandibula: .03 }],
      [30, { boca_e: 1, mandibula: .28 }], [35, { mandibula: .9 }], [39, { boca_e: .4, mandibula: .3 }], [43, { boca_e: .9, mandibula: .3 }], [48, { mandibula: 1 }], [53, { boca_e: .6, mandibula: .15 }], [58, {}], [80, {}]],
    k2: [[0, {}], [5, { nod: -3, ceja_izq: .3, ceja_der: .3, sqc: .99 }], [10, { nod: 4, ceja_izq: .6, ceja_der: .6, sqc: 1.02 }], [20, { alegre: .35 }], [28, { tilt: 4, nod: -1, alegre: .3, ceja_izq: .6 }],
      [37, { tilt: 6, nod: -3, ceja_izq: .8, ceja_der: .3, sqc: 1.03 }], [44, { tilt: 3, turn: 4, ceja_izq: .5, ceja_der: .5 }], [50, { turn: 6, nod: 5, ceja_izq: .9, ceja_der: .9, sqc: 1.04 }],
      [58, { turn: 4, nod: 1, tilt: -2, alegre: .5, ceja_izq: .3, ceja_der: .3 }], [66, { alegre: .8, turn: 3, tilt: -4, sqc: .99 }], [74, { alegre: .6, tilt: -2 }], [80, {}]] },
};
SEQS.todo = { nombre: 'Todo seguido', nota: 'las cinco pruebas', k: [] };
const PARTES = []; { let t0 = 0; for (const id of ['bote', 'sobresalto', 'giro', 'cabeceo', 'habla']) { PARTES.push([t0, id]); for (const [f, p] of SEQS[id].k) SEQS.todo.k.push([t0 + f, p]); t0 += SEQS[id].k.at(-1)[0]; } }
const dur = id => SEQS[id].k.at(-1)[0] / 24;
const RANGO = Object.fromEntries(CONTROLES.map(c => [c[0], [c[1], c[2]]]));
const val = (p, c) => c in p ? p[c] : DEF[c];
// curva que pasa por las claves con velocidad continua (Hermite con pendientes de diferencias centradas): el movimiento no se para en cada clave
function curva(k, c, f) {
  let i = 0; while (i < k.length - 2 && f >= k[i + 1][0]) i++;
  const f0 = k[i][0], f1 = k[i + 1][0], v0 = val(k[i][1], c), v1 = val(k[i + 1][1], c), h = f1 - f0, u = (f - f0) / h;
  const m0 = i > 0 ? (v1 - val(k[i - 1][1], c)) / (f1 - k[i - 1][0]) : 0, m1 = i < k.length - 2 ? (val(k[i + 2][1], c) - v0) / (k[i + 2][0] - f0) : 0;
  const u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * v0 + (u3 - 2 * u2 + u) * h * m0 + (-2 * u3 + 3 * u2) * v1 + (u3 - u2) * h * m1;
}
function poseEn(id, t) {
  if (id === 'todo') { let p = PARTES[0]; for (const q_ of PARTES) if (t * 24 >= q_[0]) p = q_; return poseEn(p[1], t - p[0] / 24); }
  const s = SEQS[id], k = s.k, f = Math.max(0, Math.min(k.at(-1)[0], t * 24)), o = {};
  if (s.suave) {
    const capa2 = new Set(s.k2.flatMap(x => Object.keys(x[1])));
    for (const c in DEF) o[c] = Math.max(RANGO[c][0], Math.min(RANGO[c][1], curva(capa2.has(c) ? s.k2 : k, c, f)));
    return o;
  }
  let i = 0; while (i < k.length - 2 && f >= k[i + 1][0]) i++;
  const [f0, a] = k[i], [f1, b] = k[i + 1]; let u = (f - f0) / (f1 - f0); u = u * u * (3 - 2 * u);   // entra y sale despacio
  for (const c in DEF) { const va = val(a, c), vb = val(b, c); o[c] = va + (vb - va) * u; }
  return o;
}
function poseArco(id, t) { const o = poseEn(id, t); o.turn = poseEn(id, t + .07).turn; o.tilt = poseEn(id, t - .07).tilt; return o; }

const q = Object.fromEntries(new URLSearchParams(location.hash.slice(1)));
if (q.ui === '0') document.getElementById('visor').classList.add('is-sin-panel');
if (q.tema === 'claro' || q.tema === 'oscuro') document.documentElement.dataset.theme = q.tema === 'oscuro' ? 'dark' : 'light';
const lienzo = document.getElementById('lienzo');
const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const escena = new THREE.Scene(); escena.background = new THREE.Color();
const camara = new THREE.PerspectiveCamera(26, 1, .01, 20);
const VISTAS = { tres: [.34, .13, .92], frente: [0, .1, 1], perfil: [1, .1, .05], atras: [-.5, .16, -.82], abajo: [.3, -.25, .85] };
camara.position.set(...(VISTAS[q.cam] || VISTAS.tres));
if (q.ojo) camara.position.set(...q.ojo.split(',').map(Number));
if (q.fov) camara.fov = +q.fov;
const orbita = new OrbitControls(camara, lienzo); orbita.target.set(...(q.mira ? q.mira.split(',').map(Number) : [0, .075, .03])); orbita.enableDamping = true; orbita.minDistance = .25; orbita.maxDistance = 3; orbita.update();
escena.add(new THREE.HemisphereLight(0xffffff, 0x7c8494, 1.5));
const sol = new THREE.DirectionalLight(0xfff4e6, 2.3); sol.position.set(.6, 1.1, 1.2); escena.add(sol);
const contra = new THREE.DirectionalLight(0xbfd0ff, .9); contra.position.set(-.8, .5, -1); escena.add(contra);
const suelo = new THREE.Mesh(new THREE.CircleGeometry(.22, 48), new THREE.MeshBasicMaterial()); suelo.rotation.x = -Math.PI / 2; suelo.position.y = -.118; escena.add(suelo);
// El fondo y el suelo salen de los tokens del proyecto (rostros.css), que leen los semánticos de SYX: cambian con el tema y con el modo oscuro.
const oscuro = matchMedia('(prefers-color-scheme: dark)');
function colores() { escena.background.set(resolveColor('--rostros-escena-fondo')); suelo.material.color.set(resolveColor('--rostros-escena-suelo')); }
colores(); oscuro.addEventListener('change', () => { colores(); pintarModo(); });
function esOscuro() { const t = document.documentElement.dataset.theme; return t ? t === 'dark' : oscuro.matches; }
function pintarModo() { const i = document.getElementById('oscuro'); if (i) i.checked = esOscuro(); }

const ctl = { ...DEF }; let raiz, giro, cabeza, mallas = [], y0 = 0;
const estado = { seq: q.seq || null, t: 0, bucle: true, vida: q.vida !== '0', pelo: true, mirar: false, pausa: false };
const pelo = { x: 0, y: 0, vx: 0, vy: 0, previo: null }; const parp = { prox: 2.5, t: -1 }; const raton = { x: 0, y: 0 };
const cl = (v, a, b) => Math.max(a, Math.min(b, v));
function valorClave(nm, c, extra) {
  if (EX.includes(nm)) return cl(c[nm], 0, 1);
  if (nm.endsWith('_max')) return cl(c[nm.slice(0, -4)] - 1, 0, 1);
  switch (nm) {
    case 'parpadeo_a_izq': case 'parpadeo_b_izq': case 'parpadeo_izq': case 'parpadeo_a_der': case 'parpadeo_b_der': case 'parpadeo_der': {
      const p = cl(c.parpadeo + (nm.endsWith('izq') ? c.guino_izq : c.guino_der) + extra.parp, 0, 1) * 3;      // tres tramos: dos poses intermedias y el cierre
      return nm.includes('_a_') ? cl(1 - Math.abs(p - 1), 0, 1) : nm.includes('_b_') ? cl(1 - Math.abs(p - 2), 0, 1) : cl(p - 2, 0, 1);
    }
    case 'ladeo': return c.boca_lado;
    // piel animable de BASE-ESTILIZADA-REFINADA (tabla PIEL de refinado.py): la cabeza y las piezas apoyadas en ella llevan estas claves
    case 'piel_alegre': case 'piel_enfado': case 'piel_sorpresa': case 'piel_triste': { const v = cl(c[nm.slice(5)], 0, 2); return v <= 1 ? v * .6 : .6 + (v - 1) * .4; }
    case 'piel_mofletes': return cl(c.mofletes, -1, 1);
    case 'piel_guino_izq': return cl(c.guino_izq, 0, 1); case 'piel_guino_der': return cl(c.guino_der, 0, 1);
    case 'piel_ladeo_izq': return cl(c.boca_lado, 0, 1); case 'piel_ladeo_der': return cl(-c.boca_lado, 0, 1);
    case 'piel_ceja_izq': return cl(c.ceja_izq, -1, 1); case 'piel_ceja_der': return cl(c.ceja_der, -1, 1);
    case 'mirada_izq': return cl(c.mirada_x + extra.mx, 0, 1); case 'mirada_der': return cl(-(c.mirada_x + extra.mx), 0, 1);
    case 'mirada_arriba': return cl(c.mirada_z + extra.mz, 0, 1); case 'mirada_abajo': return cl(-(c.mirada_z + extra.mz), 0, 1);
    case 'mandibula': case 'mandibula_abre': return cl(c.mandibula, 0, 1.2);
    case 'mandibula_sorpresa': return cl(c.sorpresa, 0, 2);
    case 'pelo_x': return cl(c.pelo_x + extra.px, 0, 1.6); case 'pelo_y': return cl(c.pelo_y + extra.py, 0, 1.6);      // una clave por sentido: cada una esquiva la piel
    case 'pelo_x_neg': return cl(-(c.pelo_x + extra.px), 0, 1.6); case 'pelo_y_neg': return cl(-(c.pelo_y + extra.py), 0, 1.6);
    default: return nm in c ? c[nm] : 0;
  }
}
const XB = new THREE.Vector3(1, 0, 0), YB = new THREE.Vector3(0, 0, -1), ZB = new THREE.Vector3(0, 1, 0), qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
const punta = new THREE.Vector3(), vel = new THREE.Vector3(), qi = new THREE.Quaternion();
function aplicar(c, dt) {
  const r = Math.PI / 180;     // el orden de los giros es el de Blender (XYZ): primero cabeceo, luego ladeo, luego giro
  giro.quaternion.setFromAxisAngle(ZB, c.turn * r).multiply(qa.setFromAxisAngle(YB, c.tilt * r)).multiply(qb.setFromAxisAngle(XB, c.nod * r));
  const s = c.sq, k = 1 / Math.sqrt(s); raiz.scale.set(k, s, k); raiz.position.y = y0 + c.dz;   // estirar conservando el volumen
  const s2 = c.sqc, k2 = 1 / Math.sqrt(s2); giro.scale.set(k2, s2, k2);                          // estirar solo la cabeza, a lo largo de su propio eje
  raiz.updateMatrixWorld(true);
  // arrastre del pelo: un muelle amortiguado que persigue, con retraso, el movimiento de la coronilla
  let px = 0, py = 0;
  if (estado.pelo) {                // gravedad: lo que cuelga sigue apuntando al suelo cuando la cabeza se inclina
    cabeza.getWorldQuaternion(qi).invert(); vel.set(0, -1, 0).applyQuaternion(qi); px = cl(vel.x * 2.8, -1.6, 1.6); py = cl(-vel.z * 2.8, -1.6, 1.6);
  }
  if (estado.pelo && dt > 0) {
    punta.set(0, .17, .04); cabeza.localToWorld(punta);
    if (pelo.previo) {
      vel.copy(punta).sub(pelo.previo).divideScalar(dt); cabeza.getWorldQuaternion(qi).invert(); vel.applyQuaternion(qi);
      const tx = cl(-vel.x * 1.6, -1.5, 1.5), ty = cl(vel.z * 1.6 - vel.y * .5, -1.5, 1.5), K = 150, A = 9;
      pelo.vx += ((tx - pelo.x) * K - pelo.vx * A) * dt; pelo.vy += ((ty - pelo.y) * K - pelo.vy * A) * dt; pelo.x += pelo.vx * dt; pelo.y += pelo.vy * dt;
    }
    pelo.previo = (pelo.previo || new THREE.Vector3()).copy(punta); px += pelo.x; py += pelo.y;
  } else if (!estado.pelo) { pelo.previo = null; pelo.x = pelo.y = pelo.vx = pelo.vy = 0; }
  const extra = { parp: parp.t >= 0 ? Math.sin(Math.PI * cl(parp.t / .16, 0, 1)) : 0, mx: estado.mirar ? raton.x : 0, mz: estado.mirar ? raton.y : 0, px, py };
  for (const m of mallas) for (const nm in m.morphTargetDictionary) m.morphTargetInfluences[m.morphTargetDictionary[nm]] = valorClave(nm, c, extra);
}
function paso(dt) {
  if (estado.seq && !estado.pausa) {
    estado.t += dt; const d = dur(estado.seq);
    if (estado.t >= d) { if (estado.bucle) estado.t %= d; else { estado.t = d; } }
    Object.assign(ctl, poseArco(estado.seq, estado.t)); if (estado.t >= d && !estado.bucle) estado.seq = null;
    pintarDeslizadores();
  }
  if (estado.vida) { parp.prox -= dt; if (parp.prox <= 0) { parp.t = 0; parp.prox = 2 + Math.random() * 3.5; } }
  if (parp.t >= 0) { parp.t += dt; if (parp.t > .16) parp.t = -1; }
  const c = estado.vida && !estado.seq ? { ...ctl, sq: ctl.sq * (1 + .006 * Math.sin(performance.now() / 900)) } : ctl;
  aplicar(c, dt);
}

// ---------- interfaz
const $ = id => document.getElementById(id); const desliz = {};
function pintarDeslizadores() { for (const k in desliz) { desliz[k].value = ctl[k]; desliz[k].nextElementSibling.textContent = (+ctl[k]).toFixed(Math.abs(ctl[k]) >= 10 ? 0 : 2); } }
function interfaz() {
  for (const id in SEQS) {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'rostros-prueba'; b.innerHTML = `<span class="rostros-prueba__nombre">${SEQS[id].nombre}</span><span class="rostros-prueba__nota">${SEQS[id].nota}</span>`; b.dataset.seq = id;
    b.onclick = () => { estado.seq = id; estado.t = 0; estado.pausa = false; marcar(); }; $('pruebas').append(b);
  }
  for (const [k, lo, hi, et] of CONTROLES) {
    const f = document.createElement('label'); f.className = 'rostros-deslizador'; f.innerHTML = `<span>${et}</span><input class="rostros-deslizador__control" type="range" min="${lo}" max="${hi}" step="${(hi - lo) / 200}"><output class="rostros-deslizador__valor"></output>`;
    const i = f.querySelector('input'); i.oninput = () => { estado.seq = null; marcar(); ctl[k] = +i.value; pintarDeslizadores(); }; desliz[k] = i; $('controles').append(f);
  }
  $('parar').onclick = () => { estado.seq = null; Object.assign(ctl, DEF); pintarDeslizadores(); marcar(); };
  for (const k of ['bucle', 'vida', 'pelo', 'mirar']) { $(k).checked = estado[k]; $(k).onchange = () => { estado[k] = $(k).checked; }; }
  for (const v in VISTAS) { const b = document.createElement('button'); b.type = 'button'; b.className = 'atom-btn atom-btn--tertiary atom-btn--size-sm'; b.textContent = { tres: '3/4', frente: 'Frente', perfil: 'Perfil', atras: 'Detrás', abajo: 'Desde abajo' }[v]; b.onclick = () => { camara.position.set(...VISTAS[v]); orbita.update(); }; $('vistas').append(b); }
  addEventListener('pointermove', e => { const r = lienzo.getBoundingClientRect(); raton.x = -cl(((e.clientX - r.left) / r.width - .5) * 2.4, -1, 1); raton.y = -cl(((e.clientY - r.top) / r.height - .4) * 2.4, -1, 1); });
  $('oscuro').onchange = () => { document.documentElement.dataset.theme = $('oscuro').checked ? 'dark' : 'light'; colores(); };
  pintarModo(); pintarDeslizadores(); marcar();
}
function marcar() { for (const b of $('pruebas').children) b.setAttribute('aria-pressed', String(b.dataset.seq === estado.seq)); }
function medir() { const w = lienzo.clientWidth, h = lienzo.clientHeight; if (lienzo.width !== Math.round(w * renderer.getPixelRatio()) || lienzo.height !== Math.round(h * renderer.getPixelRatio())) { renderer.setSize(w, h, false); camara.aspect = w / h; camara.updateProjectionMatrix(); } }

// ---------- carga
const b64 = document.getElementById('glb').textContent.trim();
const bin = Uint8Array.from(atob(b64), ch => ch.charCodeAt(0));
new GLTFLoader().parse(bin.buffer, '', gltf => {
  escena.add(gltf.scene); raiz = gltf.scene.getObjectByName(N + '_raiz'); giro = gltf.scene.getObjectByName(N + '_giro'); cabeza = gltf.scene.getObjectByName(N);
  gltf.scene.traverse(o => { if (o.isMesh) { o.frustumCulled = false; if (o.morphTargetDictionary) mallas.push(o); if (o.material.name.includes('Oro')) { o.material.metalness = .55; o.material.roughness = .3; } else { o.material.roughness = Math.max(o.material.roughness, .55); o.material.metalness = 0; } } });
  // Párpados: su contorno lleva las normales de la piel (modificador «Fundido»), pero las claves traen normales calculadas de la geometría y,
  // al parpadear, devolvían el canto duro del aro. El peso del contorno viene en la UV: donde vale 1 la clave no cambia la normal.
  gltf.scene.traverse(o => { const g = o.isMesh && o.name.includes('_parpados') && o.geometry; if (!g || !g.attributes.uv || !g.morphAttributes.normal) return;
    for (const mn of g.morphAttributes.normal) { for (let i = 0; i < mn.count; i++) { const k = 1 - Math.min(1, Math.max(0, g.attributes.uv.getX(i))); mn.setXYZ(i, mn.getX(i) * k, mn.getY(i) * k, mn.getZ(i) * k); } mn.needsUpdate = true; } });
  y0 = raiz.position.y; interfaz();
  let claves = 0; for (const m of mallas) claves += Object.keys(m.morphTargetDictionary).length;
  if (q.prueba) { sondas(); return; }
  const fijo = q.t !== undefined;
  if (fijo) {                      // captura de un instante: se simula desde cero para que el pelo llegue con su inercia
    estado.vida = false; const T = +q.t; let t = 0;
    if (q.pose) Object.assign(ctl, JSON.parse(decodeURIComponent(q.pose)));
    while (t < T + 1e-6) { if (estado.seq) Object.assign(ctl, poseArco(estado.seq, t)); aplicar(ctl, 1 / 60); t += 1 / 60; }
    estado.seq = null; pintarDeslizadores(); medir(); renderer.render(escena, camara); document.title = 'listo';
    $('datos').textContent = `${renderer.info.render.triangles.toLocaleString('es')} triángulos · ${renderer.info.render.calls} llamadas · ${claves} claves`;
    return;
  }
  let antes = performance.now(), cuadros = 0, acum = 0, ms = 0;
  renderer.setAnimationLoop(ahora => {
    const dt = Math.min(.05, (ahora - antes) / 1000); antes = ahora; medir();
    const a = performance.now(); paso(dt); orbita.update(); renderer.render(escena, camara); ms += performance.now() - a;
    cuadros++; acum += dt;
    if (acum >= .5) { $('datos').textContent = `${Math.round(cuadros / acum)} fps · ${(ms / cuadros).toFixed(1)} ms por fotograma · ${renderer.info.render.triangles.toLocaleString('es')} triángulos · ${renderer.info.render.calls} llamadas · ${claves} claves`; cuadros = 0; acum = 0; ms = 0; }
  });
}, e => { $('datos').textContent = 'No se pudo leer el modelo: ' + e; });

// ---------- sondas: medidas hechas dentro de la propia página (se leen del DOM)
function horneada(m) {            // copia estática de una malla con sus claves aplicadas, en coordenadas de mundo
  const g = m.geometry, n = g.attributes.position.count, p = new Float32Array(n * 3), v = new THREE.Vector3(); m.updateWorldMatrix(true, false);
  for (let i = 0; i < n; i++) { m.getVertexPosition(i, v).applyMatrix4(m.matrixWorld); p[i * 3] = v.x; p[i * 3 + 1] = v.y; p[i * 3 + 2] = v.z; }
  const h = new THREE.BufferGeometry(); h.setAttribute('position', new THREE.BufferAttribute(p, 3)); if (g.index) h.setIndex(g.index); h.computeBoundingSphere(); h.computeBoundingBox();
  const o = new THREE.Mesh(h, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })); o.userData.p = p; return o;
}
function sondas() {
  const R = {}, todas = []; escena.traverse(o => { if (o.isMesh && o !== suelo) todas.push(o); });
  const por = (trozo, mat) => todas.filter(o => (o.name.includes(trozo) || (o.parent && o.parent.name.includes(trozo))) && (!mat || o.material.name.includes(mat)));
  const rc = new THREE.Raycaster(), V = new THREE.Vector3(), D = new THREE.Vector3();
  const pon = (c, grav) => { estado.pelo = !!grav; pelo.previo = null; pelo.x = pelo.y = pelo.vx = pelo.vy = 0; aplicar({ ...DEF, ...c }, 0); escena.updateMatrixWorld(true); };
  const dentro = (p, ms) => { for (const m of ms) { rc.set(p, D.set(.31, .87, .39).normalize()); if (rc.intersectObject(m, false).length % 2) return true; } return false; };
  // 1. ojo contra párpado: cuánto atraviesa el iris el párpado y cuánto iris queda a la vista
  const ojo = {};
  for (const [nm, c] of Object.entries({ neutra: {}, 'parpadeo .25': { parpadeo: .25 }, 'parpadeo .5': { parpadeo: .5 }, 'parpadeo .75': { parpadeo: .75 }, 'parpadeo 1': { parpadeo: 1 }, 'enfado 1': { enfado: 1 }, 'enfado 2': { enfado: 2 }, 'alegre 2': { alegre: 2 }, 'alegre 2 + parpadeo .5': { alegre: 2, parpadeo: .5 }, 'sorpresa 2': { sorpresa: 2 }, 'triste 2': { triste: 2 }, 'mirada lado 1': { mirada_x: 1 }, 'mirada arriba 1': { mirada_z: 1 }, 'mirada abajo + parpadeo .5': { mirada_z: -1, parpadeo: .5 }, 'enfado 2 + mirada arriba': { enfado: 2, mirada_z: 1 } })) {
    pon(c); const lid = horneada(por('_parpados')[0]), bl = horneada(por('_ojos', 'OjoBlanco')[0]), ir = por('_ojos').filter(o => !o.material.name.includes('OjoBlanco')).map(horneada);
    let peor = 0, vis = 0, tot = 0;
    for (const sg of [1, -1]) {
      const c0 = new THREE.Vector3(); let n = 0; const pb = bl.userData.p;
      for (let i = 0; i < pb.length; i += 3) if (pb[i] * sg > 0) { c0.x += pb[i]; c0.y += pb[i + 1]; c0.z += pb[i + 2]; n++; } c0.divideScalar(n);
      for (const m of ir) { const p = m.userData.p; for (let i = 0; i < p.length; i += 9) { if (p[i] * sg <= 0) continue; V.set(p[i], p[i + 1], p[i + 2]); const r = V.distanceTo(c0); rc.set(c0, D.copy(V).sub(c0).normalize()); const h = rc.intersectObject(lid, false); tot++; if (!h.length) vis++; else peor = Math.max(peor, r - h[0].distance); } }
    }
    ojo[nm] = { 'iris a la vista %': Math.round(100 * vis / tot), 'iris atraviesa el párpado mm': +(1000 * Math.max(0, peor)).toFixed(2) };
  }
  R.ojo = ojo;
  // 2. pelo: qué parte de los mechones queda metida dentro de la piel (cabeza, cuello, orejas)
  const pel = {};
  for (const [nm, c] of Object.entries({ reposo: {}, 'pelo atrás 1': { pelo_y: 1 }, 'pelo delante 1': { pelo_y: -1 }, 'pelo lado 1': { pelo_x: 1 }, 'pelo atrás 1.5': { pelo_y: 1.5 }, 'cabeceo +25': { nod: 25 }, 'cabeceo -25': { nod: -25 }, 'giro 50': { turn: 50 }, 'ladeo 20': { tilt: 20 }, 'ladeo 20 + pelo lado -1': { tilt: 20, pelo_x: -1 }, 'mandíbula 1': { mandibula: 1 } })) {
    pon(c, true); const piel = [por(N).filter(o => o.name === N || (o.parent && o.parent.name === N && o.material.name.includes('Piel')))[0], por('_cuello')[0], por('_orejas')[0]].filter(Boolean).map(horneada);
    const p = horneada(por('_mechones')[0]).userData.p; let d = 0, t = 0;
    for (let i = 0; i < p.length; i += 3 * 12) { t++; if (dentro(V.set(p[i], p[i + 1], p[i + 2]), piel)) d++; }
    pel[nm] = +(100 * d / t).toFixed(1);
    if (nm === 'reposo' || nm === 'pelo delante 1') pel[nm + ' · cabeza / cuello / orejas'] = piel.map(m => { let n = 0; for (let i = 0; i < p.length; i += 3 * 12) if (dentro(V.set(p[i], p[i + 1], p[i + 2]), [m])) n++; return +(100 * n / t).toFixed(1); }).join(' / ');
  }
  R['mechones dentro de la piel %'] = pel;
  // 3. silueta: cuánto cambia el contorno
  const rt = new THREE.WebGLRenderTarget(256, 256), negro = new THREE.MeshBasicMaterial({ color: 0, side: THREE.DoubleSide }), px = new Uint8Array(256 * 256 * 4), cam2 = new THREE.PerspectiveCamera(20, 1, .01, 10);
  const sil = (c, vista) => { pon(c); cam2.position.set(...vista); cam2.lookAt(0, .075, .03); suelo.visible = false; escena.overrideMaterial = negro; const f = escena.background; escena.background = new THREE.Color(0xffffff); renderer.setRenderTarget(rt); renderer.render(escena, cam2); renderer.readRenderTargetPixels(rt, 0, 0, 256, 256, px); renderer.setRenderTarget(null); escena.overrideMaterial = null; escena.background = f; suelo.visible = true; const a = new Uint8Array(65536); for (let i = 0; i < 65536; i++) a[i] = px[i * 4] < 128 ? 1 : 0; return a; };
  const S = {};
  for (const [vn, vista] of [['frente', [0, .08, 1.3]], ['perfil', [1.3, .08, .03]]]) {
    const a0 = sil({}, vista); let area = 0; for (const x of a0) area += x;
    for (const [nm, c] of Object.entries({ 'alegre 2': { alegre: 2 }, 'enfado 2': { enfado: 2 }, 'sorpresa 2': { sorpresa: 2 }, 'triste 2': { triste: 2 }, 'mandíbula 1': { mandibula: 1 }, 'parpadeo': { parpadeo: 1 }, 'cejas +1': { ceja_izq: 1, ceja_der: 1 }, 'pelo lado 1': { pelo_x: 1 }, 'cabeceo 15': { nod: 15 }, 'ladeo 12': { tilt: 12 } })) { const a = sil(c, vista); let dif = 0; for (let i = 0; i < 65536; i++) dif += a[i] ^ a0[i]; (S[nm] ||= {})[vn] = +(100 * dif / area).toFixed(2); }
  }
  R['cambio de silueta %'] = S;
  // 4. arcos: trayectoria de la punta de la nariz en cada prueba (flecha del arco respecto a la cuerda)
  const arcos = {};
  for (const id of ['sobresalto', 'giro', 'cabeceo']) {
    const k = SEQS[id].k; const tramos = [];
    for (let i = 0; i < k.length - 1; i++) {
      const pts = []; for (let j = 0; j <= 12; j++) { pon(poseArco(id, (k[i][0] + (k[i + 1][0] - k[i][0]) * j / 12) / 24)); pts.push(cabeza.localToWorld(new THREE.Vector3(0, .07, .15))); }
      const a = pts[0], b = pts[12], cu = a.distanceTo(b); if (cu < .01) continue; let f = 0; const ab = b.clone().sub(a).normalize();
      for (const p of pts) { const ap = p.clone().sub(a); f = Math.max(f, ap.sub(ab.clone().multiplyScalar(ap.dot(ab))).length()); }
      tramos.push({ tramo: k[i][0] + '-' + k[i + 1][0], 'recorrido mm': Math.round(cu * 1000), 'flecha %': Math.round(100 * f / cu) });
    }
    arcos[id] = tramos;
  }
  R.arcos = arcos;
  // 5. inercia del pelo durante "todo seguido": picos, tiempo en el tope y tiempo de asentamiento
  estado.pelo = true; pelo.previo = null; pelo.x = pelo.y = pelo.vx = pelo.vy = 0; const T = dur('todo'); let mx = 0, my = 0, tope = 0, cruces = 0, sig = 0, ult = 0;
  for (let t = 0; t < T + 2; t += 1 / 60) { aplicar(t < T ? poseArco('todo', t) : { ...DEF }, 1 / 60); mx = Math.max(mx, Math.abs(pelo.x)); my = Math.max(my, Math.abs(pelo.y)); if (Math.abs(pelo.x) > 1.45 || Math.abs(pelo.y) > 1.45) tope += 1 / 60; if (t > T) { const s2 = Math.sign(pelo.y); if (s2 && s2 !== sig) { cruces++; sig = s2; } if (Math.abs(pelo.x) > .02 || Math.abs(pelo.y) > .02) ult = t - T; } }
  R['inercia del pelo'] = { 'pico lado': +mx.toFixed(2), 'pico atrás/delante': +my.toFixed(2), 'segundos en el tope': +tope.toFixed(2), 'asentamiento s': +ult.toFixed(2), 'oscilaciones al parar': cruces };
  // 6. estirar con la cabeza girada: cizalla (los ejes de la cabeza dejan de ser perpendiculares)
  const ciz = {};
  for (const [nm, c] of Object.entries({ 'raíz: estirar 1.25 + cabeceo 25': { sq: 1.25, nod: 25 }, 'cabeza: estirar 1.25 + cabeceo 25': { sqc: 1.25, nod: 25 }, 'cabeza: encoger .78 + ladeo 20': { sqc: .78, tilt: 20 } })) { pon(c); const e = cabeza.matrixWorld.elements, x = new THREE.Vector3(e[0], e[1], e[2]).normalize(), y = new THREE.Vector3(e[4], e[5], e[6]).normalize(), z = new THREE.Vector3(e[8], e[9], e[10]).normalize(); ciz[nm] = +Math.max(Math.abs(90 - x.angleTo(y) * 180 / Math.PI), Math.abs(90 - y.angleTo(z) * 180 / Math.PI), Math.abs(90 - x.angleTo(z) * 180 / Math.PI)).toFixed(1); }
  R['cizalla al estirar girada (grados)'] = ciz;
  const pre = document.createElement('pre'); pre.id = 'res'; pre.textContent = 'SONDAS' + JSON.stringify(R) + 'FIN'; document.body.append(pre); document.title = 'listo';
}
