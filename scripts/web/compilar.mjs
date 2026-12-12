// Compila lo que las páginas llevan dentro y que se guarda en el repositorio, para que exportar no necesite Node:
//   visor.min.js   main.js con three.js dentro
//   syx.min.css      el tema de SYX (syx-design-system), tal cual
//   fuentes.min.css  las fuentes de la identidad incrustadas, porque la página es un archivo suelto
// Uso:  cd scripts/web && npm install && npm run build
import { build } from 'esbuild';
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

const TEMA = JSON.parse(readFileSync('package.json', 'utf8')).syx.theme;
await build({ entryPoints: ['main.js'], bundle: true, minify: true, format: 'iife', outfile: 'visor.min.js' });

const req = createRequire(import.meta.url), raiz = p => path.dirname(req.resolve(p + '/package.json'));
const syx = raiz('syx-design-system');
writeFileSync('syx.min.css', readFileSync(path.join(syx, 'dist', `${TEMA}.full.min.css`), 'utf8'));      // las fuentes del tema no se incrustan: la identidad usa las suyas

// Las fuentes de la identidad «Arcilla» (rostros.css), incrustadas: cuatro archivos, subconjunto latino.
const FUENTES = [
  ['Bricolage Grotesque', 500, path.join(raiz('@fontsource/bricolage-grotesque'), 'files', 'bricolage-grotesque-latin-500-normal.woff2')],
  ['Instrument Sans', 400, path.join(raiz('@fontsource/instrument-sans'), 'files', 'instrument-sans-latin-400-normal.woff2')],
  ['Instrument Sans', 500, path.join(raiz('@fontsource/instrument-sans'), 'files', 'instrument-sans-latin-500-normal.woff2')],
  ['DM Mono', 400, path.join(syx, 'fonts', 'google-dm-mono', 'DMMono-Regular.woff2')],
];
const caras = FUENTES.map(([familia, peso, archivo]) =>
  `@font-face{font-family:"${familia}";font-weight:${peso};font-style:normal;font-display:swap;src:url("data:font/woff2;base64,${readFileSync(archivo).toString('base64')}") format("woff2")}`).join('\n');
writeFileSync('fuentes.min.css', caras + '\n');
console.log(`OK visor.min.js · syx.min.css (tema ${TEMA}) · fuentes.min.css (${FUENTES.length} fuentes, ${Math.round(caras.length / 1024)} KB)`);
