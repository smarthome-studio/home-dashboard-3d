/* home-dashboard-3d 편집 화면. 카드를 편집할 때만 불러옵니다. MIT */
/* 벽 계산. 좌표는 미터, 상자는 모두 [x0, z0, x1, z1] */
const OUT = 0.2, INN = 0.1, EPS = 0.012;
const r3 = (v) => Math.round(v * 1000) / 1000;
const uniq = (a) => { const s = [...a].sort((p, q) => p - q), o = []; for (const v of s) if (!o.length || v - o[o.length - 1] > EPS) o.push(v); return o; };
const mid = (a, i) => (a[i] + a[i + 1]) / 2;
const has = (b, x, z) => x > b[0] && x < b[2] && z > b[1] && z < b[3];
/* 방 사각형 → 벽 상자. 바깥벽은 방 밖으로 20cm, 방 사이 벽은 경계 가운데 10cm. 같은 group이면 벽을 세우지 않음 */
function roomWalls(rooms) {
  const R = rooms.flatMap((r) => (r.rects || []).map((q) => [q, r.group || r.id])); if (!R.length) return [];
  const xs = uniq(R.flatMap(([q]) => [q[0], q[2]])), zs = uniq(R.flatMap(([q]) => [q[1], q[3]])), nx = xs.length - 1, nz = zs.length - 1;
  const C = Array.from({ length: nx }, (_, i) => Array.from({ length: nz }, (_, j) => R.find(([q]) => has(q, mid(xs, i), mid(zs, j)))?.[1] ?? null));
  const at = (i, j) => (i < 0 || j < 0 || i >= nx || j >= nz ? null : C[i][j]), B = [], S = new Set();
  /* 방 사이에 남은 좁은 틈(35cm 이하)은 통째로 벽으로 채움 */
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) if (at(i, j) === null) {
    let a = i, b = i; while (a > 0 && at(a - 1, j) === null) a--; while (b < nx - 1 && at(b + 1, j) === null) b++; if (at(a - 1, j) !== null && at(b + 1, j) !== null && xs[b + 1] - xs[a] <= 0.35) { S.add(i + ',' + j); continue; }
    a = b = j; while (a > 0 && at(i, a - 1) === null) a--; while (b < nz - 1 && at(i, b + 1) === null) b++; if (at(i, a - 1) !== null && at(i, b + 1) !== null && zs[b + 1] - zs[a] <= 0.35) S.add(i + ',' + j);
  }
  const sol = (i, j) => S.has(i + ',' + j); for (const k of S) { const [i, j] = k.split(',').map(Number); B.push([xs[i], zs[j], xs[i + 1], zs[j + 1]]); }
  const V = {}, H = {}, put = (M, k, a, b) => { const o = (M[k] ||= [a, b]); o[0] = Math.min(o[0], a); o[1] = Math.max(o[1], b); };
  const span = (l, r, c) => (l !== null && r !== null ? [c - INN / 2, c + INN / 2] : l === null ? [c - OUT, c] : [c, c + OUT]);
  for (let i = 0; i <= nx; i++) for (let j = 0; j < nz; j++) { const l = at(i - 1, j), r = at(i, j); const q = sol(i - 1, j), w = sol(i, j); if (l === r && q === w || q && (w || r !== null) || w && l !== null) continue; const [a, b] = q ? [xs[i], xs[i] + OUT] : w ? [xs[i] - OUT, xs[i]] : span(l, r, xs[i]); B.push([a, zs[j], b, zs[j + 1]]); put(V, i + ',' + j, a, b); put(V, i + ',' + (j + 1), a, b); }
  for (let j = 0; j <= nz; j++) for (let i = 0; i < nx; i++) { const l = at(i, j - 1), r = at(i, j); const q = sol(i, j - 1), w = sol(i, j); if (l === r && q === w || q && (w || r !== null) || w && l !== null) continue; const [a, b] = q ? [zs[j], zs[j] + OUT] : w ? [zs[j] - OUT, zs[j]] : span(l, r, zs[j]); B.push([xs[i], a, xs[i + 1], b]); put(H, i + ',' + j, a, b); put(H, i + 1 + ',' + j, a, b); }
  for (const k in V) if (H[k]) B.push([V[k][0], H[k][0], V[k][1], H[k][1]]);
  return B;
}
/* 상자들의 합에서 구멍을 뺀 뒤 겹치지 않는 상자로 다시 나눔. 가로로 길게, 위아래로 같은 폭이면 이어 붙임 */
function carve(solid, holes = []) {
  if (!solid.length) return [];
  const all = [...solid, ...holes], xs = uniq(all.flatMap((b) => [b[0], b[2]])), zs = uniq(all.flatMap((b) => [b[1], b[3]])), nz = zs.length - 1, nx = xs.length - 1;
  const on = Array.from({ length: nz }, (_, j) => Array.from({ length: nx }, (_, i) => { const x = mid(xs, i), z = mid(zs, j); return solid.some((b) => has(b, x, z)) && !holes.some((b) => has(b, x, z)); })), out = [];
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) if (on[j][i]) {
    let a = i; while (a < nx && on[j][a]) a++; let b = j; while (b < nz && on[b][i]) b++;
    /* 가로로 먼저 늘린 것과 세로로 먼저 늘린 것 가운데 긴 쪽 */
    const full = (x0, x1, z0, z1) => { for (let q = z0; q < z1; q++) for (let p = x0; p < x1; p++) if (!on[q][p]) return false; return true; };
    let hz = j + 1; while (hz < nz && full(i, a, hz, hz + 1)) hz++; let vx = i + 1; while (vx < nx && full(vx, vx + 1, j, b)) vx++;
    const [X, Z] = xs[a] - xs[i] >= zs[b] - zs[j] ? [a, hz] : [vx, b]; for (let q = j; q < Z; q++) for (let p = i; p < X; p++) on[q][p] = false; out.push([xs[i], zs[j], xs[X], zs[Z]].map(r3));
  }
  return out.filter((b) => b[2] - b[0] > 0.011 && b[3] - b[1] > 0.011);
}
/* 문·창문 자리 o를 가장 가까운 벽에 맞춤. ver=세로 벽(z 방향). 벽이 없으면 null */
function fit(solid, o, ver = o[3] - o[1] > o[2] - o[0], tol = 0.35) {
  const [a, b, c0] = ver ? [o[1], o[3], (o[0] + o[2]) / 2] : [o[0], o[2], (o[1] + o[3]) / 2], iv = [];
  const cut = (t) => { const L = solid.filter((q) => (ver ? t > q[1] && t < q[3] : t > q[0] && t < q[2])).map((q) => (ver ? [q[0], q[2]] : [q[1], q[3]])).sort((p, q) => p[0] - q[0]), m = []; for (const q of L) { const e = m[m.length - 1]; if (e && q[0] <= e[1] + EPS) e[1] = Math.max(e[1], q[1]); else m.push([...q]); } return m; };
  for (const [p, q] of cut((a + b) / 2)) { if (q - p > 0.45) continue; const d = Math.max(p - c0, c0 - q, 0); iv.push([d, Math.abs((p + q) / 2 - c0), p, q]); }
  iv.sort((p, q) => p[0] - q[0] || p[1] - q[1]); const e = iv[0]; if (!e || e[0] > tol) return null;
  return (ver ? [e[2], a, e[3], b] : [a, e[2], b, e[3]]).map(r3);
}
/* 문을 놓을 수 있는 벽의 한 줄 전체 길이 [시작, 끝]. 다른 벽과 만나는 곳은 넘지 않음 */
function run(solid, o, ver) {
  const c = ver ? (o[0] + o[2]) / 2 : (o[1] + o[3]) / 2, t = ver ? (o[1] + o[3]) / 2 : (o[0] + o[2]) / 2, w = ver ? o[2] - o[0] : o[3] - o[1], ok = (v) => { const f = fit(solid, ver ? [c - 0.01, v - 0.02, c + 0.01, v + 0.02] : [v - 0.02, c - 0.01, v + 0.02, c + 0.01], ver, 0.02); return f && Math.min(ver ? f[2] : f[3], c + w / 2) - Math.max(ver ? f[0] : f[1], c - w / 2) > w * 0.5; };
  let a = t, b = t; while (ok(a - 0.05) && t - a < 30) a -= 0.05; while (ok(b + 0.05) && b - t < 30) b += 0.05; return [r3(a), r3(b)];
}
const h$ = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
const esc = (x) => String(x ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const clone = (x) => JSON.parse(JSON.stringify(x));
const dom = (e) => e.split('.')[0];
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
/* 방 종류: [이름, 아이콘, 바닥, 작은 방] */
const ROOMS = [['거실', 'mdi:sofa'], ['주방', 'mdi:silverware-fork-knife'], ['안방', 'mdi:bed-king'], ['침실', 'mdi:bed'], ['작은방', 'mdi:desk'], ['욕실', 'mdi:shower', 'btile', 1], ['현관', 'mdi:door', 'gtile', 1], ['복도', 'mdi:arrow-left-right'], ['드레스룸', 'mdi:hanger', '', 1], ['발코니', 'mdi:balcony', 'tile', 1], ['세탁실', 'mdi:washing-machine', 'tile', 1], ['다용도실', 'mdi:package-variant', 'tile', 1]];
const FLOORS = [['', '기본'], ['wood', '마루'], ['editone', '밝은 석재'], ['tile', '타일'], ['gtile', '회색 타일'], ['btile', '욕실 타일']];
const OPENS = { door: ['문', 0.85], win: ['창문', 1.5], big: ['베란다 창', 2.4], pass: ['뚫린 통로', 1.2] };
const FACE = [[180, '남'], [225, '남서'], [270, '서'], [315, '북서'], [0, '북'], [45, '북동'], [90, '동'], [135, '남동']];
/* 가구 목록은 따로 있는 파일에서 불러옴. [분류, 종류, 이름, 기본 설정, 크기 [x0,y0,z0,x1,y1,z1], 설정으로 바뀌는 치수, 색] */
let AS = null; const BYK = new Map();
const loadAs = () => (loadAs.p ||= own('assets').then((m) => { AS = m; for (const it of m.ITEMS) { const k = it[1].split('#')[0]; if (!BYK.has(k)) BYK.set(k, it); } }).catch((e) => { loadAs.p = null; console.warn('home-dashboard-3d assets', e); }));
const VQ = new URL(import.meta.url).search, own = (n) => import(new URL(`./home-dashboard-3d-${n}.js${VQ}`, import.meta.url).href);
const PV = { w: 0, d: 2, h: 1, H: 1 };
const GI = ['3D 파일', 'glb', '내 3D 파일', {}, null, '', []];
/* 가구가 실제로 차지하는 자리. 치수를 설정(w·d·h)으로 받는 종류는 그 비율로, 아니면 sc 배율로 계산 */
const foot = (f) => {
  if (f.k === 'glb') { const [w, h, d] = f.dm || [0.5, 0.5, 0.5]; return { x0: -w / 2, x1: w / 2, z0: -d / 2, z1: d / 2, y: f.gy || 0, H: h, it: GI }; } const it = BYK.get(f.k), sc = f.sc || [1, 1, 1]; if (!it) { const w = f.w ?? 0.3, d = f.d ?? 0.3; return { x0: -w / 2, x1: w / 2, z0: -d / 2, z1: d / 2, y: (f.y || 0) + (f.gy || 0), H: f.h ?? f.H ?? 0.5, it: null }; }
  const [,, , df, b, nat] = it, k = [1, 1, 1]; for (const q of ['w', 'd', 'h', 'H']) if (nat.includes(q) && f[q] != null) k[PV[q]] = f[q] / (df[q] ?? b[PV[q] + 3] - b[PV[q]]); const X = k[0] * (sc[0] || 1), Y = k[1] * (sc[1] || 1) * (f.sy || 1), Z = k[2] * (sc[2] || 1), b1 = b[1] - (df.gy || 0);
  return { x0: b[0] * X, x1: b[3] * X, z0: b[2] * Z, z1: b[5] * Z, y: (f.y != null && df.y != null ? b1 - df.y : b1 * Y) + (f.y != null && df.y != null ? f.y : 0) + (f.gy || 0), H: (b[4] - b[1]) * Y, it };
};
/* 실제 크기를 정함. ax: 0 폭, 1 높이, 2 깊이 */
const setDim = (f, ax, v) => { const F = foot(f), cur = [F.x1 - F.x0, F.H, F.z1 - F.z0][ax]; if (!(cur > 0)) return; if (f.k === 'glb') { f.dm = f.free ? Object.assign([...f.dm], { [ax]: r3(v) }) : f.dm.map((n) => r3((n * v) / cur)); return; } const q = F.it ? ['w', 'd', 'h', 'H'].find((n) => PV[n] === ax && F.it[5].includes(n)) : ['w', f.H != null ? 'H' : 'h', 'd'][ax], m = v / cur; if (q) f[q] = r3((f[q] ?? F.it?.[3][q] ?? cur) * m); else { f.sc ||= [1, 1, 1]; f.sc[ax] = r3((f.sc[ax] || 1) * m); if (f.sc.every((n) => Math.abs(n - 1) < 0.004)) delete f.sc; } };
const setY = (f, v) => { const dl = r3(v - foot(f).y); if (f.y != null && foot(f).it?.[3].y != null) f.y = r3(f.y + dl); else { f.gy = r3((f.gy || 0) + dl); if (!f.gy) delete f.gy; } };
/* 벽에 붙이지 않는 것 */
const FREE = /^(table|table2|tabler|coffee|chair2|chairp|ofchair|stool|cube|barst|poang|shag|rug|mat2|mat3|fan|stfan|ficus|plant|lamp|stlamp|box|pillar|part|ramp|ceill|pend1|smoke|drain|leak|tread|cattw|himpel|erv|ext2|pstand|deskl|moni|vase3|cam|glb)$/;
const KINDS = { light: ['조명', 'mdi:ceiling-light', 2.27], climate: ['냉난방', 'mdi:thermostat', 1.2], fan: ['팬·환기', 'mdi:fan', 2.1], cover: ['커튼', 'mdi:curtains', 1.8], switch: ['스위치·플러그', 'mdi:power-socket-eu', 0.9], media_player: ['TV·스피커', 'mdi:television', 1.2], vacuum: ['청소기', 'mdi:robot-vacuum', 0.1], humidifier: ['가습·제습', 'mdi:air-humidifier', 0.6] };
const KO = Object.keys(KINDS);
const TABS = [['plan', '도면', 'mdi:floor-plan'], ['room', '방', 'mdi:vector-square'], ['open', '문·창문', 'mdi:door'], ['dev', '기기', 'mdi:lightbulb-outline'], ['fur', '가구', 'mdi:sofa-outline']];

/* 도면 사진은 이 브라우저(IndexedDB)에만 둠. 대시보드 설정에는 넣지 않음 */
const idb = (mode, fn) => new Promise((ok) => { try { const q = indexedDB.open('home3d-editor', 1); q.onupgradeneeded = () => q.result.createObjectStore('p'); q.onerror = () => ok(null); q.onsuccess = () => { try { const t = q.result.transaction('p', mode), r = fn(t.objectStore('p')); t.oncomplete = () => { ok(r.result ?? null); q.result.close(); }; t.onerror = t.onabort = () => { ok(null); q.result.close(); }; } catch { ok(null); } }; } catch { ok(null); } });

const CSS = `
:host{display:block;--pc:var(--primary-color,#03a9f4);--tx:var(--primary-text-color,#e3e6ee);--t2:var(--secondary-text-color,#9aa3b5);--bg:var(--card-background-color,#1c1f26);--b2:var(--secondary-background-color,#14161b);--ln:var(--divider-color,#3a3f4a);--er:var(--error-color,#db4437);color:var(--tx);font:400 14px/1.5 var(--ha-font-family-body,system-ui,sans-serif)}
*{box-sizing:border-box}[hidden]{display:none!important}
button,input,select{font:inherit;color:inherit}
button{cursor:pointer;min-height:40px;padding:0 14px;border:1px solid var(--ln);border-radius:8px;background:none;display:inline-flex;align-items:center;justify-content:center;gap:6px;white-space:nowrap}
button:hover{background:color-mix(in srgb,var(--tx) 8%,transparent)}button:disabled{opacity:.4;cursor:default}
button.p{background:var(--pc);border-color:var(--pc);color:var(--text-primary-color,#fff);font-weight:500}button.d{color:var(--er)}button.on{border-color:var(--pc);background:color-mix(in srgb,var(--pc) 18%,transparent)}
:is(button,input,select,summary):focus-visible{outline:2px solid var(--pc);outline-offset:1px}
input:not([type=checkbox]):not([type=range]):not([type=color]),select,textarea{width:100%;min-height:40px;padding:0 10px;border:1px solid var(--ln);border-radius:8px;background:var(--b2)}details.ai{border:1px solid var(--pc);border-radius:8px;padding:0 12px}details.ai>summary{min-height:44px;display:flex;align-items:center;justify-content:space-between;cursor:pointer;font-weight:600}details.ai>summary::after{content:'▾';opacity:.7}details.ai[open]>summary::after{content:'▴'}details.ai[open]{padding-bottom:12px}textarea::placeholder{font-family:inherit}textarea{padding:8px 10px;resize:vertical;font-family:ui-monospace,monospace;font-size:12px}p.er{color:var(--er)!important}select option{background:var(--bg);color:var(--tx)}
input[type=range]{width:100%;accent-color:var(--pc)}input[type=checkbox]{width:20px;height:20px;accent-color:var(--pc);flex:none}input[type=color]{width:56px;height:40px;padding:2px;border:1px solid var(--ln);border-radius:8px;background:var(--b2)}
.as{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));gap:6px}.as button{flex-direction:column;gap:4px;padding:4px 4px 6px;min-height:0;height:auto;font-size:12px;line-height:1.25;white-space:normal;justify-content:flex-start}.as i{width:100%;aspect-ratio:1;border-radius:5px;background-repeat:no-repeat}.cl{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.cl button{min-height:36px}summary{cursor:pointer;min-height:36px;display:flex;align-items:center}details>*+*{margin-top:12px}
.sm{display:grid;gap:14px}.sm p{margin:0;color:var(--t2)}.sm button.p{min-height:48px}
dialog{position:fixed;inset:0;width:100vw;height:100vh;height:100dvh;max-width:none;max-height:none;margin:0;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left);border:0;background:var(--b2);color:var(--tx);overflow:hidden}
dialog[open]{display:grid;grid-template:auto auto minmax(0,1fr)/minmax(0,1fr) 340px}
.tp{grid-column:1/-1;display:flex;align-items:center;gap:8px;padding:8px 12px;background:var(--bg);border-bottom:1px solid var(--ln)}.tp h2{margin:0;font-size:17px;font-weight:500;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.ic{width:40px;padding:0}
.tb{grid-column:1/-1;display:flex;gap:4px;padding:0 8px;background:var(--bg);border-bottom:1px solid var(--ln);overflow-x:auto}.tb button{border:0;border-radius:0;min-height:46px;border-bottom:2px solid transparent;color:var(--t2)}.tb button.on{background:none;border-color:var(--pc);color:var(--tx)}.tb i{font-style:normal;font-size:12px;color:var(--t2)}
.mp{position:relative;min-width:0;min-height:0;overflow:hidden;touch-action:none;background:var(--b2)}.mp>svg{position:absolute;inset:0;width:100%;height:100%;user-select:none;-webkit-user-select:none}.mp.dr{cursor:crosshair}
.hint{position:absolute;left:12px;right:12px;top:12px;display:flex;justify-content:center;pointer-events:none}.hint span{padding:8px 14px;border-radius:8px;background:var(--bg);border:1px solid var(--ln);box-shadow:0 2px 8px #0004;text-align:center}
.zm{position:absolute;right:12px;bottom:12px;display:flex;gap:6px}.zm button{background:var(--bg);width:44px;height:44px;padding:0;font-size:20px}
.sd{overflow-y:auto;background:var(--bg);border-left:1px solid var(--ln);padding:14px;display:flex;flex-direction:column;gap:14px}.sd h3{margin:0;font-size:15px;font-weight:500}.sd p{margin:0;color:var(--t2)}.sd p.er{color:var(--er)}
.f{display:grid;gap:5px}.f>label,.f>b{font-weight:400;color:var(--t2);font-size:13px}.rw{display:flex;gap:8px;align-items:end}.rw>*{flex:1;min-width:0}.rw>.n{flex:none}.wr{display:flex;flex-wrap:wrap;gap:6px}.wr button{min-height:36px;padding:0 11px}
.ck{display:flex;gap:10px;align-items:center;min-height:36px;cursor:pointer}
.ls{display:flex;flex-direction:column}.ls button{justify-content:flex-start;border:0;border-bottom:1px solid var(--ln);border-radius:0;min-height:48px;padding:4px 6px;text-align:left}.ls button>span{min-width:0;overflow:hidden;text-overflow:ellipsis;display:block}.ls small{display:block;color:var(--t2);font-size:12px;overflow:hidden;text-overflow:ellipsis}.ls .ck1{margin-left:auto;color:var(--pc);flex:none}
hr{width:100%;border:0;border-top:1px solid var(--ln);margin:0}
.v3{position:absolute;inset:0;background:var(--b2);z-index:3;overflow:hidden}.v3>*{display:block}.v3 .no{position:absolute;left:50%;bottom:14px;transform:translateX(-50%);z-index:9;padding:7px 14px;border-radius:8px;background:var(--bg);border:1px solid var(--ln);white-space:nowrap;pointer-events:none}
@media(max-width:760px){dialog[open]{grid-template:auto auto minmax(0,1fr) minmax(0,42%)/minmax(0,1fr)}.sd{border-left:0;border-top:1px solid var(--ln)}.tp h2{font-size:15px}.tb button{flex:1;padding:0 8px;flex-direction:column;gap:0;min-height:52px;font-size:12px}.tp .lb{display:none}}
`;

class Home3dEditor extends HTMLElement {
  setConfig(c) { if (this.dg?.open || (this.c && this.isConnected && JSON.stringify(c) === JSON.stringify(this.c))) return; this.c = clone(c); this.c.rooms ||= []; if (this.isConnected) this.small(); }
  set hass(h) { this.hs = h; if (this.v3) this.v3.hass = this.safe(); }
  get hass() { return this.hs; }
  connectedCallback() { if (!this.shadowRoot) { this.attachShadow({ mode: 'open' }); this.shadowRoot.append(h$('style', '', CSS)); this.box = h$('div', 'sm'); this.shadowRoot.append(this.box); } if (this.c) this.small(); }
  disconnectedCallback() { this.shut(); }
  btn(t, cl, fn, ic) { const b = h$('button', cl); b.type = 'button'; if (ic) { const i = document.createElement('ha-icon'); i.setAttribute('icon', ic); b.append(i); } if (t) b.append(ic ? h$('span', 'lb', t) : t); if (ic && !t.length) b.setAttribute('aria-label', cl); b.addEventListener('click', fn); return b; }

  /* ── HA 편집 창 안의 작은 화면 ── */
  small() {
    const c = this.c, n = c.rooms.length, F = (c.furniture || []).filter((f) => !f.o).length;
    loadAs(); const s = n ? `방 ${n}개, 기기 ${(c.devices || []).length}개, 가구 ${F}개` : '아직 그린 집이 없습니다. 도면 사진이 있으면 깔고 따라 그리고, 없으면 방을 네모로 그리면 됩니다.';
    const we = Object.keys(this.hs?.states || {}).filter((e) => e.startsWith('weather.'));
    this.box.replaceChildren(h$('p', '', s), this.btn(n ? '집 고치기' : '집 그리기', 'p', () => this.open()), ...(n ? [] : [this.btn('예시 집으로 시작하기', '', async () => { try { const m = await own('guide'), o = m.parse(m.EXAMPLE); delete o.info; for (const r of o.rooms) delete r.temp; const w = Object.keys(this.hs?.states || {}).find((e) => e.startsWith('weather.')); this.c = { ...o, devices: [], type: c.type || o.type, furniture: o.furniture.map((f) => { if (f.e) delete f.e; return f; }) }; w ? (this.c.weather = w) : delete this.c.weather; this.fire(); this.small(); } catch (e) { alert('불러오지 못했습니다: ' + e.message); } })]), this.fSel('날씨', [['', '사용 안 함'], ...we.map((e) => [e, this.nm(e)])], c.weather || '', (v) => { v ? (c.weather = v) : delete c.weather; this.fire(); }), this.fSel('도면 아래쪽이 향하는 방향 (햇빛에 쓰임)', FACE.map(([v, t]) => [String(v), t]), String(c.face ?? 180), (v) => { c.face = +v; this.fire(); }), this.fSel('기본 바닥', FLOORS.slice(1), c.floor || 'wood', (v) => { c.floor = v; this.fire(); })); this.box.insertBefore(this.ai(), this.box.querySelector('label'));
  }
  /* ── AI로 만들기: 지시서 + 이 집의 기기 목록 + 지금 설정을 한 파일로 ── */
  ai() {
    const D = h$('details', 'ai'), say = h$('p'), S = (t, er) => { say.textContent = t; say.className = er ? 'er' : ''; }; say.setAttribute('role', 'status'); D.open = this.aO; D.ontoggle = () => { this.aO = D.open; };
    const G = async (fn) => { this.aM = ''; S('준비하고 있습니다'); try { S((await fn(await own('guide'))) || ''); } catch (e) { S(e.message, true); } }, ta = h$('textarea'); ta.rows = 6; ta.placeholder = 'AI가 준 설정을 여기에 붙여 넣으세요'; ta.setAttribute('aria-label', 'AI가 준 설정'); ta.spellcheck = false;
    const ck = this.fChk('기기 목록과 지금 설정도 함께 담기', this.aI ?? true, (v) => { this.aI = v; });
    D.append(h$('summary', '', 'AI로 만들기 (도면과 사진으로)'), h$('p', '', '도면과 방 사진을 AI에게 함께 주면 훨씬 비슷하게 나옵니다. 아래 자료를 받아 사진과 같이 주고, 답을 붙여 넣으세요.'), h$('p', '', '사진은 방마다 문에서 한 장, 반대쪽 모서리에서 한 장이면 좋습니다. 자로 잰 길이를 몇 개 알려 주면 더 정확합니다.'), ck, h$('p', '', '자료에는 기기 이름과 방 이름이 들어 있습니다. 알리고 싶지 않은 이름은 지우고 주세요.'),
      this.row(this.btn('자료 받기', '', () => G((m) => { const b = URL.createObjectURL(new Blob([this.pack(m)], { type: 'text/markdown;charset=utf-8' })), l = h$('a'); l.href = b; l.download = '3d-home-guide-for-ai.md'; this.shadowRoot.append(l); l.click(); l.remove(); setTimeout(() => URL.revokeObjectURL(b), 60000); return '내려받았습니다. 파일이 안 보이면 "복사"를 쓰세요'; })), this.btn('자료 복사', '', () => G(async (m) => { const t = this.pack(m); if (!(await this.copy(t))) throw new Error('복사하지 못했습니다. "자료 받기"를 쓰세요'); return `복사했습니다 (${Math.round(t.length / 1000)}천 자). AI 대화창에 붙여 넣으세요`; }))), h$('hr'), ta,
      this.btn('붙여 넣은 설정 확인하고 적용', '', () => G(async (m) => { if (!AS) await loadAs(); let o; try { o = m.parse(ta.value); } catch (e) { throw new Error('형식이 맞지 않습니다: ' + String(e.reason || e.message).slice(0, 120) + (e.mark ? ` (${e.mark.line + 1}번째 줄)` : '')); } const r = this.vet(o); if (r.er.length) throw new Error(r.er.slice(0, 5).join(' / ')); if (this.c.rooms.length && !confirm('지금 집을 붙여 넣은 설정으로 바꿀까요?')) return '그대로 두었습니다'; const t = this.c.type; this.c = { ...o, type: t || o.type }; this.fire(); const w = r.wa.length ? ` 확인할 것: ${r.wa.slice(0, 4).join(' / ')}${r.wa.length > 4 ? ` 외 ${r.wa.length - 4}개` : ''}` : ''; this.aM = '적용했습니다. 오른쪽 그림을 보고 "저장"을 누르세요.' + w; this.small(); return this.aM; })), say); if (this.aM) S(this.aM); return D;
  }
  pack(m) {
    let t = m.GUIDE + '\n\n---\n\n# 예시 집 설정\n\n```yaml\n' + m.EXAMPLE + '\n```\n'; if (this.aI ?? true) { const R = this.hs?.entities || {}, L = Object.keys(this.hs?.states || {}).filter((e) => (KINDS[dom(e)] || (dom(e) === 'sensor' && /^(temperature|humidity|pm25)$/.test(this.hs.states[e].attributes.device_class)) || dom(e) === 'weather') && !R[e]?.hidden && !R[e]?.entity_category).sort((a, b) => (this.area(a) || '힣').localeCompare(this.area(b) || '힣') || a.localeCompare(b)); t += '\n# 이 집의 기기 목록\n\n엔티티 | 이름 | HA에 적힌 방\n' + L.map((e) => `${e} | ${this.nm(e)} | ${this.area(e)}`).join('\n') + '\n'; if (this.c.rooms.length) t += '\n# 지금 설정\n\n이 설정을 바탕으로, 부탁받은 부분만 고쳐서 전체를 돌려주세요.\n\n```json\n' + JSON.stringify(this.c) + '\n```\n'; } return t;
  }
  async copy(t) { try { if (navigator.clipboard && isSecureContext) { await navigator.clipboard.writeText(t); return true; } } catch { /* 아래 방법으로 */ } const a = h$('textarea'); a.value = t; a.style.cssText = 'position:fixed;opacity:0;top:0'; this.shadowRoot.append(a); a.focus(); a.select(); let ok = false; try { ok = document.execCommand('copy'); } catch { ok = false; } a.remove(); return ok; }
  /* 붙여 넣은 설정 검사. er=적용하면 안 됨, wa=알려만 줌 */
  vet(c) {
    const er = [], wa = [], N = (a, n) => Array.isArray(a) && a.length >= n && a.slice(0, n).every((v) => Number.isFinite(v)), arr = (k) => { if (c[k] == null) return []; if (!Array.isArray(c[k])) { er.push(`${k}가 목록이 아닙니다`); return []; } return c[k]; };
    if (!c || typeof c !== 'object' || Array.isArray(c)) return { er: ['설정이 아닙니다. AI가 준 코드 부분만 붙여 넣으세요'], wa }; if (Array.isArray(c.cards) || Array.isArray(c.views)) return { er: ['대시보드 전체입니다. rooms로 시작하는 카드 설정만 넣으세요'], wa };
    const drop = (o, k, ok, at) => { if (o && typeof o === 'object' && o[k] != null && !ok(o[k])) { delete o[k]; wa.push(`${at} ${k} 값이 틀려 뺐습니다`); } }, ob = (v) => typeof v === 'object' && !Array.isArray(v), st = (v) => typeof v === 'string', nu = (v) => Number.isFinite(v), n3 = (v) => N(v, 3) && v.slice(0, 3).every((x) => x > 0), sv = (v) => ob(v) && Object.values(v).every(st); for (const k of ['info', 'plan']) drop(c, k, ob, '집의'); for (const k of ['weather', 'floor', 'wall', 'outer']) drop(c, k, st, '집의'); for (const k of ['height', 'face']) drop(c, k, nu, '집의'); if (c.plan) drop(c.plan, 'pass', (v) => Array.isArray(v) && v.every((q) => N(q, 4)), 'plan의'); if (c.plan) drop(c.plan, 'base', (v) => Array.isArray(v) && v.every((q) => N(q, 4)), 'plan의');
    for (const r of [].concat(c.rooms || [])) for (const k of ['icon', 'color', 'wall', 'floor']) drop(r, k, st, `방 ${r?.name}의`); for (const f of [].concat(c.furniture || [])) { if (!f || typeof f !== 'object') continue; f.k = f.k && String(f.k); for (const k of ['sc', 'dm']) drop(f, k, n3, `가구 ${f.k}의`); drop(f, 'tn', sv, `가구 ${f.k}의`); for (const k of ['w', 'd', 'h', 'H', 'y', 'gy', 'r', 'tw']) drop(f, k, nu, `가구 ${f.k}의`); for (const k of ['c', 'fc', 'url', 'nm', 'e']) drop(f, k, st, `가구 ${f.k}의`); } for (const v of [].concat(c.devices || [])) { drop(v, 'strip', (s) => N(s, 4), `기기 ${v?.e}의`); drop(v, 'at', (s) => Array.isArray(s) && s.every((q) => N(q, 2)), `기기 ${v?.e}의`); }
    const ids = new Set(), R = arr('rooms'); if (!R.length) er.push('rooms(방)가 없습니다'); R.forEach((r, i) => { if (!r || typeof r !== 'object') return er.push(`${i + 1}번째 방이 비었습니다`); if (r.id == null || ids.has(r.id = String(r.id))) er.push(`방 "${r.name || i + 1}"의 id가 없거나 겹칩니다`); ids.add(r.id); r.name = String(r.name ?? r.id); if (!Array.isArray(r.rects) || !r.rects.length || !r.rects.every((q) => N(q, 4) && q[2] > q[0] && q[3] > q[1])) er.push(`방 "${r.name}"의 rects가 잘못됐습니다`); });
    arr('walls').forEach((q, i) => N(q, 4) && q[2] > q[0] && q[3] > q[1] || er.push(`${i + 1}번째 벽이 잘못됐습니다`)); arr('windows').forEach((q, i) => N(q, 4) && q[2] > q[0] && q[3] > q[1] || er.push(`${i + 1}번째 창문이 잘못됐습니다`));
    arr('furniture').forEach((f, i) => { if (!f?.k || !Number.isFinite(f.x) || !Number.isFinite(f.z)) return er.push(`${i + 1}번째 가구에 k, x, z가 없습니다`); if (f.o && !N(f.o, 4)) er.push(`${i + 1}번째 문의 o가 잘못됐습니다`); if (f.k === 'glb' && !/^\/(?!\/).+\.(glb|gltf)(\?|$)/i.test(f.url || '')) er.push(`${i + 1}번째 가구(glb)의 url은 /local/파일.glb 모양이어야 합니다`); if (AS && !BYK.has(f.k) && f.k !== 'glb' && !f.o) { wa.push(`모르는 가구 ${f.k}는 상자로 바꿨습니다`); f.nm = f.k; f.k = 'box'; f.w ??= 0.6; f.d ??= 0.4; f.h ??= 0.8; } if (f.room && !ids.has(f.room)) delete f.room; });
    arr('devices').forEach((v, i) => { if (!v?.e || typeof v.e !== 'string' || !v.e.includes('.')) return er.push(`${i + 1}번째 기기에 e(엔티티)가 없습니다`); if (!ids.has(v.r)) er.push(`기기 ${v.e}의 방 "${v.r}"이 없습니다`); if (v.p && !N(v.p, 2)) er.push(`기기 ${v.e}의 위치가 잘못됐습니다`); v.n = String(v.n ?? this.nm(v.e)); if (this.hs && !this.hs.states[v.e]) wa.push(`HA에 없는 기기 ${v.e}`); if (!KINDS[dom(v.e)] && !/^(sensor|binary_sensor)\./.test(v.e)) wa.push(`지원하지 않는 기기 ${v.e}`); }); if (this.hs) c.devices = arr('devices').filter((v) => v?.e && (KINDS[dom(v.e)] || /^(sensor|binary_sensor)\./.test(v.e))); return { er, wa };
  }
  fire() { this.dispatchEvent(new CustomEvent('config-changed', { bubbles: true, composed: true, detail: { config: clone(this.c) } })); }
  nm(e) { return this.hs?.states[e]?.attributes.friendly_name || e; }

  /* ── 큰 편집 화면 ── */
  async open() {
    const g = (this.dg = h$('dialog')); this.d = clone(this.c); const d = this.d; for (const k of ['rooms', 'walls', 'windows', 'furniture', 'devices']) d[k] ||= []; for (const r of d.rooms) r.rects ||= []; this.und = []; this.red = []; this.sel = null; this.tool = null; this.tab = d.rooms.length ? 'room' : 'plan'; this.ptr = new Map(); this.q = ''; this.kd = '';
    this.base(); this.t0 = JSON.stringify(d); if (!AS) loadAs().then(() => this.dg === g && this.all());
    const tp = h$('div', 'tp'); this.uB = this.btn('', 'ic', () => this.undo(this.und, this.red), 'mdi:undo'); this.uB.setAttribute('aria-label', '되돌리기'); this.rB = this.btn('', 'ic', () => this.undo(this.red, this.und), 'mdi:redo'); this.rB.setAttribute('aria-label', '다시 하기'); this.pB = this.btn('3D로 보기', '', () => this.prev(), 'mdi:cube-outline');
    tp.append(h$('h2', '', '집 그리기'), this.uB, this.rB, this.pB, this.btn('취소', '', () => this.quit()), this.btn('완료', 'p', () => this.done()));
    this.tE = h$('div', 'tb'); this.tE.setAttribute('role', 'tablist'); this.mp = h$('div', 'mp'); this.sv = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); this.hE = h$('div', 'hint'); const z = h$('div', 'zm'); for (const [t, l, f] of [['+', '크게', 1.3], ['−', '작게', 1 / 1.3]]) { const b = this.btn(t, '', () => this.zoom(f)); b.setAttribute('aria-label', l); z.append(b); } const fb = this.btn('', '', () => { this.fitV(); this.draw(); }, 'mdi:fit-to-screen-outline'); fb.setAttribute('aria-label', '전체 보기'); z.append(fb);
    this.mp.append(this.sv, this.hE, z); this.sd = h$('div', 'sd'); g.append(tp, this.tE, this.mp, this.sd); this.shadowRoot.append(g);
    g.addEventListener('cancel', (e) => { e.preventDefault(); e.stopPropagation(); this.esc(); }); for (const n of ['keydown', 'keyup', 'keypress', 'wheel', 'click', 'pointerdown', 'close', 'closed']) g.addEventListener(n, (e) => { if (n === 'keydown') this.key(e); e.stopPropagation(); });
    const m = this.mp; m.addEventListener('pointerdown', (e) => this.dn(e)); m.addEventListener('pointermove', (e) => this.mv(e)); for (const n of ['pointerup', 'pointercancel']) m.addEventListener(n, (e) => this.up(e)); m.addEventListener('wheel', (e) => { e.preventDefault(); this.zoom(Math.exp(-e.deltaY * 0.0015), e); }, { passive: false });
    g.showModal(); this.ro = new ResizeObserver(() => { const r = m.getBoundingClientRect(); if (!r.width) return; const f = !this.W; this.W = r.width; this.H = r.height; if (f) this.fitV(); this.draw(); }); this.W = 0; this.ro.observe(m); this.all();
    this.ik = 'img:' + location.pathname; const im = await idb('readonly', (s) => s.get(this.ik)); if (im?.src && this.dg === g) { this.img = im; if (!d.rooms.length) this.fitV(); this.all(); }
  }
  shut() { this.prev(false); this.ro?.disconnect(); this.dg?.close?.(); this.dg?.remove(); this.dg = null; }
  quit() { if (JSON.stringify(this.d) !== this.t0 && !confirm('바꾼 내용을 버리고 닫을까요?')) return; this.shut(); this.small(); }
  esc() { if (this.v3) this.prev(false); else if (this.tool) this.setTool(null); else if (this.sel) this.pick(null); else this.quit(); }
  done() { this.c = this.out(); this.shut(); this.small(); this.fire(); }
  /* 벽의 바탕. 방에서 자동으로 만든 벽이면 auto, 손이나 AI로 쓴 벽이면 그대로 두고 문·창문 자리만 메워 둠 */
  base() {
    const d = this.d; d.plan ||= { auto: !d.walls.length }; d.plan.pass ||= []; if (d.plan.auto && d.walls.length) { const a = carve(roomWalls(d.rooms), this.holes(roomWalls(d.rooms))); if (JSON.stringify(a) !== JSON.stringify(d.walls)) d.plan.auto = false; }
    if (d.plan.auto) delete d.plan.base; else d.plan.base ||= clone([...d.walls, ...this.opens().map((o) => o.b)]); if (d.plan.auto || d.rooms.length) this.wd = !!d.plan.auto;
  }
  solid() { return this.d.plan.auto ? roomWalls(this.d.rooms) : this.d.plan.base; }
  opens() { const d = this.d; return [...d.windows.map((w, i) => ({ t: 'win', i, b: w.slice(0, 4) })), ...d.furniture.map((f, i) => (f.o ? { t: 'door', i, b: f.o } : null)).filter(Boolean), ...d.plan.pass.map((b, i) => ({ t: 'pass', i, b }))]; }
  holes(S) { return this.opens().map((o) => fit(S, o.b)).filter(Boolean); }
  /* 방이나 문이 바뀐 뒤: 문·창문을 벽 두께에 다시 맞추고 벽을 새로 나눔 */
  sync() { const S = this.solid(); this.bad = new Set(); for (const o of this.opens()) { const f = fit(S, o.b); if (!f) { this.bad.add(o.t + o.i); continue; } this.setO(o, f); } this.d.walls = carve(S, this.holes(S)); this.wd = true; }
  setO(o, b) { const d = this.d; if (o.t === 'win') d.windows[o.i].splice(0, 4, ...b); else if (o.t === 'pass') d.plan.pass[o.i].splice(0, 4, ...b); else { const f = d.furniture[o.i]; f.o = b; f.x = r3((b[0] + b[2]) / 2); f.z = r3((b[1] + b[3]) / 2); } }
  out() {
    const c = clone(this.d), S = this.solid(); if (this.wd) { const bad = new Set(this.opens().filter((o) => !fit(S, o.b)).map((o) => o.t + o.i)); c.windows = c.windows.filter((_, i) => !bad.has('win' + i)); c.furniture = c.furniture.filter((_, i) => !bad.has('door' + i)); c.plan.pass = c.plan.pass.filter((_, i) => !bad.has('pass' + i)); }
    c.rooms = c.rooms.filter((r) => r.rects.length); const L = {}; for (const r of c.rooms) if (r.group) (L[r.group] ||= []).push(r); for (const k in L) if (L[k].length < 2) delete L[k][0].group; c.devices = c.devices.filter((v) => c.rooms.some((r) => r.id === v.r)); if (c.info?.air) { for (const k in c.info.air) if (!c.rooms.some((r) => r.id === k)) delete c.info.air[k]; if (!Object.keys(c.info.air).length) delete c.info.air; if (!Object.keys(c.info).length) delete c.info; }
    delete c.plan.base; if (!c.plan.pass.length) delete c.plan.pass; if (!c.plan.auto && !c.plan.pass) delete c.plan; return c;
  }
  mark() { this.und.push(JSON.stringify(this.d)); if (this.und.length > 80) this.und.shift(); this.red.length = 0; }
  edit(fn, w) { this.mark(); fn(this.d); if (w) this.sync(); this.all(); }
  undo(a, b) { if (!a.length) return; b.push(JSON.stringify(this.d)); this.d = JSON.parse(a.pop()); this.sel = null; this.tool = null; this.bad = null; this.all(); }
  key(e) { if (/^(INPUT|SELECT)$/.test(e.composedPath()[0]?.tagName)) return; const k = e.key.toLowerCase(); if ((e.ctrlKey || e.metaKey) && k === 'z') { e.preventDefault(); e.shiftKey ? this.undo(this.red, this.und) : this.undo(this.und, this.red); } else if ((e.ctrlKey || e.metaKey) && k === 'y') { e.preventDefault(); this.undo(this.red, this.und); } else if ((k === 'delete' || k === 'backspace') && this.sel) { e.preventDefault(); this.del(); } else if (k === 'r' && this.sel?.t === 'fur') this.edit((d) => { const f = d.furniture[this.sel.i]; f.r = ((f.r || 0) + 90) % 360; }); else if (/^arrow/.test(k) && this.sel && 'dev fur'.includes(this.sel.t)) { e.preventDefault(); const s = e.shiftKey ? 0.25 : 0.05, [x, z] = { arrowleft: [-s, 0], arrowright: [s, 0], arrowup: [0, -s], arrowdown: [0, s] }[k]; this.edit(() => this.shift(this.sel, x, z, this.d)); } }

  /* ── 화면 좌표 ── */
  bnd() { const a = [...this.d.rooms.flatMap((r) => r.rects), ...this.d.walls]; if (this.img && !a.length) a.push([0, 0, this.img.w / this.img.s, this.img.h / this.img.s]); if (!a.length) return [0, 0, 10, 8]; return [Math.min(...a.map((q) => q[0])), Math.min(...a.map((q) => q[1])), Math.max(...a.map((q) => q[2])), Math.max(...a.map((q) => q[3]))]; }
  fitV() { if (!this.W) return; const b = this.bnd(), m = 0.8, s = clamp(Math.min(this.W / (b[2] - b[0] + m * 2), this.H / (b[3] - b[1] + m * 2)), 8, 200); this.v = { s, x: (b[0] + b[2]) / 2 - this.W / 2 / s, z: (b[1] + b[3]) / 2 - this.H / 2 / s }; }
  zoom(f, e) { const r = this.mp.getBoundingClientRect(), x = e ? e.clientX - r.left : this.W / 2, y = e ? e.clientY - r.top : this.H / 2, v = this.v, s = clamp(v.s * f, 6, 600); v.x += x / v.s - x / s; v.z += y / v.s - y / s; v.s = s; this.draw(); }
  pt(e) { const r = this.mp.getBoundingClientRect(); return [this.v.x + (e.clientX - r.left) / this.v.s, this.v.z + (e.clientY - r.top) / this.v.s]; }
  /* 5cm 격자에 맞추되, 가까운 다른 방의 선이 있으면 그 선에 붙임 */
  snap(v, ax, skip) { const t = clamp(10 / this.v.s, 0.06, 0.22); let b = null, m = t; for (const r of this.d.rooms) for (const q of r.rects) if (q !== skip) for (const w of [q[ax], q[ax + 2]]) if (Math.abs(w - v) < m) { m = Math.abs(w - v); b = w; } return b ?? r3(Math.round(v * 20) / 20); }
  rAt(x, z) { return this.d.rooms.find((r) => r.rects.some((q) => x >= q[0] && x <= q[2] && z >= q[1] && z <= q[3])); }

  /* ── 포인터 ── */
  dn(e) {
    if (e.target.closest?.('.zm,.v3')) return; this.mp.setPointerCapture?.(e.pointerId); this.ptr.set(e.pointerId, [e.clientX, e.clientY]);
    if (this.ptr.size === 2) { this.cancelG(); const [a, b] = [...this.ptr.values()]; this.g = { k: 'pin', d: Math.hypot(a[0] - b[0], a[1] - b[1]), c: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] }; return; } if (this.ptr.size > 2) return;
    const p = this.pt(e), t = this.tool, pan = () => { this.g = { k: 'pan', c: [e.clientX, e.clientY], x: this.v.x, z: this.v.z, s: p }; }; if (e.button === 1 || e.button === 2) return pan();
    if (t?.k === 'room' || t?.k === 'wall') { const a = [this.snap(p[0], 0), this.snap(p[1], 1)]; this.g = { k: 'new', a, b: a }; return; }
    if (t) { this.g = { k: 'tap', p, c: [e.clientX, e.clientY] }; return; }
    const h = e.target.closest?.('[data-h]'), o = e.target.closest?.('[data-s]'); if (h && this.sel) { this.g = { k: 'siz', h: h.dataset.h, p, o: JSON.stringify(this.d), c: [e.clientX, e.clientY] }; return; }
    if (o) { const [k, i, n] = o.dataset.s.split(':'), s = { t: k, i: +i, n: +n || 0 }; const same = this.sel && this.sel.t === s.t && this.sel.i === s.i; if (!same || this.sel.n !== s.n) { this.sel = s; this.side(); this.draw(); } /* 방은 한 번 고른 뒤에만 끌림: 화면을 옮기려다 방이 움직이는 일을 막음 */ if ((k === 'room' || k === 'wall') && !same) return pan(); this.g = { k: 'mov', p, o: JSON.stringify(this.d), c: [e.clientX, e.clientY], tap: same }; return; }
    pan(); this.g.un = true;
  }
  mv(e) {
    if (!this.ptr.has(e.pointerId)) { if (this.tool?.k === 'len' && this.tool.a) { this.tool.b = this.pt(e); this.draw(); } return; } this.ptr.set(e.pointerId, [e.clientX, e.clientY]); const g = this.g; if (!g) return;
    if (g.k === 'pin') { if (this.ptr.size < 2) return; const [a, b] = [...this.ptr.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; this.v.x -= (c[0] - g.c[0]) / this.v.s; this.v.z -= (c[1] - g.c[1]) / this.v.s; this.zoom(d / (g.d || 1), { clientX: c[0], clientY: c[1] }); g.d = d; g.c = c; return; }
    const far = g.c && Math.hypot(e.clientX - g.c[0], e.clientY - g.c[1]) > 5; if (far) g.on = true; if (g.k === 'pan') { if (!g.on) return; this.v.x = g.x - (e.clientX - g.c[0]) / this.v.s; this.v.z = g.z - (e.clientY - g.c[1]) / this.v.s; return this.draw(); }
    const p = this.pt(e); if (g.k === 'new') { g.b = [this.snap(p[0], 0), this.snap(p[1], 1)]; return this.draw(); } if (g.k === 'tap' || !g.on) return;
    this.d = JSON.parse(g.o); const s = this.sel, dx = p[0] - g.p[0], dz = p[1] - g.p[1]; g.k === 'siz' ? this.resize(s, g.h, p, dx, dz) : this.shift(s, dx, dz, this.d, true); if (this.wal(s)) this.sync(); this.draw();
  }
  up(e) {
    const had = this.ptr.delete(e.pointerId), g = this.g; if (!had || !g) return; if (g.k === 'pin') { if (!this.ptr.size) this.g = null; return; } this.g = null; if (e.type === 'pointercancel') { if (g.o && g.on) this.d = JSON.parse(g.o); return this.all(); }
    if (g.k === 'pan') { if (!g.on && g.un && this.sel) this.pick(null); return; }
    if (g.k === 'new') { const q = [Math.min(g.a[0], g.b[0]), Math.min(g.a[1], g.b[1]), Math.max(g.a[0], g.b[0]), Math.max(g.a[1], g.b[1])].map(r3); if (this.tool.k === 'wall' ? q[2] - q[0] < 0.05 && q[3] - q[1] < 0.05 : q[2] - q[0] < 0.4 || q[3] - q[1] < 0.4) { this.say = '너무 작습니다. 모서리에서 반대쪽 모서리까지 끌어 주세요'; return this.all(); } return this.tool.k === 'wall' ? this.addW(q) : this.addR(q); }
    if (g.k === 'tap') { if (!g.on) this.put(g.p); return; }
    if (g.on) { this.und.push(g.o); this.red.length = 0; this.all(); } else if (g.tap && this.sel?.t === 'room') { /* 이미 고른 방을 다시 눌렀는데 그 위에 겹친 것이 없으면 그대로 둠 */ }
  }
  cancelG() { const g = this.g; this.g = null; if (g?.o && g.on) this.d = JSON.parse(g.o); this.draw(); }
  wal(s) { return s && (/^(win|door|pass|wall)$/.test(s.t) || (s.t === 'room' && this.d.plan.auto)); }

  /* ── 고치기 ── */
  addR(q) {
    const add = this.tool.to, d = this.d; this.mark(); this.say = '';
    if (add != null) { d.rooms[add].rects.push(q); this.sel = { t: 'room', i: add, n: d.rooms[add].rects.length - 1 }; } else { let n = d.rooms.length + 1; while (d.rooms.some((r) => r.id === 'room' + n)) n++; const p = ROOMS.find((r) => !d.rooms.some((k) => k.name.startsWith(r[0]))) || ROOMS[4]; d.rooms.push(this.kind({ id: 'room' + n, name: '', rects: [q] }, p)); this.sel = { t: 'room', i: d.rooms.length - 1, n: 0 }; }
    this.tool = null; if (d.plan.auto) this.sync(); this.all();
  }
  kind(r, [n, ic, fl, sm]) { const same = this.d.rooms.filter((k) => k !== r && k.name.startsWith(n)).length; r.name = same ? `${n} ${same + 1}` : n; r.icon = ic; fl ? (r.floor = fl) : delete r.floor; sm ? (r.small = true) : delete r.small; return r; }
  addW(q) { if (q[2] - q[0] < 0.1) q[2] = r3(q[0] + 0.1); if (q[3] - q[1] < 0.1) q[3] = r3(q[1] + 0.1); this.edit((d) => d.plan.base.push(q), true); this.sel = { t: 'wall', i: this.d.plan.base.length - 1, n: 0 }; this.tool = null; this.all(); }
  put([x, z]) {
    const t = this.tool, d = this.d; this.say = '';
    if (t.k === 'len') { if (!t.a) { t.a = [x, z]; this.say = '이번에는 반대쪽 끝을 누르세요'; } else { t.b = [x, z]; t.end = true; this.say = '실제 길이를 적어 주세요'; } return this.all(); }
    if (t.k === 'open') {
      const S = this.solid(), W = OPENS[t.o][1]; let best = null; for (const ver of [false, true]) { const f = fit(S, ver ? [x - 0.01, z - 0.02, x + 0.01, z + 0.02] : [x - 0.02, z - 0.01, x + 0.02, z + 0.01], ver, clamp(26 / this.v.s, 0.15, 0.6)); if (!f) continue; const [a, b] = run(S, f, ver); if (b - a < 0.5) continue; const dd = ver ? Math.abs(x - (f[0] + f[2]) / 2) : Math.abs(z - (f[1] + f[3]) / 2); if (!best || dd < best.dd) best = { f, ver, a, b, dd }; }
      if (!best) { this.say = '벽 위를 눌러 주세요'; return this.all(); } const { f, ver, a, b } = best, w = Math.min(W, b - a - 0.1), c = clamp(ver ? z : x, a + w / 2 + 0.02, b - w / 2 - 0.02), o = (ver ? [f[0], c - w / 2, f[2], c + w / 2] : [c - w / 2, f[1], c + w / 2, f[3]]).map(r3);
      if (this.opens().some(({ b: q }) => Math.min(q[2], o[2]) - Math.max(q[0], o[0]) > 0.01 && Math.min(q[3], o[3]) - Math.max(q[1], o[1]) > 0.01)) { this.say = '이미 문이나 창문이 있는 자리입니다'; return this.all(); }
      this.mark(); if (t.o === 'door') { const sd = ver ? [this.rAt(f[0] - 0.2, c), this.rAt(f[2] + 0.2, c)] : [this.rAt(c, f[1] - 0.2), this.rAt(c, f[3] + 0.2)], ar = (r) => (r ? r.rects.reduce((n, q) => n + (q[2] - q[0]) * (q[3] - q[1]), 0) : 1e9), s = ar(sd[1]) <= ar(sd[0]) ? 1 : -1, r = sd[s > 0 ? 1 : 0] || sd[0] || sd[1]; d.furniture.push({ k: 'leaf', x: r3((o[0] + o[2]) / 2), z: r3((o[1] + o[3]) / 2), o, hinge: 1, s, dh: 2.05, ...(r ? { room: r.id } : {}) }); this.sel = { t: 'door', i: d.furniture.length - 1 }; } else if (t.o === 'pass') { d.plan.pass.push(o.slice(0, 4)); this.sel = { t: 'pass', i: d.plan.pass.length - 1 }; } else { d.windows.push([...o.slice(0, 4), t.o === 'big' ? 0.1 : 0.9, w > 3 ? [1 / 3, 2 / 3] : [0.5]]); this.sel = { t: 'win', i: d.windows.length - 1 }; }
      this.tool = null; this.sync(); return this.all();
    }
    if (t.k === 'dev' || t.k === 'pts') {
      const r = this.rAt(x, z); if (!r) { this.say = '방 안쪽을 눌러 주세요'; return this.all(); } x = r3(x); z = r3(z); this.mark();
      if (t.k === 'pts') { const v = d.devices[t.i]; v.pts ||= [[v.p[0], v.p[1]]]; v.pts.push([x, z]); return this.all(); }
      d.devices.push(this.mkDev(t.e, r, x, z)); this.sel = { t: 'dev', i: d.devices.length - 1 }; this.tool = null; return this.all();
    }
    if (t.k === 'fur') { const it = t.g ? [0, 'glb', 0, t.g] : AS?.ITEMS.find((q) => q[1] === t.f), r = this.rAt(x, z); if (!it) return; this.mark(); const f = { k: it[1].split('#')[0], x: r3(x), z: r3(z), ...clone(it[3]), ...(r ? { room: r.id } : {}) }, lv = this.lvl(x, z); if (lv) f.gy = r3((f.gy || 0) + lv); d.furniture.push(f); this.sel = { t: 'fur', i: d.furniture.length - 1 }; this.tool = null; this.wallSnap(f, true); this.all(); }
  }
  mkDev(e, r, x, z) {
    const D = dom(e), a = this.hs?.states[e]?.attributes || {}, n = this.nm(e), v = { e, r: r.id, n: n.startsWith(r.name + ' ') ? n.slice(r.name.length + 1) : n, p: [x, z, ...(D === 'light' ? (/스탠드|협탁|침대등/.test(n) ? [1.3] : /간접|라인|스트립/.test(n) ? [0.3] : []) : [KINDS[D]?.[2] ?? 1])] }, m = a.supported_color_modes || [];
    if (D === 'light') { if (m.some((q) => q !== 'onoff')) v.dim = true; if (m.includes('color_temp')) v.ct = [a.min_color_temp_kelvin || 2000, a.max_color_temp_kelvin || 6500]; } if (D === 'climate') { const h = a.hvac_modes || []; if (h.includes('cool')) v.modes = h.filter((q) => ['cool', 'dry', 'fan_only', 'heat', 'auto'].includes(q)); else { v.boiler = true; v.confirm = true; } } if (D === 'switch') v.confirm = true; return v;
  }
  /* 바닥 높이(단) */
  lvl(x, z) { const q = this.rAt(x, z)?.rects.find((b) => x >= b[0] && x <= b[2] && z >= b[1] && z <= b[3]); return -(q?.[5] || 0); }
  /* 가구를 가까운 벽에 등지게 붙임. 처음 놓을 때는 방향도 맞춤 */
  wallSnap(f, turn) {
    const F = foot(f); if (!F.it || FREE.test(f.k)) return; const r = this.rAt(f.x, f.z); if (!r) return; const q = r.rects.find((b) => f.x >= b[0] && f.x <= b[2] && f.z >= b[1] && f.z <= b[3]), S = this.solid(); let b = null;
    for (const [rot, ax, sg, edge] of [[0, 1, 1, q[1]], [180, 1, -1, q[3]], [90, 0, 1, q[0]], [-90, 0, -1, q[2]]]) { const dd = Math.abs((ax ? f.z : f.x) - edge); if ((!b || dd < b.dd) && (turn || ((f.r || 0) + 360) % 360 === (rot + 360) % 360)) b = { rot, ax, sg, edge, dd }; }
    const dp = -F.z0; if (!b || b.dd - dp > (turn ? 1.2 : 0.18)) return; const w = fit(S, b.ax ? [f.x - 0.02, b.edge - 0.01, f.x + 0.02, b.edge + 0.01] : [b.edge - 0.01, f.z - 0.02, b.edge + 0.01, f.z + 0.02], !b.ax, 0.15), e = w ? (b.ax ? (b.sg > 0 ? w[3] : w[1]) : b.sg > 0 ? w[2] : w[0]) : b.edge; f[b.ax ? 'z' : 'x'] = r3(e + b.sg * (dp + 0.004)); if (turn) b.rot ? (f.r = b.rot) : delete f.r;
  }
  shift(s, dx, dz, d, drag) {
    if (s.t === 'room') { const r = d.rooms[s.i], q = r.rects[s.n] || r.rects[0], w = q[2] - q[0], h = q[3] - q[1]; let x = this.snap(q[0] + dx, 0, q), z = this.snap(q[1] + dz, 1, q); const x2 = this.snap(q[2] + dx, 0, q), z2 = this.snap(q[3] + dz, 1, q); if (Math.abs(x2 - q[2] - dx) < Math.abs(x - q[0] - dx) - 0.001) x = x2 - w; if (Math.abs(z2 - q[3] - dz) < Math.abs(z - q[1] - dz) - 0.001) z = z2 - h; dx = r3(x - q[0]); dz = r3(z - q[1]); const L = r.rects, inn = (a, b) => L.some((k) => a >= k[0] && a <= k[2] && b >= k[1] && b <= k[3]); /* 방 안의 기기와 가구도 함께 옮김 */ for (const v of d.devices) if (v.r === r.id && v.p) { v.p[0] = r3(v.p[0] + dx); v.p[1] = r3(v.p[1] + dz); for (const k of v.pts || []) { k[0] = r3(k[0] + dx); k[1] = r3(k[1] + dz); } if (v.strip) for (const j of [0, 2]) { v.strip[j] = r3(v.strip[j] + dx); v.strip[j + 1] = r3(v.strip[j + 1] + dz); } } for (const f of d.furniture) if (!f.o && inn(f.x, f.z)) { f.x = r3(f.x + dx); f.z = r3(f.z + dz); } for (const k of L) { k[0] = r3(k[0] + dx); k[2] = r3(k[2] + dx); k[1] = r3(k[1] + dz); k[3] = r3(k[3] + dz); } if (r.focus) r.focus = clone(L); return; }
    if (s.t === 'wall') { const b = d.plan.base[s.i]; const x = r3(Math.round(dx * 20) / 20), z = r3(Math.round(dz * 20) / 20); b[0] = r3(b[0] + x); b[2] = r3(b[2] + x); b[1] = r3(b[1] + z); b[3] = r3(b[3] + z); return; }
    if (s.t === 'dev') { const v = d.devices[s.i]; if (s.n > 0 && v.pts?.[s.n - 1]) { const p = v.pts[s.n - 1]; p[0] = r3(p[0] + dx); p[1] = r3(p[1] + dz); if (s.n === 1) { v.p[0] = p[0]; v.p[1] = p[1]; } return; } v.p ||= [0, 0, 1]; const x = r3(v.p[0] + dx), z = r3(v.p[1] + dz); if (v.strip) for (const j of [0, 2]) { v.strip[j] = r3(v.strip[j] + x - v.p[0]); v.strip[j + 1] = r3(v.strip[j + 1] + z - v.p[1]); } v.p[0] = x; v.p[1] = z; const r = this.rAt(x, z); if (r) v.r = r.id; return; }
    if (s.t === 'fur') { const f = d.furniture[s.i]; f.x = r3(f.x + dx); f.z = r3(f.z + dz); const r = this.rAt(f.x, f.z); if (r && f.room) f.room = r.id; if (drag) this.wallSnap(f); return; }
    const o = this.opens().find((q) => q.t === s.t && q.i === s.i); if (!o) return; const S = this.solid(), ver = o.b[3] - o.b[1] > o.b[2] - o.b[0], w = ver ? o.b[3] - o.b[1] : o.b[2] - o.b[0], c = [(o.b[0] + o.b[2]) / 2 + dx, (o.b[1] + o.b[3]) / 2 + dz], f = fit(S, ver ? [c[0] - 0.01, c[1] - 0.02, c[0] + 0.01, c[1] + 0.02] : [c[0] - 0.02, c[1] - 0.01, c[0] + 0.02, c[1] + 0.01], ver, 0.6); if (!f) return; const [a, b] = run(S, f, ver); if (b - a < w) return; const m = clamp(ver ? c[1] : c[0], a + w / 2, b - w / 2), g = r3(Math.round((m - w / 2) * 50) / 50); this.setO(o, (ver ? [f[0], g, f[2], g + w] : [g, f[1], g + w, f[3]]).map(r3));
  }
  resize(s, h, p, dx, dz) {
    const d = this.d; if (h === 'rot') { const f = d.furniture[s.i]; let a = Math.round((Math.atan2(p[0] - f.x, p[1] - f.z) * 180) / Math.PI); const q = Math.round(a / 90) * 90; a = Math.abs(a - q) < 8 ? q : Math.round(a / 5) * 5; f.r = a; return; }
    if (s.t === 'fur') { const f = d.furniture[s.i], a = ((f.r || 0) * Math.PI) / 180, lx = (p[0] - f.x) * Math.cos(a) - (p[1] - f.z) * Math.sin(a), lz = (p[0] - f.x) * Math.sin(a) + (p[1] - f.z) * Math.cos(a); if (h === 'w') setDim(f, 0, clamp(Math.round(Math.abs(lx) * 2 * 20) / 20, 0.05, 6)); else setDim(f, 2, clamp(Math.round(Math.abs(lz) * 2 * 20) / 20, 0.02, 6)); return; }
    const o = s.t === 'room' ? d.rooms[s.i].rects[s.n] : s.t === 'wall' ? d.plan.base[s.i] : null; if (o) { const m = s.t === 'room' ? 0.4 : 0.05, sn = (v, ax) => (s.t === 'room' ? this.snap(v, ax, o) : r3(Math.round(v * 20) / 20)); if (h.includes('l')) o[0] = Math.min(sn(o[0] + dx, 0), r3(o[2] - m)); if (h.includes('r')) o[2] = Math.max(sn(o[2] + dx, 0), r3(o[0] + m)); if (h.includes('t')) o[1] = Math.min(sn(o[1] + dz, 1), r3(o[3] - m)); if (h.includes('b')) o[3] = Math.max(sn(o[3] + dz, 1), r3(o[1] + m)); if (s.t === 'room' && d.rooms[s.i].focus) d.rooms[s.i].focus = clone(d.rooms[s.i].rects); return; }
    const w = this.opens().find((q) => q.t === s.t && q.i === s.i); if (!w) return; const b = [...w.b], ver = b[3] - b[1] > b[2] - b[0], ax = ver ? 1 : 0, dl = ver ? dz : dx, [lo, hi] = run(this.solid(), b, ver), R = (v) => r3(Math.round(v * 20) / 20); if (h === 'a') b[ax] = clamp(R(b[ax] + dl), Math.min(lo, b[ax]), b[ax + 2] - 0.4); else b[ax + 2] = clamp(R(b[ax + 2] + dl), b[ax] + 0.4, Math.max(hi, b[ax + 2])); this.setO(w, b.map(r3));
  }
  del() {
    const s = this.sel; if (!s) return; this.sel = null;
    this.edit((d) => { if (s.t === 'room') { const r = d.rooms[s.i]; if (r.rects.length > 1) r.rects.splice(s.n, 1); else { d.rooms.splice(s.i, 1); d.devices = d.devices.filter((v) => v.r !== r.id); } } else if (s.t === 'win') d.windows.splice(s.i, 1); else if (s.t === 'pass') d.plan.pass.splice(s.i, 1); else if (s.t === 'wall') d.plan.base.splice(s.i, 1); else if (s.t === 'dev') { const v = d.devices[s.i]; if (s.n > 0 && v.pts?.length > 1) { v.pts.splice(s.n - 1, 1); [v.p[0], v.p[1]] = v.pts[0]; if (v.pts.length === 1) delete v.pts; } else d.devices.splice(s.i, 1); } else d.furniture.splice(s.i, 1); }, s.t !== 'dev' && s.t !== 'fur' && (s.t !== 'room' || this.d.plan.auto));
  }
  setTool(t, say) { this.tool = t; this.say = say || ''; if (t) this.sel = null; this.all(); }
  pick(s) { this.sel = s; this.tool = null; this.say = ''; this.all(); }
  all() { if (!this.dg) return; this.uB.disabled = !this.und.length; this.rB.disabled = !this.red.length; this.pB.disabled = !this.d.rooms.length; this.tabs(); this.side(); this.draw(); if (this.v3) { clearTimeout(this.p3); this.p3 = setTimeout(() => { if (!this.v3) return; try { this.v3.setConfig({ ...this.out(), type: 'custom:home-dashboard-3d' }); this.v3.hass = this.safe(); } catch { /* 방을 다 지운 경우 */ } }, 500); } }

  /* ── 옆 칸 ── */
  tabs() { this.tE.replaceChildren(...TABS.map(([k, t, ic]) => { const d = this.d, n = { room: d.rooms.length, open: this.opens().length, dev: d.devices.length, fur: d.furniture.filter((f) => !f.o).length }[k], b = h$('button', this.tab === k ? 'on' : ''); b.type = 'button'; b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', this.tab === k); const i = document.createElement('ha-icon'); i.setAttribute('icon', ic); b.append(i, h$('span', '', t)); if (n) b.append(h$('i', '', n)); b.onclick = () => { this.prev(false); this.tab = k; this.sel = this.tool = null; this.say = ''; this.all(); }; return b; })); }
  fld(t, ...x) { const f = h$('div', 'f'), l = h$('label', '', t), i = x[0]; if (/^(INPUT|SELECT)$/.test(i.tagName)) { i.id = 'f' + (this.fi = (this.fi || 0) + 1); l.htmlFor = i.id; } f.append(l, ...x); return f; }
  fSel(t, o, v, fn) { const s = h$('select'); for (const [k, n] of o) { const q = h$('option', '', n); q.value = k; s.append(q); } if (![...s.options].some((q) => q.value === v) && v) { const q = h$('option', '', v); q.value = v; s.append(q); } s.value = v; s.onchange = () => fn(s.value); return this.fld(t, s); }
  fTxt(t, v, fn) { const i = h$('input'); i.value = v ?? ''; i.onchange = () => fn(i.value.trim()); i.onkeydown = (e) => e.key === 'Enter' && i.blur(); return this.fld(t, i); }
  fNum(t, v, fn, a = 0, b = 50, st = 0.05) { const i = h$('input'); i.type = 'number'; i.inputMode = 'decimal'; i.step = st; i.min = a; i.max = b; i.value = v; i.onchange = () => { const n = parseFloat(i.value); if (Number.isFinite(n)) fn(r3(clamp(n, a, b))); else i.value = v; }; i.onkeydown = (e) => e.key === 'Enter' && i.blur(); return this.fld(t, i); }
  fChk(t, v, fn) { const l = h$('label', 'ck'), i = h$('input'); i.type = 'checkbox'; i.checked = !!v; i.onchange = () => fn(i.checked); l.append(i, h$('span', '', t)); return l; }
  row(...x) { const r = h$('div', 'rw'); r.append(...x); return r; }
  /* 색 고르기. 처음 색(df)과 같으면 설정에서 뺌 */
  fCol(t, v, df, fn) { const w = h$('div', 'cl'), c = h$('input'); c.type = 'color'; c.value = /^#[0-9a-f]{6}$/i.test(v || '') ? v : df; c.setAttribute('aria-label', t); c.onchange = () => fn(c.value.toLowerCase() === df.toLowerCase() ? null : c.value); w.append(c); if (v && v.toLowerCase() !== df.toLowerCase()) w.append(this.btn('처음 색으로', '', () => fn(null))); return this.fld(t, w); }
  dBtn(t) { return this.btn(t, 'd', () => this.del(), 'mdi:delete-outline'); }
  side() {
    const E = [], a = (...x) => E.push(...x), d = this.d, s = this.sel, t = this.tool, keep = this.sd.scrollTop, sk = this.tab + (s ? s.t + s.i : '');
    if (s && !this.exist(s)) this.sel = null; if (this.sel) this['s_' + ({ win: 'open', door: 'open', pass: 'open' }[s.t] || s.t)](a, d, s); else this['t_' + this.tab](a, d, t);
    this.sd.replaceChildren(...E.filter(Boolean)); if (sk === this.sk) this.sd.scrollTop = keep; else this.sd.scrollTop = 0; this.sk = sk;
    const H = { room: '빈 곳을 모서리에서 모서리까지 끌어 방을 그리세요', wall: '끌어서 벽을 그리세요', len: '길이를 아는 곳의 한쪽 끝을 누르세요', open: `${t?.o ? OPENS[t.o][0] : ''} 놓을 벽을 누르세요`, dev: `"${t?.e ? this.nm(t.e) : ''}" 위치를 누르세요`, pts: '등이 있는 자리를 차례로 누르세요', fur: `${(t?.f && AS?.ITEMS.find((q) => q[1] === t.f)?.[2]) || ''} 놓을 자리를 누르세요` }, m = this.say || (t ? H[t.k] : ''); this.hE.replaceChildren(...(m ? [h$('span', '', m)] : [])); this.hE.setAttribute('role', 'status'); this.mp.classList.toggle('dr', !!t);
  }
  exist(s) { const d = this.d; return { room: d.rooms[s.i], win: d.windows[s.i], door: d.furniture[s.i]?.o, pass: d.plan.pass[s.i], dev: d.devices[s.i], fur: d.furniture[s.i], wall: d.plan.base?.[s.i] }[s.t]; }
  stop() { return this.btn('그만하기', '', () => this.setTool(null)); }

  t_plan(a, d, t) {
    const inp = h$('input'); inp.type = 'file'; inp.accept = 'image/*'; inp.hidden = true; inp.onchange = () => inp.files[0] && this.load(inp.files[0]); const im = this.img;
    a(h$('h3', '', '도면 깔기'), h$('p', '', '아파트 평면도 사진을 깔고 위에 방을 따라 그립니다. 도면이 없으면 바로 "방"으로 가셔도 됩니다. JPG, PNG, WebP를 쓸 수 있고 PDF는 캡처해서 넣으세요.'), this.btn(im ? '다른 사진으로 바꾸기' : '도면 사진 고르기', im ? '' : 'p', () => inp.click(), 'mdi:image-outline'), inp);
    if (im) {
      a(h$('hr'), h$('h3', '', '실제 크기 맞추기'), h$('p', '', im.ok ? '맞춰 두었습니다. 방을 그릴 때 나오는 길이가 실제와 다르면 다시 하세요.' : '길이를 아는 벽 한 곳의 양 끝을 누르고 실제 길이를 적으면 도면 전체 크기가 맞춰집니다.'));
      if (t?.k === 'len') { if (t.end) { const w = Math.hypot(t.a[0] - t.b[0], t.a[1] - t.b[1]), i = h$('input'); i.type = 'number'; i.step = 0.01; i.min = 0.1; i.inputMode = 'decimal'; i.placeholder = '예: 4.5'; const go = () => { const n = parseFloat(i.value); if (!(n > 0.1 && n < 60) || w < 0.01) { this.say = '0.1에서 60 사이의 미터 값을 적어 주세요'; return this.all(); } im.s = (im.s * w) / n; im.ok = true; this.saveI(); this.tool = null; this.say = ''; this.fitI(); this.all(); }; i.onkeydown = (e) => e.key === 'Enter' && go(); a(this.fld('실제 길이 (미터)', i), this.row(this.btn('이 길이로 맞추기', 'p', go), this.stop())); setTimeout(() => i.focus(), 60); } else a(this.stop()); } else a(this.btn('길이 맞추기', im.ok ? '' : 'p', () => this.setTool({ k: 'len' }), 'mdi:ruler'));
      const o = h$('input'); o.type = 'range'; o.min = 0.1; o.max = 1; o.step = 0.05; o.value = im.op; o.oninput = () => { im.op = +o.value; this.draw(); }; o.onchange = () => this.saveI();
      a(h$('hr'), this.fld('도면 진하기', o), this.row(this.btn('90도 돌리기', '', () => this.turn()), this.btn('도면 빼기', 'd', () => { this.img = null; idb('readwrite', (q) => q.delete(this.ik)); this.all(); })), h$('p', '', '도면 사진은 이 브라우저에만 저장되고 대시보드 설정이나 외부로 나가지 않습니다.'));
    }
    a(h$('hr'), h$('h3', '', '더 비슷하게 만들려면'), h$('p', '', '도면과 방 사진을 AI에게 주면 훨씬 비슷하게 나옵니다. 이 화면을 닫고 카드 편집의 "AI로 만들기"를 여세요. AI가 만든 집도 여기서 고칠 수 있습니다.')); a(this.btn('다음: 방 그리기', im?.ok ? 'p' : '', () => { this.tab = 'room'; this.setTool(d.rooms.length ? null : { k: 'room' }); }));
  }
  t_room(a, d, t) {
    a(h$('h3', '', '방')); if (t?.k === 'room' || t?.k === 'wall') { a(h$('p', '', t.k === 'wall' ? '벽 두께만큼 가늘게 끌어 그립니다.' : '옆방과 만나는 선은 자동으로 붙습니다. 벽은 저절로 생기니 방 안쪽만 그리세요.'), this.stop()); return; }
    a(this.btn(d.rooms.length ? '방 하나 더 그리기' : '방 그리기', 'p', () => this.setTool({ k: 'room' }), 'mdi:vector-square-plus')); if (!d.rooms.length) return;
    const L = h$('div', 'ls'); d.rooms.forEach((r, i) => { const b = this.btn('', '', () => this.pick({ t: 'room', i, n: 0 }), r.icon || 'mdi:home-outline'), m2 = r.rects.reduce((n, q) => n + (q[2] - q[0]) * (q[3] - q[1]), 0), x = h$('span', '', r.name); x.append(h$('small', '', `${m2.toFixed(1)}㎡, 기기 ${d.devices.filter((v) => v.r === r.id).length}개`)); b.append(x); b.setAttribute('aria-label', r.name); L.append(b); }); a(L);
    a(h$('hr')); if (d.plan.auto) a(h$('p', '', '벽은 방 모양에 맞춰 자동으로 만들어집니다.')); else a(h$('h3', '', '벽'), h$('p', '', '이 집의 벽은 직접 쓴 것이라 방을 바꿔도 따라 움직이지 않습니다. 벽을 눌러 고치거나, 방 모양에 맞춰 새로 만들 수 있습니다.'), this.row(this.btn('벽 그리기', '', () => this.setTool({ k: 'wall' })), this.btn('방에 맞춰 새로 만들기', '', () => confirm('지금 벽을 지우고 방 모양대로 새로 만들까요? 되돌리기로 돌아올 수 있습니다.') && this.edit((q) => { q.plan.auto = true; delete q.plan.base; }, true))));
    const D = h$('details'), dv = (k, x) => this.edit(() => { x ? (d[k] = x) : delete d[k]; }), ch = d.height || 2.3; D.open = this.dO; D.ontoggle = () => { this.dO = D.open; }; D.append(h$('summary', '', '집 전체: 천장 높이, 벽 색'), this.fNum('천장 높이 (m)', ch, (x) => this.edit(() => { const dl = r3(x - ch); x === 2.3 ? delete d.height : (d.height = x); for (const v of d.devices) if (v.p?.[2] > ch - 0.15) v.p[2] = r3(v.p[2] + dl); for (const w of d.windows) if (w[7]?.t > x) w[7].t = r3(x - 0.1); }), 2, 4), this.fCol('벽 색 (방마다 따로 정하지 않은 곳)', d.wall, '#e4ded3', (x) => dv('wall', x)), this.fCol('바깥벽 색', d.outer, '#b5b0a5', (x) => dv('outer', x))); a(h$('hr'), D);
    const o = this.over(); if (o) a(h$('p', 'er', `${o} 방이 서로 겹칩니다. 겹치지 않게 옮겨 주세요.`));
  }
  over() { const R = this.d.rooms.flatMap((r) => r.rects.map((q) => [r, q])); for (let i = 0; i < R.length; i++) for (let j = 0; j < i; j++) { const [r, p] = R[i], [s, q] = R[j]; if (r !== s && Math.min(p[2], q[2]) - Math.max(p[0], q[0]) > 0.06 && Math.min(p[3], q[3]) - Math.max(p[1], q[1]) > 0.06) return `${s.name}, ${r.name}`; } return ''; }
  /* 맞닿은 방 */
  near(r) { const T = 0.36; return this.d.rooms.filter((s) => s !== r && s.rects.some((q) => r.rects.some((p) => { const x = Math.min(p[2], q[2]) - Math.max(p[0], q[0]), z = Math.min(p[3], q[3]) - Math.max(p[1], q[1]); return (x > -T && z > 0.3) || (z > -T && x > 0.3); }))); }
  s_room(a, d, s) {
    const r = d.rooms[s.i], q = r.rects[s.n] || r.rects[0], P = h$('div', 'wr'); for (const p of ROOMS) P.append(this.btn(p[0], r.name.startsWith(p[0]) ? 'on' : '', () => this.edit(() => this.kind(d.rooms[s.i], p))));
    const sz = (k, v) => this.edit(() => { q[k + 2] = r3(q[k] + v); }, d.plan.auto), sen = (cls, D) => Object.keys(this.hs?.states || {}).filter((e) => dom(e) === 'sensor' && this.hs.states[e].attributes.device_class === cls).concat(D ? Object.keys(this.hs?.states || {}).filter((e) => dom(e) === D && this.hs.states[e].attributes.current_temperature != null) : []).map((e) => [e, `${this.nm(e)} (${this.area(e) || e})`]).sort((x, y) => x[1].localeCompare(y[1]));
    a(h$('h3', '', r.name), P, this.fTxt('이름', r.name, (v) => v && this.edit(() => { r.name = v; })), this.row(this.fNum('가로 (m)', r3(q[2] - q[0]), (v) => sz(0, v), 0.4), this.fNum('세로 (m)', r3(q[3] - q[1]), (v) => sz(1, v), 0.4)), this.fSel('바닥', FLOORS, r.floor || '', (v) => this.edit(() => { v ? (r.floor = v) : delete r.floor; })));
    const set = (k, x) => this.edit(() => { x ? (r[k] = x) : delete r[k]; }), FC = { tile: '#b9c6c6', editone: '#d2d1cc', btile: '#cdc5b8', btile6: '#cdc5b8', gtile: '#b0b1ac' }[r.floor || d.floor] || '#c9a883';
    a(this.fCol('바닥 색', r.color, FC, (x) => set('color', x)), this.fCol('벽 색', r.wall, d.wall || '#e4ded3', (x) => set('wall', x)), this.fSel('벽 무늬', [['', '없음 (벽지)'], ['cloud', '석재 무늬'], ['btile6', '큰 타일'], ['btilev', '세로 타일']], r.wt || '', (x) => set('wt', x)), this.fNum('바닥 단 높이 (cm, 낮으면 −)', Math.round(-(q[5] || 0) * 1000) / 10, (x) => this.edit(() => { const o = -(q[5] || 0), n = r3(x / 100), dl = r3(n - o); q[4] ??= null; q[5] = r3(-n); if (!q[5]) { q.length = q[4] ? 5 : 4; } for (const f of d.furniture) if (!f.o && f.x >= q[0] && f.x <= q[2] && f.z >= q[1] && f.z <= q[3]) { f.gy = r3((f.gy || 0) + dl); if (!f.gy) delete f.gy; } }), -40, 60, 0.5));
    if (r.rects.length > 1) a(h$('p', '', '단 높이는 지금 고른 네모에만 적용됩니다. 방 일부만 높이려면 네모를 하나 더 붙이세요.'));
    const N = this.near(r); if (N.length) { const w = h$('div', 'f'); w.append(h$('b', '', '벽 없이 트인 옆방')); for (const n of N) w.append(this.fChk(n.name, r.group && r.group === n.group, (v) => this.edit(() => { if (v) { const g = r.group || n.group || r.id, o = [r.group, n.group].filter(Boolean); for (const k of d.rooms) if (k === r || k === n || (k.group && o.includes(k.group))) k.group = g; } else delete n.group; for (const g of new Set(d.rooms.map((k) => k.group).filter(Boolean))) { const m = d.rooms.filter((k) => k.group === g); if (m.length < 2) delete m[0].group; } }, d.plan.auto))); a(w); }
    const air = (k, v) => this.edit((x) => { const I = (x.info ||= {}), A = (I.air ||= {}), o = (A[r.id] ||= {}); v ? (o[k] = v) : delete o[k]; if (!Object.keys(o).length) delete A[r.id]; if (k === 't') v ? (r.temp = v) : delete r.temp; }), A = d.info?.air?.[r.id] || {};
    { const AR = Object.values(this.hs?.areas || {}); if (AR.length) { const put = new Set(d.devices.map((v) => v.e)), R = this.hs.entities || {}, inA = (n) => Object.keys(this.hs.states).filter((e) => KINDS[dom(e)] && dom(e) !== 'switch' && !put.has(e) && !R[e]?.hidden && !R[e]?.entity_category && this.area(e) === n), cur = this.ar?.[r.id] ?? AR.find((x) => x.name.replace(/\s/g, '') === r.name.replace(/\s/g, ''))?.name ?? '', L = cur ? inA(cur) : [];
      a(h$('hr'), this.fSel('HA에 등록된 구역', [['', '고르지 않음'], ...AR.map((x) => [x.name, x.name]).sort((x, y) => x[1].localeCompare(y[1]))], cur, (v) => { (this.ar ||= {})[r.id] = v; this.side(); })); if (L.length) a(this.btn(`이 구역 기기 ${L.length}개 한꺼번에 놓기`, '', () => { this.edit(() => { const n = Math.ceil(Math.sqrt(L.length)), m = Math.ceil(L.length / n); L.forEach((e, i) => d.devices.push(this.mkDev(e, r, r3(q[0] + ((i % n) + 0.5) / n * (q[2] - q[0])), r3(q[1] + (Math.floor(i / n) + 0.5) / m * (q[3] - q[1]))))); }); this.tab = 'dev'; this.pick(null); this.say = `${L.length}개를 놓았습니다. 하나씩 끌어 실제 자리로 옮기세요`; this.side(); }), h$('p', '', '스위치는 센서 설정용이 섞여 있어 빼고 놓습니다. "기기"에서 따로 넣으세요.')); } }
    a(h$('hr'), this.fSel('온도 센서나 냉난방', [['', '없음'], ...sen('temperature', 'climate')], r.temp || A.t || '', (v) => air('t', v)), this.fSel('습도 센서', [['', '없음'], ...sen('humidity')], A.h || '', (v) => air('h', v)), this.fSel('초미세먼지 센서', [['', '없음'], ...sen('pm25')], A.pm || '', (v) => air('pm', v)));
    a(h$('hr'), this.btn('네모 하나 더 붙이기 (ㄱ자 방)', '', () => this.setTool({ k: 'room', to: s.i }, `${r.name}에 붙일 네모를 그리세요`)), this.dBtn(r.rects.length > 1 ? '고른 네모 지우기' : '방 지우기'));
  }
  s_wall(a, d, s) { const b = d.plan.base[s.i]; a(h$('h3', '', '벽'), h$('p', '', `길이 ${Math.max(b[2] - b[0], b[3] - b[1]).toFixed(2)}m, 두께 ${Math.min(b[2] - b[0], b[3] - b[1]).toFixed(2)}m. 끌어서 옮기고 끝의 점을 끌어 늘립니다.`), this.dBtn('벽 지우기')); }
  t_open(a, d, t) {
    a(h$('h3', '', '문·창문')); if (!d.walls.length) { a(h$('p', '', '먼저 방을 그려 주세요. 벽이 있어야 문과 창문을 낼 수 있습니다.'), this.btn('방 그리러 가기', 'p', () => { this.tab = 'room'; this.setTool({ k: 'room' }); })); return; }
    a(h$('p', '', '종류를 고르고 벽을 누르세요. 놓은 뒤에는 벽을 따라 끌어 옮길 수 있습니다.')); const w = h$('div', 'wr'); for (const [k, [n]] of Object.entries(OPENS)) w.append(this.btn(n, t?.o === k ? 'on' : '', () => this.setTool(t?.o === k ? null : { k: 'open', o: k }))); a(w); if (this.bad?.size) a(h$('p', 'er', `벽에서 떨어진 문이나 창문이 ${this.bad.size}개 있습니다(빨간색). 벽으로 끌어 옮기거나 지우세요. 그대로 두면 저장할 때 빠집니다.`));
  }
  s_open(a, d, s) {
    const o = this.opens().find((q) => q.t === s.t && q.i === s.i), ver = o.b[3] - o.b[1] > o.b[2] - o.b[0], ax = ver ? 1 : 0, w = r3(o.b[ax + 2] - o.b[ax]), sw = (v) => this.edit(() => { const [lo, hi] = run(this.solid(), o.b, ver), c = (o.b[ax] + o.b[ax + 2]) / 2, n = Math.min(v, hi - lo), b = [...o.b]; b[ax] = r3(clamp(c - n / 2, lo, hi - n)); b[ax + 2] = r3(b[ax] + n); this.setO(o, b); }, true);
    a(h$('h3', '', { win: '창문', door: '문', pass: '뚫린 통로' }[s.t]), this.fNum('폭 (m)', w, sw, 0.4, 8));
    const CH = d.height || 2.3; if (s.t === 'win') { const q = d.windows[s.i], top = r3(Math.min(q[7]?.t || CH - 0.12, CH)), opt = (k, v) => this.edit(() => { while (q.length < 7) q.push(q.length === 5 ? [0.5] : null); const o = { ...(q[7] || {}) }; v == null ? delete o[k] : (o[k] = v); if (Object.keys(o).length) q[7] = o; else { q.length = 7; if (q[6] == null) q.length = 6; } }); a(this.fNum('바닥에서 창틀까지 높이 (m)', q[4] ?? 0.06, (v) => this.edit(() => { q[4] = Math.min(v, top - 0.2); }), 0, CH - 0.3), this.fNum('바닥에서 창문 윗단까지 높이 (m)', top, (v) => opt('t', Math.abs(v - (CH - 0.12)) < 0.002 ? null : Math.max(v, (q[4] ?? 0.06) + 0.2)), 0.3, CH), this.fCol('창틀 색', q[7]?.c, '#f6f6f3', (v) => opt('c', v)), this.fSel('창짝 수', [['1', '1짝'], ['2', '2짝'], ['3', '3짝'], ['4', '4짝']], Array.isArray(q[5]) ? String(q[5].length + 1) : '2', (v) => this.edit(() => { q[5] = Array.from({ length: v - 1 }, (_, i) => r3((i + 1) / v)); }))); }
    if (s.t === 'pass') { const q = d.plan.pass[s.i]; a(this.fNum('통로 높이 (m)', q[4] || CH, (v) => this.edit(() => { v >= CH - 0.01 ? (q.length = 4) : (q[4] = v); }), 1, CH), h$('p', '', '천장보다 낮게 하면 위쪽에 벽이 생깁니다.')); } if (s.t === 'door') { const f = d.furniture[s.i], up = (k, x) => this.edit(() => { x == null || x === 0 ? delete f[k] : (f[k] = x); }); a(this.fNum('문 높이 (m)', f.dh || 2.1, (x) => up('dh', x), 1.2, CH)); if (f.k === 'leaf') a(this.fNum('문턱 높이 (cm)', Math.round((f.sill || 0) * 1000) / 10, (x) => up('sill', r3(x / 100)), 0, 30, 0.5), this.fCol('문 색', f.c, '#f6f5f1', (x) => up('c', x)), this.fCol('문틀 색', f.fc, f.c || '#f6f5f1', (x) => up('fc', x))); if (f.k === 'leaf' && f.hinge !== 'both') a(this.btn('경첩 반대로', '', () => this.edit(() => { f.hinge = -f.hinge; })), this.btn('반대쪽으로 열리게', '', () => this.edit(() => { f.s = -f.s; const c = [(o.b[0] + o.b[2]) / 2, (o.b[1] + o.b[3]) / 2], r = ver ? this.rAt(f.s > 0 ? o.b[2] + 0.2 : o.b[0] - 0.2, c[1]) : this.rAt(c[0], f.s > 0 ? o.b[3] + 0.2 : o.b[1] - 0.2); if (r) f.room = r.id; }))); }
    a(this.dBtn('지우기'));
  }
  area(e) { const h = this.hs, r = h?.entities?.[e], A = r?.area_id || h?.devices?.[r?.device_id]?.area_id; return h?.areas?.[A]?.name || ''; }
  t_dev(a, d, t) {
    a(h$('h3', '', '기기')); if (!d.rooms.length) { a(h$('p', '', '먼저 방을 그려 주세요.')); return; } if (t) { a(h$('p', '', `${this.nm(t.e)}을(를) 놓을 자리를 도면에서 누르세요.`), this.stop(), h$('hr')); }
    const i = h$('input'); i.type = 'search'; i.placeholder = '이름이나 방으로 찾기'; i.value = this.q; i.setAttribute('aria-label', '기기 찾기'); const w = h$('div', 'wr'), L = h$('div', 'ls'), put = new Set(d.devices.map((v) => v.e)), R = this.hs?.entities || {}, all = Object.keys(this.hs?.states || {}).filter((e) => KINDS[dom(e)] && !R[e]?.hidden && !R[e]?.entity_category);
    const ks = [['', '전체'], ...Object.keys(KINDS).filter((k) => all.some((e) => dom(e) === k)).map((k) => [k, KINDS[k][0]])]; for (const [k, n] of ks) w.append(this.btn(n, this.kd === k ? 'on' : '', () => { this.kd = k; this.side(); }));
    const fill = () => { const q = this.q.toLowerCase().split(/\s+/).filter(Boolean), M = all.filter((e) => (!this.kd || dom(e) === this.kd) && q.every((x) => `${this.nm(e)} ${this.area(e)} ${e}`.toLowerCase().includes(x))).sort((x, y) => put.has(x) - put.has(y) || (dom(x) === 'switch') - (dom(y) === 'switch') || (this.area(x) || '힣').localeCompare(this.area(y) || '힣') || KO.indexOf(dom(x)) - KO.indexOf(dom(y)) || this.nm(x).localeCompare(this.nm(y))); L.replaceChildren(...M.slice(0, 200).map((e) => { const b = this.btn('', t?.e === e ? 'on' : '', () => { const j = d.devices.findIndex((v) => v.e === e); j >= 0 ? this.pick({ t: 'dev', i: j, n: 0 }) : this.setTool({ k: 'dev', e }); }, KINDS[dom(e)][1]), s = h$('span', '', this.nm(e)); s.append(h$('small', '', this.area(e) || e)); b.append(s); b.setAttribute('aria-label', this.nm(e)); if (put.has(e)) b.append(h$('span', 'ck1', '놓음')); return b; })); if (!M.length) L.append(h$('p', '', '찾는 기기가 없습니다')); if (M.length > 200) L.append(h$('p', '', `${M.length - 200}개가 더 있습니다. 이름으로 찾아 주세요.`)); };
    i.oninput = () => { this.q = i.value; fill(); }; fill(); a(i, w, L);
  }
  s_dev(a, d, s) {
    const v = d.devices[s.i], D = dom(v.e), up = (fn) => this.edit(() => fn(v)); a(h$('h3', '', v.n || this.nm(v.e)), h$('p', '', `${this.nm(v.e)}${this.hs && !this.hs.states[v.e] ? ' (지금 HA에 없는 기기입니다)' : ''}`), this.fTxt('화면에 보일 이름', v.n, (x) => up(() => { v.n = x || this.nm(v.e); })), this.fSel('방', d.rooms.map((r) => [r.id, r.name]), v.r, (x) => up(() => { v.r = x; })));
    if (!v.p) { a(h$('p', '', '이 기기는 목록에만 나오고 도면에는 위치가 없습니다.'), this.dBtn('기기 빼기')); return; }
    const CH = d.height || 2.3, L = D === 'light', S = v.strip; if (S) { const len = r3(Math.hypot(S[2] - S[0], S[3] - S[1])), ver = Math.abs(S[3] - S[1]) > Math.abs(S[2] - S[0]), put = (n, vt) => { const cx = (S[0] + S[2]) / 2, cz = (S[1] + S[3]) / 2; Object.assign(S, vt ? [r3(cx), r3(cz - n / 2), r3(cx), r3(cz + n / 2)] : [r3(cx - n / 2), r3(cz), r3(cx + n / 2), r3(cz)]); };
      a(this.fNum('바닥에서 높이 (m)', S[4], (x) => up(() => { S[4] = x; if (v.p.length > 2) v.p[2] = x; }), 0, CH), this.row(this.fNum('띠 길이 (m)', len, (x) => up(() => put(x, ver)), 0.1, 12), this.btn(ver ? '가로로 놓기' : '세로로 놓기', '', () => up(() => put(len, !ver)))), this.btn('띠 조명 아님', '', () => up(() => { v.p[2] = S[4]; delete v.strip; }))); }
    else if (L && v.p[2] == null) a(h$('p', '', '천장에 붙어 있습니다.')); else a(this.fNum('바닥에서 높이 (m)', v.p[2] ?? 1, (x) => up(() => { v.p[2] = x; }), 0, CH));
    if (L && !S) { const H = h$('div', 'wr'); for (const [n, z] of [['천장', null], ['스탠드', 1.3], ['낮은 곳', 0.3]]) H.append(this.btn(n, (z === null ? v.p[2] == null : v.p[2] === z) ? 'on' : '', () => up(() => { if (z === null) v.p.length = 2; else v.p[2] = z; }))); H.append(this.btn('띠 조명(간접등)', '', () => up(() => { const y = v.p[2] ?? CH - 0.15; delete v.pts; v.strip = [r3(v.p[0] - 1), v.p[1], r3(v.p[0] + 1), v.p[1], y]; }))); a(H, h$('p', '', v.pts ? `등 ${v.pts.length}개가 함께 켜집니다. 점을 눌러 옮기거나 지울 수 있습니다.` : '한 스위치로 등이 여러 개 켜지면 자리를 더 찍어 주세요.'), this.btn('등 자리 더 찍기', '', () => { this.tool = { k: 'pts', i: s.i }; this.say = ''; this.all(); })); }
    if (L) a(this.fChk('밝기 조절', v.dim, (x) => up(() => { x ? (v.dim = true) : delete v.dim; })));
    if (this.tool?.k === 'pts') a(this.btn('다 찍었습니다', 'p', () => this.setTool(null))); if (D === 'climate') a(this.fChk('보일러(난방용)', v.boiler, (x) => up(() => { x ? (v.boiler = true) : delete v.boiler; }))); a(this.fChk('누르면 한 번 더 확인', v.confirm, (x) => up(() => { x ? (v.confirm = true) : delete v.confirm; })), this.dBtn(s.n > 0 && v.pts?.length > 1 ? '고른 등 자리 지우기' : '기기 빼기'));
  }
  t_fur(a, d, t) {
    a(h$('h3', '', '가구·가전·소품')); if (!d.rooms.length) { a(h$('p', '', '먼저 방을 그려 주세요.')); return; } if (!AS) { a(h$('p', '', '목록을 불러오고 있습니다. 계속 안 나오면 새로 고쳐 주세요.')); loadAs().then(() => AS && this.dg && this.tab === 'fur' && this.side()); return; }
    const i = h$('input'); i.type = 'search'; i.placeholder = '이름으로 찾기 (예: 소파, 센서)'; i.value = this.fq || ''; i.setAttribute('aria-label', '가구 찾기'); const w = h$('div', 'wr'), G = h$('div', 'as'), cs = [...new Set(AS.ITEMS.map((q) => q[0]))]; this.fc ||= cs[0]; for (const c of [...cs, '내 3D 파일']) w.append(this.btn(c, this.fc === c && !this.fq ? 'on' : '', () => { this.fc = c; this.fq = ''; this.side(); }));
    if (!this.asS) { this.asS = h$('style', '', `.as i{background-image:url(${AS.SPRITE});background-size:${AS.COLS * 100}% auto}`); this.shadowRoot.append(this.asS); } const rows = Math.ceil(AS.ITEMS.length / AS.COLS);
    const fill = () => { const q = (this.fq || '').trim(); G.replaceChildren(...AS.ITEMS.map((it, n) => [it, n]).filter(([it]) => (q ? (it[2] + it[0]).replace(/\s/g, '').includes(q.replace(/\s/g, '')) : it[0] === this.fc)).map(([it, n]) => { const b = h$('button', t?.f === it[1] ? 'on' : ''), m = h$('i'); b.type = 'button'; m.style.backgroundPosition = `${((n % AS.COLS) / (AS.COLS - 1)) * 100}% ${(Math.floor(n / AS.COLS) / (rows - 1)) * 100}%`; b.append(m, h$('span', '', it[2])); b.onclick = () => this.setTool(t?.f === it[1] ? null : { k: 'fur', f: it[1] }); return b; })); if (!G.children.length) G.append(h$('p', '', '없습니다. "상자"로 크기와 색만 맞춰 보세요.')); };
    if (this.fc === '내 3D 파일' && !this.fq) { a(i, w); return this.t_glb(a, d, t); }
    i.oninput = () => { this.fq = i.value; fill(); }; fill(); a(h$('p', '', '고르고 도면을 누르세요. 벽에 두는 것은 가까운 벽에 붙습니다.'), i, w, G);
  }
  t_glb(a, d, t) {
    const i = h$('input'); i.value = this.gu || '/local/'; i.spellcheck = false; i.autocapitalize = 'off'; const say = h$('p'); say.setAttribute('role', 'status');
    const go = async (u) => { this.gu = u; say.className = ''; say.textContent = '읽고 있습니다'; try { const q = await (await own('glb')).load(u); let n = q.n, m = Math.max(...n), k = m > 300 ? 0.001 : m > 12 ? 0.01 : m < 0.01 ? 1 : 1; n = n.map((v) => r3(Math.max(v * k, 0.005))); this.setTool({ k: 'fur', f: 'glb', g: { url: u, dm: n } }, `크기 ${n[0].toFixed(2)} × ${n[2].toFixed(2)} × ${n[1].toFixed(2)}m. 놓을 자리를 누르세요${q.tri > 100000 ? '. 모양이 복잡해 휴대폰에서는 느릴 수 있습니다' : ''}`); } catch (e) { say.className = 'er'; say.textContent = e.message; } };
    i.onkeydown = (e) => e.key === 'Enter' && go(i.value.trim()); a(h$('h3', '', '내 3D 파일 (GLB)'), h$('p', '', '1. GLB 파일을 HA의 /config/www/ 폴더에 넣습니다. 이름은 영문이 안전합니다.'), h$('p', '', '2. 아래에 /local/파일이름.glb 를 적습니다. 예: /local/chair.glb'), this.fld('파일 주소', i), this.btn('불러오기', 'p', () => go(i.value.trim())), say);
    if (t?.g) a(this.stop()); const L = [...new Set(d.furniture.filter((f) => f.k === 'glb').map((f) => f.url))]; if (L.length) { const w = h$('div', 'ls'); for (const u of L) w.append(this.btn(u.replace('/local/', ''), '', () => go(u))); a(h$('hr'), h$('p', '', '이 집에 쓴 파일'), w); } a(h$('hr'), h$('p', '', '무료 3D 모델 사이트에서 받을 때는 사용 허락(라이선스)을 확인하세요. 40MB, 삼각형 50만 개까지 되고 압축된(Draco) 파일은 안 됩니다. 움직임과 광택 무늬는 빠지고 모양과 색, 그림만 나옵니다.'));
  }
  s_fur(a, d, s) {
    const f = d.furniture[s.i], F = foot(f), GN = f.k === 'glb' && f.nm, up = (fn) => this.edit(fn), D = (n, v, ax, m) => this.fNum(n, r3(v), (x) => up(() => setDim(f, ax, x)), 0.01, m, 0.01); a(h$('h3', '', GN || F.it?.[2].replace(/ \(.*/, '') || `가구 (${f.k})`));
    a(this.row(D('폭 (m)', F.x1 - F.x0, 0, 8), D('깊이 (m)', F.z1 - F.z0, 2, 8)), this.row(...(F.it || f.h != null || f.H != null ? [D('높이 (m)', F.H, 1, 4)] : []), this.fNum('바닥에서 (m)', r3(F.y), (v) => up(() => setY(f, v)), -0.4, 4, 0.01))); if (f.k === 'tvwall') a(this.fNum('TV 폭 (m)', f.tw || 1.45, (v) => up(() => { f.tw = v; }), 0.5, 2.6));
    a(this.row(this.fNum('방향 (도)', f.r || 0, (v) => up(() => { f.r = v; }), -360, 360, 5), this.btn('90도 돌리기', '', () => up(() => { f.r = ((f.r || 0) + 90) % 360; }))));
    /* 색: 설정값 c가 있는 종류는 c를, 나머지는 원래 색을 새 색으로 바꾸는 표(tn)를 씀 */
    const df = F.it?.[3].c, P = (F.it?.[6] || []).filter((c) => c !== df?.toLowerCase()), hs = /^#[0-9a-f]{6}$/i; let n = 0; const nm = () => `색 ${++n}`; if (df || hs.test(f.c || '')) a(this.fCol(nm(), f.c, df || f.c, (v) => up(() => { f.c = v || df || f.c; }))); for (const c of P) if (!(df && c === f.c?.toLowerCase())) a(this.fCol(nm(), f.tn?.[c], c, (v) => up(() => { const t = { ...(f.tn || {}) }; v ? (t[c] = v) : delete t[c]; if (Object.keys(t).length) f.tn = t; else delete f.tn; })));
    if (f.k === 'glb') a(this.fTxt('이름', f.nm || '', (v) => up(() => { v ? (f.nm = v) : delete f.nm; })), this.fChk('폭, 깊이, 높이를 따로 바꾸기', f.free, (v) => up(() => { v ? (f.free = true) : delete f.free; })), (() => { const m = h$('p', '', f.url); own('glb').then((q) => q.load(f.url)).catch((e) => { m.className = 'er'; m.textContent = `${f.url}: ${e.message}`; }); return m; })());
    const lk = AS?.LINK[f.k]; if (lk || f.e) { const D2 = [...new Set([...(lk || []), ...(f.e ? [dom(f.e)] : [])])], L = Object.keys(this.hs?.states || {}).filter((e) => D2.includes(dom(e))).sort((x, y) => this.nm(x).localeCompare(this.nm(y))); a(this.fSel('연결할 기기 (켜지면 모양이 움직임)', [['', '없음'], ...L.map((e) => [e, `${this.nm(e)}${this.area(e) ? ` (${this.area(e)})` : ''}`])], f.e || '', (v) => up(() => { v ? (f.e = v) : delete f.e; }))); }
    a(this.btn('똑같은 것 하나 더', '', () => { up(() => { const c = clone(f); c.x = r3(c.x + 0.3); c.z = r3(c.z + 0.3); d.furniture.push(c); }); this.pick({ t: 'fur', i: this.d.furniture.length - 1 }); }), this.dBtn('가구 빼기'));
  }

  /* ── 도면 사진 ── */
  async load(f) {
    try { const b = await createImageBitmap(f), k = Math.min(1, 2200 / Math.max(b.width, b.height)), c = h$('canvas'); c.width = Math.round(b.width * k); c.height = Math.round(b.height * k); const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(b, 0, 0, c.width, c.height); this.img = { src: c.toDataURL('image/jpeg', 0.85), w: c.width, h: c.height, s: c.width / 12, op: 0.6 }; this.say = ''; this.saveI(); this.fitI(); this.all(); } catch { this.say = '이 파일은 열 수 없습니다. PDF나 CAD 도면은 화면을 캡처해 JPG나 PNG로 골라 주세요'; this.all(); }
  }
  saveI() { const o = this.img; idb('readwrite', (s) => s.put(o, this.ik)); }
  fitI() { if (!this.d.rooms.length) this.fitV(); }
  turn() { const o = this.img, i = new Image(); i.onload = () => { const c = h$('canvas'); c.width = o.h; c.height = o.w; const g = c.getContext('2d'); g.translate(o.h, 0); g.rotate(Math.PI / 2); g.drawImage(i, 0, 0); Object.assign(o, { src: c.toDataURL('image/jpeg', 0.85), w: c.width, h: c.height }); this.saveI(); this.fitI(); this.all(); }; i.src = o.src; }

  /* ── 그리기 ── */
  draw() {
    if (!this.dg || !this.v || !this.W) return; const d = this.d, v = this.v, S = v.s, X = (x) => ((x - v.x) * S).toFixed(1), Z = (z) => ((z - v.z) * S).toFixed(1), L = (n) => (n * S).toFixed(1), T = this.tab, s = this.sel, o = [], is = (t, i) => s && s.t === t && s.i === i, bx = (b, at) => `<rect x="${X(b[0])}" y="${Z(b[1])}" width="${L(b[2] - b[0])}" height="${L(b[3] - b[1])}" ${at}/>`, PC = 'var(--pc)', no = 'pointer-events="none"';
    const im = this.img; if (im) o.push(`<image href="${im.src}" x="${X(0)}" y="${Z(0)}" width="${L(im.w / im.s)}" height="${L(im.h / im.s)}" opacity="${im.op}" preserveAspectRatio="none" ${no}/>`);
    { const st = S > 26 ? 1 : 5, G = []; for (let x = Math.ceil(v.x / st) * st; x < v.x + this.W / S; x += st) G.push(`M${X(x)} 0V${this.H}`); for (let z = Math.ceil(v.z / st) * st; z < v.z + this.H / S; z += st) G.push(`M0 ${Z(z)}H${this.W}`); o.push(`<path d="${G.join('')}" stroke="var(--ln)" stroke-width="1" opacity=".55" fill="none" ${no}/>`); }
    const rf = im && (T === 'room' || T === 'plan') ? 0.28 : 0.85; d.rooms.forEach((r, i) => r.rects.forEach((q, n) => { const on = is('room', i); o.push(bx(q, `fill="${on ? PC : 'var(--bg)'}" fill-opacity="${on ? 0.28 : rf}" stroke="${on ? PC : 'var(--t2)'}" stroke-width="${on ? 2 : 1}" ${T === 'room' ? `data-s="room:${i}:${n}" style="cursor:${on ? 'move' : 'pointer'}"` : no}`)); }));
    const wl = !d.plan.auto && T === 'room'; for (const b of d.walls) o.push(bx(b, `fill="var(--tx)" fill-opacity=".8" ${no}`)); if (wl) d.plan.base.forEach((b, i) => { const p = Math.max(0, 14 / S - Math.min(b[2] - b[0], b[3] - b[1])) / 2, w = b[2] - b[0] < b[3] - b[1]; o.push(bx(w ? [b[0] - p, b[1], b[2] + p, b[3]] : [b[0], b[1] - p, b[2], b[3] + p], `fill="${is('wall', i) ? PC : 'transparent'}" fill-opacity=".6" data-s="wall:${i}" style="cursor:pointer"`)); });
    for (const q of this.opens()) {
      const b = q.b, ver = b[3] - b[1] > b[2] - b[0], on = is(q.t, q.i), bad = this.bad?.has(q.t + q.i), c = bad ? 'var(--er)' : on ? PC : q.t === 'win' ? '#4aa3df' : q.t === 'door' ? '#c98a3b' : 'var(--t2)'; if (q.t === 'win') { const m = ver ? (b[0] + b[2]) / 2 : (b[1] + b[3]) / 2; o.push(bx(b, `fill="var(--bg)" stroke="${c}" stroke-width="${on ? 3 : 2}" ${no}`), ver ? `<path d="M${X(m)} ${Z(b[1])}V${Z(b[3])}" stroke="${c}" stroke-width="1.5" ${no}/>` : `<path d="M${X(b[0])} ${Z(m)}H${X(b[2])}" stroke="${c}" stroke-width="1.5" ${no}/>`); } else o.push(bx(b, `fill="var(--bg)" stroke="${c}" stroke-width="${on ? 3 : 1.5}" ${q.t === 'pass' ? 'stroke-dasharray="4 3"' : ''} ${no}`));
      if (q.t === 'door') { const f = d.furniture[q.i], w = ver ? b[3] - b[1] : b[2] - b[0], hg = typeof f.hinge === 'number' ? f.hinge : 1; if (f.k === 'leaf') { const sg = f.s || 1, u0 = hg > 0 ? (ver ? b[3] : b[2]) : ver ? b[1] : b[0], u1 = u0 - hg * w, e = sg > 0 ? (ver ? b[2] : b[3]) : ver ? b[0] : b[1], P = (u, n) => (ver ? [X(n), Z(u)] : [X(u), Z(n)]).join(' '); o.push(`<path d="M${P(u0, e)}L${P(u0, e + sg * w)}A${L(w)} ${L(w)} 0 0 ${(ver ? -1 : 1) * hg * sg > 0 ? 0 : 1} ${P(u1, e)}" fill="none" stroke="${c}" stroke-width="1.5" ${no}/>`); } }
      if (T === 'open') { const p = Math.max(0, 30 / S - (ver ? b[2] - b[0] : b[3] - b[1])) / 2; o.push(bx(ver ? [b[0] - p, b[1], b[2] + p, b[3]] : [b[0], b[1] - p, b[2], b[3] + p], `fill="transparent" data-s="${q.t}:${q.i}" style="cursor:pointer"`)); }
    }
    d.furniture.forEach((f, i) => { if (f.o) return; const t = T === 'fur'; if (!t && T !== 'dev' && T !== 'open') return; const F = foot(f), w = F.x1 - F.x0, dp = F.z1 - F.z0, on = is('fur', i), p = Math.max(0, 24 / S - Math.min(w, dp)) / 2; o.push(`<g transform="translate(${X(f.x)} ${Z(f.z)}) rotate(${-(f.r || 0)})" ${t ? '' : 'opacity=".35" ' + no}><rect x="${L(F.x0)}" y="${L(F.z0)}" width="${L(w)}" height="${L(dp)}" rx="${Math.min(3, dp * S / 3).toFixed(1)}" fill="${on ? PC : '#8b7b66'}" fill-opacity="${on ? 0.35 : 0.3}" stroke="${on ? PC : '#a18f76'}" stroke-width="${on ? 2 : 1}"/><path d="M${L(-Math.min(w, 0.3) / 2)} ${L(F.z1)}h${L(Math.min(w, 0.3))}" stroke="${on ? PC : '#a18f76'}" stroke-width="${dp * S > 14 ? 4 : 2}"/>${t ? `<rect x="${L(F.x0 - p)}" y="${L(F.z0 - p)}" width="${L(w + p * 2)}" height="${L(dp + p * 2)}" fill="transparent" data-s="fur:${i}" style="cursor:move"/>` : ''}</g>`); if (t && F.it && Math.max(w, dp) * S > 34) o.push(`<text x="${X(f.x)}" y="${Z(f.z)}" dy=".35em" text-anchor="middle" font-size="11" fill="var(--tx)" ${no}>${esc(F.it[2].replace(/ \(.*/, ''))}</text>`); });
    d.rooms.forEach((r, i) => { const q = r.rects.reduce((a, b) => ((b[2] - b[0]) * (b[3] - b[1]) > (a[2] - a[0]) * (a[3] - a[1]) ? b : a), r.rects[0]); if (!q || (q[2] - q[0]) * S < 34) return; const c = X((q[0] + q[2]) / 2), t = T === 'dev' || T === 'fur', y = t ? (+Z(q[1]) + 16).toFixed(1) : Z((q[1] + q[3]) / 2); o.push(`<text x="${c}" y="${y}" text-anchor="middle" font-size="13" font-weight="500" fill="var(--tx)" ${t ? 'opacity=".7"' : ''} ${no}>${esc(r.name)}</text>`); if (!t && (q[2] - q[0]) * S > 80) o.push(`<text x="${c}" y="${(+y + 16).toFixed(1)}" text-anchor="middle" font-size="11" fill="var(--t2)" ${no}>${(q[2] - q[0]).toFixed(2)} × ${(q[3] - q[1]).toFixed(2)}m</text>`); });
    if (T === 'dev') d.devices.forEach((q, i) => { if (!q.p) return; const on = is('dev', i), P = q.pts || [q.p], C = { light: '#e8a33d', climate: '#e0663f', fan: '#4aa3df', vacuum: '#58b06c' }[dom(q.e)] || '#9a8fd0'; if (on && P.length > 1) o.push(`<path d="M${P.map((p) => X(p[0]) + ' ' + Z(p[1])).join('L')}" stroke="${PC}" stroke-dasharray="3 3" fill="none" ${no}/>`); if (q.strip) { const k = q.strip; o.push(`<path d="M${X(k[0])} ${Z(k[1])}L${X(k[2])} ${Z(k[3])}" stroke="${on ? PC : C}" stroke-width="4" stroke-linecap="round" opacity=".7" ${no}/>`); } P.forEach((p, n) => { const h = on && (!s.n || s.n === n + 1); o.push(`<circle cx="${X(p[0])}" cy="${Z(p[1])}" r="${h ? 9 : 7}" fill="${C}" stroke="${on ? PC : 'var(--bg)'}" stroke-width="${on ? 3 : 2}" ${no}/><circle cx="${X(p[0])}" cy="${Z(p[1])}" r="17" fill="transparent" data-s="dev:${i}:${q.pts ? n + 1 : 0}" style="cursor:move"/>`); }); if (on || S > 55) o.push(`<text x="${X(P[0][0])}" y="${(+Z(P[0][1]) + 21).toFixed(1)}" text-anchor="middle" font-size="11" fill="var(--tx)" stroke="var(--bg)" stroke-width="3" paint-order="stroke" ${no}>${esc(q.n)}</text>`); });
    /* 고른 것의 손잡이 */
    const hd = (x, z, h, cu) => o.push(`<rect x="${(x - 6).toFixed(1)}" y="${(z - 6).toFixed(1)}" width="12" height="12" rx="3" fill="var(--bg)" stroke="${PC}" stroke-width="2" ${no}/><rect x="${(x - 15).toFixed(1)}" y="${(z - 15).toFixed(1)}" width="30" height="30" fill="transparent" data-h="${h}" style="cursor:${cu}"/>`);
    if (s && !this.tool) { const q = s.t === 'room' ? d.rooms[s.i]?.rects[s.n] : s.t === 'wall' ? d.plan.base?.[s.i] : null; if (q) { const [a, b, c, e] = [+X(q[0]), +Z(q[1]), +X(q[2]), +Z(q[3])], mx = (a + c) / 2, mz = (b + e) / 2; if (s.t === 'room' || c - a > e - b) { hd(a, mz, 'l', 'ew-resize'); hd(c, mz, 'r', 'ew-resize'); } if (s.t === 'room' || c - a <= e - b) { hd(mx, b, 't', 'ns-resize'); hd(mx, e, 'b', 'ns-resize'); } if (s.t === 'room') { hd(a, b, 'lt', 'nwse-resize'); hd(c, e, 'rb', 'nwse-resize'); hd(c, b, 'rt', 'nesw-resize'); hd(a, e, 'lb', 'nesw-resize'); } } const w = /^(win|door|pass)$/.test(s.t) && this.opens().find((k) => k.t === s.t && k.i === s.i); if (w) { const b = w.b, ver = b[3] - b[1] > b[2] - b[0], mx = (b[0] + b[2]) / 2, mz = (b[1] + b[3]) / 2; if (ver) { hd(+X(mx), +Z(b[1]), 'a', 'ns-resize'); hd(+X(mx), +Z(b[3]), 'z', 'ns-resize'); } else { hd(+X(b[0]), +Z(mz), 'a', 'ew-resize'); hd(+X(b[2]), +Z(mz), 'z', 'ew-resize'); } }
      if (s.t === 'fur' && d.furniture[s.i]) { const f = d.furniture[s.i], F = foot(f), a = ((f.r || 0) * Math.PI) / 180, P = (x, z) => [+X(f.x + x * Math.cos(a) + z * Math.sin(a)), +Z(f.z - x * Math.sin(a) + z * Math.cos(a))], r = P(0, F.z1 + 30 / S); o.push(`<path d="M${P(0, F.z1).join(' ')}L${r.join(' ')}" stroke="${PC}" stroke-width="2" ${no}/>`); hd(...r, 'rot', 'grab'); hd(...P(F.x1 + 6 / S, 0), 'w', 'pointer'); hd(...P(0, F.z0 - 6 / S), 'd', 'pointer'); } }
    const g = this.g; if (g?.k === 'new') { const b = [Math.min(g.a[0], g.b[0]), Math.min(g.a[1], g.b[1]), Math.max(g.a[0], g.b[0]), Math.max(g.a[1], g.b[1])]; o.push(bx(b, `fill="${PC}" fill-opacity=".25" stroke="${PC}" stroke-width="2" ${no}`), `<text x="${X((b[0] + b[2]) / 2)}" y="${Z((b[1] + b[3]) / 2)}" text-anchor="middle" font-size="14" font-weight="500" fill="var(--tx)" stroke="var(--bg)" stroke-width="3" paint-order="stroke" ${no}>${(b[2] - b[0]).toFixed(2)} × ${(b[3] - b[1]).toFixed(2)}m</text>`); }
    const t = this.tool; if (t?.k === 'len' && t.a) { const b = t.b || t.a; o.push(`<path d="M${X(t.a[0])} ${Z(t.a[1])}L${X(b[0])} ${Z(b[1])}" stroke="var(--er)" stroke-width="3" ${no}/>`, ...[t.a, b].map((p) => `<circle cx="${X(p[0])}" cy="${Z(p[1])}" r="6" fill="var(--er)" ${no}/>`)); }
    this.sv.innerHTML = o.join('');
  }

  /* ── 3D로 보기: 지금 그린 집을 실제 카드로 띄움. 기기는 움직이지 않음 ── */
  safe() { const h = this.hs; return h && { ...h, callService: async () => ({}), callWS: (q) => (/^(call_service|frontend\/set_user_data)$/.test(q.type) ? Promise.resolve({}) : h.callWS(q)) }; }
  prev(on = !this.v3) {
    if (!on) { if (!this.v3) return; this.v3.parentNode?.remove(); clearTimeout(this.v3.v?.dt); this.v3.v?.teardown?.(); this.v3 = null; this.pB?.classList.remove('on'); return; }
    const w = h$('div', 'v3'), c = document.createElement('home-dashboard-3d'), H = this.mp.getBoundingClientRect().height; w.style.setProperty('--header-height', `calc(100dvh - ${H}px)`); try { c.setConfig({ ...this.out(), type: 'custom:home-dashboard-3d' }); } catch (e) { this.say = '3D로 띄우지 못했습니다: ' + e.message; return this.all(); } c.hass = this.safe(); w.append(c, h$('div', 'no', '미리보기입니다. 눌러도 실제 기기는 움직이지 않습니다')); this.mp.append(w); this.v3 = c; this.pB.classList.add('on');
  }
}
if (!customElements.get('home-dashboard-3d-editor')) customElements.define('home-dashboard-3d-editor', Home3dEditor);
export { roomWalls, carve, fit, run };
