/* node src/build.mjs : src → dist. 엔진과 편집 화면은 읽을 수 있는 그대로 이어 붙이고, 3D 파일 읽기, 안내서, 계절만 esbuild로 묶음 */
import { readFileSync as rd, writeFileSync as wr, copyFileSync } from 'fs'; import { createHash } from 'crypto'; import { fileURLToPath } from 'url'; import { build } from 'esbuild';
const S = fileURLToPath(new URL('.', import.meta.url)), D = S + '../dist/', N = S + '../node_modules/', r = (f) => rd(S + f, 'utf8'), one = (s, a, b) => { if (s.split(a).length !== 2) throw new Error('자리표시가 하나가 아님: ' + a); return s.replace(a, () => b); };
const E = r('engine.js'); if (!E.includes('  furn(f, mesh) {')) throw new Error('engine.js에서 가구 목록(furn)을 찾지 못함'); const V = JSON.parse(rd(S + '../package.json')).version, F = E.slice(E.indexOf('  furn(f, mesh) {')), EK = [...new Set([...F.matchAll(/case '([a-zA-Z0-9]+)'/g)].map((m) => m[1]))].join(' ');
wr(D + 'home-dashboard-3d.js', one(one(one(one(E, '/*@poly*/\n', r('poly.js')), '/*@html*/\n', r('html.js')), '/*@schema*/\n', r('schema.js')), '/*@ver*/', V));
wr(D + 'home-dashboard-3d-editor.js', '/* home-dashboard-3d 편집 화면. 카드를 편집할 때만 불러옵니다. MIT */\n' + r('poly.js') + r('html.js') + r('schema.js') + `/* 카드가 그릴 줄 아는 가구 */\nconst EK = new Set('${EK}'.split(' '));\n` + ['geo', 'ui', 'ui2', 'tpl', 'auto'].map((f) => r(`editor/${f}.js`)).join('') + 'export { roomWalls, carve, fit, run, slant, inQ };\n');
copyFileSync(S + 'assets.js', D + 'home-dashboard-3d-assets.js');
const ext = { name: 't', setup(b) { b.onResolve({ filter: /^three$/ }, () => ({ path: './home3d-three.min.js?r170', external: true })); b.onResolve({ filter: /^three\// }, (a) => ({ path: N + a.path })); b.onResolve({ filter: /^js-yaml$/ }, () => ({ path: N + 'js-yaml/dist/js-yaml.mjs' })); } };
const o = { bundle: true, format: 'esm', minify: true, charset: 'utf8', target: 'es2021', legalComments: 'inline', plugins: [ext], loader: { '.md': 'text', '.yaml': 'text' } };
await build({ ...o, entryPoints: [S + 'glb.js'], outfile: D + 'home-dashboard-3d-glb.js' }); await build({ ...o, entryPoints: [S + 'guide.js'], outfile: D + 'home-dashboard-3d-guide.js' });
await build({ ...o, loader: { '.gz': 'binary', '.webp': 'binary' }, entryPoints: [S + 'season/layer.js'], outfile: D + 'home-dashboard-3d-season.js' });
const T = rd(N + 'three/build/three.module.min.js'); wr(D + 'home3d-three.min.js', T);
for (const f of ['', '-editor', '-assets', '-glb', '-guide', '-season']) { const p = D + `home-dashboard-3d${f}.js`; console.log(p.split('/').pop(), rd(p).length); } console.log('three', createHash('sha256').update(T).digest('hex').slice(0, 12));
