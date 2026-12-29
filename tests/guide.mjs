// AI-GUIDE.md·README.md의 yaml 예시가 형식표(src/schema.js)를 그대로 통과하는지. 빠지거나 바뀌면 실패
import fs from 'node:fs'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url'; import yaml from 'js-yaml';
const R = fileURLToPath(new URL('../', import.meta.url)); vm.runInThisContext(fs.readFileSync(R + 'src/schema.js', 'utf8') + ';globalThis.SC=SC');
let bad = 0, n = 0; const fail = (t) => { bad++; console.log('실패 ' + t); };
const base = { rooms: [{ id: 'living', name: '거실', rects: [[0, 0, 5, 5]] }] };
const chk = (name, c) => { n++; const b = JSON.stringify(c), r = SC.norm(c); if (JSON.stringify(c) !== b) fail(`${name}: 원본이 바뀜`); for (const x of [...r.er, ...r.wa]) if (!/의 방 ".*"이 없습니다/.test(x)) fail(`${name}: ${x}`); };
for (const f of ['AI-GUIDE.md', 'README.md', ...['install', 'edit', 'devices', 'ai', 'privacy', 'troubleshooting'].map((n) => `docs/${n}.md`)]) for (const [, t] of fs.readFileSync(R + f, 'utf8').matchAll(/```ya?ml\n([\s\S]*?)```/g)) {
  let c; try { c = yaml.load(t); } catch (e) { fail(`${f}: 예시를 읽을 수 없음 ${e.message}`); continue; } if (Array.isArray(c)) { const q = c[0]; c = Array.isArray(q) ? { [q.length > 4 ? 'windows' : 'walls']: c } : q?.k || q?.o ? { furniture: c } : q?.rects ? { rooms: c } : q?.e ? { devices: c } : null; if (!c) { fail(`${f}: 무엇의 예시인지 모름 ${t.slice(0, 40)}`); continue; } }
  if (!c || typeof c !== 'object' || c.views || c.resources || c.strategy || c.logger) continue; if (c.rects) c = { rooms: [{ id: 'living', ...c }] };
  chk(`${f} "${t.slice(0, 40).replace(/\n/g, ' ')}"`, { ...base, ...c });
}
for (const f of ['auto', 'cfg', 'made']) chk(f, JSON.parse(fs.readFileSync(R + `tests/fixtures/${f}.json`)));
console.log(`형식 검사 ${n}개, 실패 ${bad}`); process.exit(bad ? 1 : 0);
