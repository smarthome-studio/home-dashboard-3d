/* 카드 설정을 HA 없이 검사. 카드가 쓰는 형식표(src/schema.js)를 그대로 씀.
   npm run check -- 설정.yaml [--prev 예전설정.yaml] [--states states.json]
   - 설정: 카드 하나(rooms로 시작), 대시보드 전체, .storage/lovelace.* 파일 모두 됨 (YAML·JSON)
   - --prev: 고치기 전 설정. 방·가구·기기가 많이 줄었으면 알림 (편집 화면의 확인과 같은 기준)
   - --states: HA의 GET /api/states 결과. 없는 엔티티와, 이름을 바꾼 도어락·차고문을 알림
   끝나는 값: 0 통과(알림만 있을 수 있음), 1 적용하면 안 됨. 아무것도 보내거나 고치지 않음 */
import fs from 'node:fs'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const R = fileURLToPath(new URL('../', import.meta.url));
vm.runInThisContext(fs.readFileSync(R + 'src/schema.js', 'utf8') + ';globalThis.SC=SC');
const E = fs.readFileSync(R + 'src/engine.js', 'utf8');
const KINDS = new Set([...E.slice(E.indexOf('  furn(f, mesh) {')).matchAll(/case '([a-zA-Z0-9]+)'/g)].map((m) => m[1]).concat('glb'));
const VER = JSON.parse(fs.readFileSync(R + 'package.json', 'utf8')).version, TYPE = 'custom:home-dashboard-3d';

const args = process.argv.slice(2), opt = (k) => { const i = args.indexOf(k); return i < 0 ? null : args.splice(i, 2)[1]; };
const prevF = opt('--prev'), statesF = opt('--states'), file = args[0];
if (!file) { console.log('쓰는 법: npm run check -- 설정.yaml [--prev 예전.yaml] [--states states.json]'); process.exit(1); }
/* 짧은 글이 수억 개로 불어나는 설정(YAML 별칭 폭탄)은 펼치기 전에 세어 보고 멈춤. 편집 화면(src/guide.js)과 같음 */
const size = (o) => { let n = 0; const w = (v, d) => { if (++n > 2e6 || d > 60) { console.log('실패: 설정이 비정상적으로 크거나 깊습니다. 믿을 수 있는 곳에서 받은 것인지 확인하세요'); process.exit(1); } if (v && typeof v === 'object') for (const q of Object.values(v)) w(q, d + 1); }; w(o, 0); return o; };
const read = async (f) => { const t = fs.readFileSync(f === '-' ? 0 : f, 'utf8'); try { return JSON.parse(t); } catch { return size((await import('js-yaml')).load(t)); } };
/* 대시보드 안에서 이 카드만 찾음. 카드 하나를 그대로 줘도 됨 */
const cards = (o, out = []) => { if (Array.isArray(o)) o.forEach((q) => cards(q, out)); else if (o && typeof o === 'object') { if (o.type === TYPE || (Array.isArray(o.rooms) && !o.views && !o.cards)) out.push(o); else Object.values(o).forEach((q) => cards(q, out)); } return out; };
const n = (c, k) => (Array.isArray(c?.[k]) ? c[k].length : 0), same = (a, b) => String(a).replace(/\s/g, '') === String(b).replace(/\s/g, '');

