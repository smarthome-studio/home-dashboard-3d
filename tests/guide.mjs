// AI-GUIDE.md·README.md의 yaml 예시가 형식표(src/schema.js)를 그대로 통과하는지. 빠지거나 바뀌면 실패
import fs from 'node:fs'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url'; import yaml from 'js-yaml';
const R = fileURLToPath(new URL('../', import.meta.url)); vm.runInThisContext(fs.readFileSync(R + 'src/schema.js', 'utf8') + ';globalThis.SC=SC');
let bad = 0, n = 0; const fail = (t) => { bad++; console.log('실패 ' + t); };
const base = { rooms: [{ id: 'living', name: '거실', rects: [[0, 0, 5, 5]] }] };
const chk = (name, c, whole) => { n++; const b = JSON.stringify(c), r = SC.norm(c); if (JSON.stringify(c) !== b) fail(`${name}: 원본이 바뀜`); for (const x of [...r.er, ...r.wa]) if (whole || !/의 방 ".*"이 없습니다|의 room ".*"\S* 없는 방이라 뺐습니다/.test(x)) fail(`${name}: ${x}`); };
for (const f of ['AI-GUIDE.md', 'README.md', ...['install', 'edit', 'devices', 'ai', 'privacy', 'troubleshooting'].map((n) => `docs/${n}.md`)]) for (const [, t] of fs.readFileSync(R + f, 'utf8').matchAll(/```ya?ml\n([\s\S]*?)```/g)) {
  let c; try { c = yaml.load(t); } catch (e) { fail(`${f}: 예시를 읽을 수 없음 ${e.message}`); continue; } if (Array.isArray(c)) { const q = c[0]; c = Array.isArray(q) ? { [q.length > 4 ? 'windows' : 'walls']: c } : q?.k || q?.o ? { furniture: c } : q?.rects ? { rooms: c } : q?.e ? { devices: c } : null; if (!c) { fail(`${f}: 무엇의 예시인지 모름 ${t.slice(0, 40)}`); continue; } }
  if (!c || typeof c !== 'object' || c.views || c.resources || c.strategy || c.logger) continue; if (c.rects) c = { rooms: [{ id: 'living', ...c }] };
  chk(`${f} "${t.slice(0, 40).replace(/\n/g, ' ')}"`, { ...base, ...c });
}
for (const f of ['auto', 'cfg', 'made']) chk(f, JSON.parse(fs.readFileSync(R + `tests/fixtures/${f}.json`)), true);
/* 예시 집은 방까지 모두 든 설정이므로 없는 방을 가리켜도 실패 */ { let c; try { c = yaml.load(fs.readFileSync(R + 'example.yaml', 'utf8')); } catch (e) { fail('example.yaml을 읽을 수 없음 ' + e.message); } if (c) { if (!c.rooms?.length) fail('example.yaml에 방이 없음'); chk('example.yaml', c, true); } }
/* 가구 목록을 고치고 다시 만들지 않은 것 (python3 tools/catalog.py) */ { const t = fs.readFileSync(R + 'tools/catalog.py', 'utf8'), i = t.search(/^CAT\s*=/m), L = new Set((await import('../src/assets.js')).ITEMS.map((x) => x[1].split('#')[0])); for (const [, k] of t.slice(i, t.indexOf('\n]', i)).matchAll(/\('(\w+)', ?'/g)) { n++; if (!L.has(k)) fail(`tools/catalog.py의 ${k}가 src/assets.js에 없음`); } }
/* docs에 새로 넣은 문서가 README 목록에 있는지 */ for (const f of fs.readdirSync(R + 'docs')) if (f.endsWith('.md') && !fs.readFileSync(R + 'tools/readme.mjs', 'utf8').includes(`['${f.slice(0, -3)}'`)) fail(`docs/${f}가 tools/readme.mjs에 없음`);
/* 형식표의 속성이 문서에 있는지. 일부러 안 알리는 것은 여기에 적음. 새 속성을 넣고 둘 다 빠뜨리면 실패 */
const GD = fs.readFileSync(R + 'AI-GUIDE.md', 'utf8'), HID = { TOP: 'check preview edit start', ROOM: 'short label th wz mb', DEV: 's ev pend info cob px pn gh edge es in al lo ex any map tm onv txt', FUR: 'img nm s y H n dr', INFO: 'heat with idle mart', JOB: 'c bat dry cnt', CHECK: 'pos flags', ROW: 's sz tp to', THEME: '' };
for (const [t, L] of Object.entries(SC.keys)) for (const k of L) { n++; if (!new RegExp('(^|[^\\w])' + k + '(`|:)', 'm').test(GD) && !HID[t].split(' ').includes(k)) fail(`${t}의 ${k}가 AI-GUIDE.md에 없음`); }
/* 묶음(season, theme)의 안쪽 항목과 고를 수 있는 값까지 그 자리의 설명에 있는지. 새 꾸밈을 형식표에 더하고 AI에게 안 알리면 실패 */
{ const t = fs.readFileSync(R + 'src/schema.js', 'utf8'), sev = /const SEV = '([^']+)'/.exec(t)[1].split(' '), part = { SEASON: GD.slice(GD.indexOf('### season'), GD.indexOf('#### season.my')), MY: GD.slice(GD.indexOf('#### season.my'), GD.indexOf('`items`의 한 줄')), ITEM: GD.slice(GD.indexOf('`items`의 한 줄'), GD.indexOf('### fx')), FX: GD.slice(GD.indexOf('### fx'), GD.indexOf('## rooms')), PART: GD.slice(GD.indexOf('| 부품 항목'), GD.indexOf('## furniture')), MODEL: GD.slice(GD.indexOf('## models'), GD.indexOf('| 부품 항목')) + GD.slice(GD.indexOf('| 수정본의 항목'), GD.indexOf('## furniture')), THEME: GD.split('\n').find((l) => l.startsWith('| `theme` |')) };
  for (const T of ['SEASON', 'THEME', 'MY', 'ITEM', 'FX', 'PART', 'MODEL']) { const i = t.indexOf(`const ${T} = {`), b = t.slice(i, t.indexOf('};', i)), K = [...b.matchAll(/(?:^|[{,]\s*)(\w+): /g)].map((m) => m[1]), V = [...b.matchAll(/one\(([^)]*)\)/g)].flatMap((m) => [...m[1].matchAll(/'([^']+)'/g)].map((x) => x[1])), M = [...b.matchAll(/\[((?:'\w+',? ?)+)\]\.map/g)].flatMap((m) => [...m[1].matchAll(/'(\w+)'/g)].map((x) => x[1]));
    if (K.length < 2) fail(`${T}를 형식표에서 찾지 못함`); for (const k of [...K, ...V.filter((v) => v !== 'KR'), ...M, ...(T === 'SEASON' ? sev : []), ...(T === 'PART' ? [/SHAPE = \[([^\]]+)/, /FIN = \[([^\]]+)/].flatMap((r) => [...r.exec(t)[1].matchAll(/'(\w+)'/g)].map((m) => m[1])) : []), ...(T === 'ITEM' ? /const DECO = '([^']+)'/.exec(t)[1].split(' ') : [])]) { n++; if (!new RegExp('`\\{?' + k + '[`:]').test(part[T])) fail(`${T}의 ${k}가 AI-GUIDE.md의 그 설명에 없음`); } } }
/* 목록의 가구가 모두 문서의 표에 있는지 (빠지면 python3 tools/gtab.py) */
const { ITEMS } = await import('../src/assets.js'); for (const it of ITEMS) if (!it[7]) { n++; if (!GD.includes(`| ${it[2]} | \`{k: ${it[1].split('#')[0]}`)) fail(`가구 ${it[2]}가 AI-GUIDE.md의 표에 없음`); }
/* 놓을 수 있는 가구는 눌렀을 때 이름이 떠야 함 */
{ const K = fs.readFileSync(R + 'src/engine.js', 'utf8'), i = K.indexOf('const NM = {'), T = K.slice(i, K.indexOf('};', i)); for (const k of new Set(ITEMS.map((x) => x[1].split('#')[0]))) if (!['box', 'part', 'pillar'].includes(k)) { n++; if (!new RegExp(`\\b${k}: `).test(T)) fail(`가구 ${k}의 이름이 engine.js의 NM에 없음`); } }
/* 표의 설정이 형식표를 그대로 통과하는지 */
for (const [, y] of GD.matchAll(/^\| [^|]+ \| `(\{k: [^`]+\})` \|/gm)) { let f; try { f = yaml.load(y); } catch { fail('표를 읽을 수 없음 ' + y); continue; } chk('표 ' + y, { ...base, furniture: [{ x: 1, z: 1, ...f }] }); }
/* 형식표가 받는 기기 종류는 카드의 종류 표(KIND)에도 있어야 함. 한쪽만 더하면 카드가 안 뜸 */
{ const src = (f) => fs.readFileSync(R + f, 'utf8'), D = [.../const DOM = \[([^\]]+)\]/.exec(src('src/schema.js'))[1].matchAll(/'(\w+)'/g)].map((m) => m[1]), K = src('src/engine.js'), i = K.indexOf('const KIND = {'), T = K.slice(i, K.indexOf('\n};', i)); for (const k of D) { n++; if (!new RegExp('\\b' + k + ':').test(T)) fail(`기기 종류 ${k}가 engine.js의 KIND에 없음`); } }
/* AI가 지시로 읽는 글에 주소, 숨은 글자, 보이지 않는 주석이 들어오면 실패 (포크·풀 리퀘스트로 지시를 심는 것을 막음) */
for (const f of ['AI-GUIDE.md', 'example.yaml', 'AGENTS.md', 'CLAUDE.md', 'src/README.md']) { if (!fs.existsSync(R + f)) continue; const t = fs.readFileSync(R + f, 'utf8'); n++;
  if (/https?:\/\/|<!--|\bcurl\b|\bwget\b|[\u200B-\u200F\u202A-\u202E\u2060-\u2069\uFEFF]|[\u{E0000}-\u{E007F}]/iu.test(t)) fail(`${f}: 주소, 주석, 숨은 글자, 내려받기 명령은 넣지 않습니다`); }
/* 사람과 AI가 함께 읽는 문서에는 주소가 있을 수 있으므로 보이지 않는 글자와 주석만 봄 */
for (const f of ['SECURITY.md', ...fs.readdirSync(R + 'docs').filter((f) => f.endsWith('.md')).map((f) => 'docs/' + f)]) { n++; if (/<!--|[\u200B-\u200F\u202A-\u202E\u2060-\u2069\uFEFF]|[\u{E0000}-\u{E007F}]/u.test(fs.readFileSync(R + f, 'utf8'))) fail(`${f}: 주석과 숨은 글자는 넣지 않습니다`); }
console.log(`형식 검사 ${n}개, 실패 ${bad}`); process.exit(bad ? 1 : 0);
