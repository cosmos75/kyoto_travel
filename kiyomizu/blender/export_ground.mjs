// Reads the site plan out of ../kiyomizu.html and writes the ground (heights + distance to the nearest path).
// node export_ground.mjs <out.json> [x0 z0 nx nz]; without a region: round the stage
import fs from 'node:fs';
const src = fs.readFileSync(new URL('../kiyomizu.html', import.meta.url), 'utf8');
const a = src.indexOf('/* ---------------- site plan'), b = src.indexOf('// the heights are baked once');
const sm = src.match(/(?:const|function) sm\b.*|const[^\n;]*\bsm=[^\n;]*;/);
if (a < 0 || b < 0 || !sm) throw new Error('site plan not found in kiyomizu.html');
const { H0, ALLP, pathNear } = new Function(`const PI=Math.PI; ${sm[0]}\n${src.slice(a, b)}\nreturn {H0,ALLP,pathNear};`)();
const [x0 = 110, z0 = -10, nx = 161, nz = 141] = process.argv.slice(3).map(Number), h = [], d = [], o = {};
for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
  const x = x0 + i, z = z0 + j; let m = 9;
  for (const p of ALLP) { pathNear(p.P, x, z, o); m = Math.min(m, o.d - p.w); }
  h.push(+H0(x, z).toFixed(2)); d.push(+m.toFixed(2));
}
if (!h.every(Number.isFinite)) throw new Error('bad height');
fs.writeFileSync(process.argv[2], JSON.stringify({ x0, z0, nx, nz, h, d }));