const st0 = (S) => S || {}, size0 = (v) => (v && typeof v === 'object' ? Object.keys(v).length : v == null ? 0 : 1);
const L = cards(await read(file)), P = prevF ? cards(await read(prevF)) : [];
const S = statesF ? Object.fromEntries((await read(statesF)).map((s) => [s.entity_id, s])) : null;
if (!L.length) { console.log(`실패: ${TYPE} 카드가 없습니다`); process.exit(1); }
let bad = 0; if (L.length < P.length) { bad++; console.log(`실패: 이 카드가 ${P.length}개에서 ${L.length}개로 줄었습니다. 사용자에게 확인하세요`); } console.log(`home-dashboard-3d ${VER} 형식으로 검사, 카드 ${L.length}개`);
L.forEach((c, i) => {
  const er = [], wa = [], r = SC.norm(structuredClone(c)); er.push(...r.er); wa.push(...r.wa);
  if (c.type !== TYPE) er.push(`type이 ${TYPE}가 아닙니다`);
  const o = r.c || {};
  for (const f of o.furniture || []) if (!f.o && !KINDS.has(f.k)) wa.push(`모르는 가구 ${f.k}: 카드에서 아무것도 그려지지 않습니다. AI-GUIDE.md의 표에 있는 것을 쓰세요`);
  if (P[i]) for (const [k, t] of [['rooms', '방'], ['walls', '벽'], ['windows', '창문'], ['furniture', '가구'], ['devices', '기기']]) if (!(k === 'walls' && o.plan?.auto) && n(o, k) < n(P[i], k) * (k === 'devices' ? 1 : 0.75)) er.push(`${t} ${n(P[i], k)}개 → ${n(o, k)}개로 줄었습니다. 일부만 쓴 것이 아닌지 사용자에게 확인하세요`);
  if (!P[i] && o.info?.idle?.n) wa.push(`대기 화면이 ${o.info.idle.n}에 알림을 보냅니다. 사용자의 기기가 맞는지 보세요`);
  if (P[i]) {
    for (const [k, t] of [['rooms', '방'], ['walls', '벽'], ['windows', '창문'], ['furniture', '가구']]) if (!(k === 'walls' && o.plan?.auto) && n(o, k) < n(P[i], k) && n(o, k) >= n(P[i], k) * 0.75) wa.push(`${t} ${n(P[i], k)}개 → ${n(o, k)}개로 줄었습니다. 부탁받은 것이 맞는지 보세요`);
    /* 통째로 빠진 것. 값을 바꾼 것은 말하지 않음 */ const p = SC.norm(structuredClone(P[i])).c || {}, miss = [...Object.keys(p).filter((k) => o[k] == null), ...Object.keys(p.info || {}).filter((k) => o.info && (o.info[k] == null || (size0(p.info[k]) && !size0(o.info[k])))).map((k) => 'info.' + k)]; if (miss.length) er.push(`예전 설정에 있던 ${miss.join(', ')}가 없습니다. 일부만 쓴 것이 아닌지 사용자에게 확인하세요`);
    /* 편집 화면의 붙여넣기와 같은 판단(schema.js) */ const A = SC.asks(p, o, st0(S));
    if (A.app) er.push('대기 화면이 알림을 보낼 앱(info.idle.n)이 새로 들어 있습니다. 사용자에게 확인하세요'); else if (A.idle) wa.push('대기 화면의 밝기 설정(info.idle)이 바뀝니다. 부탁받은 것이 맞는지 보세요');
    if (A.tap) wa.push('짧게 눌러도 기기가 바로 켜지고 꺼지게 됩니다(tap: toggle). 사용자가 바란 것인지 확인하세요');
    for (const v of A.named) wa.push(`${v.e}의 이름 "${v.n}"이 HA의 "${S[v.e].attributes?.friendly_name || v.e}"과 다릅니다. 부탁받은 것이 맞는지 보세요`);
    for (const k of Object.keys(p.info || {})) if (o.info?.[k] != null && size0(o.info[k]) && SC.shrunk(p.info[k], o.info[k])) wa.push(`info.${k}의 내용이 줄었습니다. 부탁받은 것이 맞는지 보세요`);
  }
  { const pc = new Set((P[i]?.devices || []).filter((v) => v.confirm).map((v) => v.e)); for (const e of pc) if (!(o.devices || []).some((q) => q.e === e) && n(o, 'devices') >= n(P[i], 'devices')) er.push(`끌 때 한 번 더 확인하던 ${e}가 빠졌습니다. 사용자에게 확인하세요`); for (const v of o.devices || []) if (pc.has(v.e) && !(o.devices || []).some((q) => q.e === v.e && q.confirm)) er.push(`${v.e}의 confirm(끌 때 한 번 더 확인)이 풀렸습니다. 사용자에게 확인하세요`); }
  if (S) {
    const ids = new Set(); JSON.stringify(o, (k, v) => { if (typeof v === 'string' && /^[a-z_]+\.[a-z0-9_]+$/.test(v) && k !== 'k') ids.add(v); return v; });
    const no = [...ids].filter((e) => !S[e]); if (no.length) wa.push(`HA에 없는 엔티티 ${no.length}개: ${no.slice(0, 8).join(', ')}`);
    for (const v of o.devices || []) { const s = S[v.e], nm = s?.attributes?.friendly_name || v.e; if (!s && SC.risky(v.e) && !(P[i]?.devices || []).some((q) => q?.e === v.e && q.n === v.n)) er.push(`도어락 ${v.e}이 HA에 없습니다. 맞는 기기인지 사용자에게 확인하세요`); if (s && SC.risky(v.e, s) && v.n != null && !same(v.n, nm)) er.push(`문을 여는 기기 ${v.e}의 이름 "${v.n}"이 HA의 "${nm}"과 다릅니다. 사용자에게 확인하세요`); }
  }
  console.log(`\n카드 ${i + 1}: 방 ${n(o, 'rooms')}, 벽 ${n(o, 'walls')}, 창문 ${n(o, 'windows')}, 가구 ${n(o, 'furniture')}, 기기 ${n(o, 'devices')}`);
  for (const x of er) console.log('  실패 ' + x); for (const x of wa) console.log('  알림 ' + x); if (!er.length && !wa.length) console.log('  문제 없음'); bad += er.length;
});
process.exit(bad ? 1 : 0);
