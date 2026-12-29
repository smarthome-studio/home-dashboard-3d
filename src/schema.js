/* ── 설정의 형식. 카드(YAML로 직접 넣은 것도 포함)와 편집 화면(AI·백업 붙여넣기)이 똑같이 이것 하나만 씀 ──
   여기 적힌 것만 통과합니다. 새 속성은 이 표에 먼저 적어야 카드에 들어옵니다. (AI-GUIDE.md의 설명과 맞출 것) */
const SC = (() => {
  const ID = /^[a-z_]+\.[a-z0-9_]+$/, HEX = /^#[0-9a-f]{3,8}$/i, NO = /^(__proto__|constructor|prototype)$/, ob = (v) => v !== null && typeof v === 'object' && !Array.isArray(v), X = undefined;
  const DOM = ['light', 'climate', 'humidifier', 'fan', 'cover', 'media_player', 'switch', 'vacuum', 'sensor', 'binary_sensor', 'lock', 'camera'];
  /* 값의 종류. 맞으면 다듬은 값, 틀리면 undefined */
  const str = (n = 80) => (v) => (typeof v === 'string' || typeof v === 'number' ? String(v).replace(/[\p{C}\p{Zl}\p{Zp}]+/gu, ' ').trim().slice(0, n) : X);
  const num = (a, b) => (v) => { const x = typeof v === 'string' && v.trim() ? +v : v; return Number.isFinite(x) ? Math.min(b, Math.max(a, x)) : X; }, pos = num(-500, 500);
  const bool = (v) => (typeof v === 'boolean' ? v : X), one = (...L) => (v) => (L.includes(v) ? v : X), re = (r, n = 200) => (v) => (typeof v === 'string' && v.length <= n && r.test(v) ? v : X), ent = (...D) => (v) => (typeof v === 'string' && ID.test(v) && (!D.length || D.includes(v.split('.')[0])) ? v : X);
  const list = (f, n = 500) => (v) => (Array.isArray(v) ? v.slice(0, n).map((q) => f(q)).filter((q) => q !== X) : X), tup = (...F) => (v) => { if (!Array.isArray(v) || v.length < F.length) return X; const r = F.map((f, i) => f(v[i])); return r.includes(X) ? X : r; };
  const icon = re(/^[a-z0-9-]+:[a-z0-9-]+$/i, 60), id = (v) => { const s = str(60)(v); return s && !NO.test(s) ? s : X; }, color = re(/^(#[0-9a-f]{3,8}|[a-z]{3,20})$/i, 20), many = (f) => (v) => (Array.isArray(v) ? list(f, 20)(v) : f(v));
  const map = (f, n = 200) => (v) => (ob(v) ? Object.fromEntries(Object.entries(v).slice(0, n).map(([k, q]) => [id(k), f(q)]).filter(([k, q]) => k && q !== X)) : X);
  /* 가구마다 다른 잔 속성: 이름은 자유, 값은 작은 수·짧은 글·참거짓과 그 묶음만 */
  const any = (v, d = 0) => (typeof v === 'number' || typeof v === 'boolean' ? (v === true || v === false ? v : num(-50, 50)(v)) : typeof v === 'string' ? str(200)(v) : d > 2 ? X : Array.isArray(v) ? v.slice(0, 40).map((q) => (q === null ? null : any(q, d + 1))).filter((q) => q !== X) : ob(v) ? map((q) => any(q, d + 1), 40)(v) : X);
  const url = (v) => (typeof v === 'string' && v.length <= 300 && /^\/(local|api\/image\/serve)\/[^\\%\p{C}]+$/u.test(v) && !/\/\.{1,2}(\/|$)/.test(v) ? v : X);

  const cut = (v, w, h) => { if (!ob(v)) return X; const o = {}; for (const k of ['nw', 'ne', 'se', 'sw']) { const c = v[k]; if (!Array.isArray(c) || !Number.isFinite(c[0]) || !Number.isFinite(c[1])) continue; o[k] = [Math.min(w, Math.max(0, c[0])), Math.min(h, Math.max(0, c[1])), ...(c[2] === 'win' || c[2] === 'big' ? [c[2]] : [])]; } return Object.keys(o).length ? o : X; };
  const box = (v) => { const q = Array.isArray(v) && v.length >= 4 ? v.slice(0, 4).map(pos) : []; return q.length === 4 && !q.includes(X) && q[2] > q[0] && q[3] > q[1] ? q : X; };
  const rect = (v) => { const q = box(v); if (!q) return X; const f = str(20)(v[4]) ?? null, y = num(-1, 1)(v[5]) ?? 0, c = cut(v[6], q[2] - q[0], q[3] - q[1]); return c ? [...q, f, y, c] : v[5] != null ? [...q, f, y] : v[4] != null ? [...q, f] : q; };
  const WIN = { t: num(0, 6), c: color, e: ent('binary_sensor', 'cover') };
  const win = (v) => { const q = box(v); if (!q) return X; const r = [...q]; if (v.length > 4) r.push(num(0, 5)(v[4]) ?? 0.9); if (v.length > 5) r.push(v[5] == null ? v[5] : tup()(v[5]) && v[5].length < 8 && v[5].every(Number.isFinite) ? v[5].map(num(0, 1)) : [0.5]); if (v.length > 6) r.push(v[6] === null ? null : any(v[6]) ?? null); if (v.length > 7) { const o = ob(v[7]) ? Object.fromEntries(Object.entries(WIN).map(([k, f]) => [k, f(v[7][k])]).filter(([, x]) => x !== X)) : null; r.push(o); } return r; };

  const ROOM = { id, name: str(), short: str(20), icon, rects: list(rect, 60), group: id, focus: list(box, 20), temp: ent(), presence: ent(), floor: str(20), small: bool, wall: color, color, wt: str(20), label: tup(pos, pos) };
  const DEV = { e: ent(...DOM), r: id, n: str(), p: (v) => tup(pos, pos, num(-1, 12))(v) ?? tup(pos, pos)(v), i: icon, s: str(20), pts: list(tup(pos, pos), 60), strip: tup(pos, pos, pos, pos, num(-1, 12)), dim: bool, ct: tup(num(1000, 12000), num(1000, 12000)), pw: num(0, 5), boiler: bool, confirm: bool, modes: list(str(30), 20), steps: num(1, 20), show: one('home', 'event', 'off'), ev: many(ent()) };
  const FUR = { k: re(/^[a-zA-Z0-9]{1,20}$/), x: pos, z: pos, r: num(-3600, 3600), room: id, e: (v) => (ob(v) ? map(ent(), 20)(v) : ent()(v)), w: num(0.005, 12), d: num(0.005, 12), h: num(0.005, 6), H: num(0.005, 6), y: num(-5, 12), gy: num(-5, 12), n: num(1, 20), dr: num(0, 20), sc: tup(num(0.05, 20), num(0.05, 20), num(0.05, 20)), dm: tup(num(0.005, 20), num(0.005, 20), num(0.005, 20)), nm: str(), c: str(40), fc: str(40), tn: map(str(40), 60), url, img: url, o: box, hinge: (v) => (v === 'both' ? v : num(-1, 1)(v)), s: any, dh: num(0.3, 6), sill: num(0, 6) };
  const ROW = { e: ent(), n: str(), k: X }, rows = (o) => list((v) => { const q = obj(o, v); return q.e && q.n !== X ? q : X; }, 60);
  const INFO = { air: map((v) => (ob(v) ? obj({ t: ent(), h: ent(), pm: ent(), co2: ent(), ts: ent() }, v) : X)), tab: list(re(/^[\w-]{1,20}$/), 30), wx: map((v) => ent()(v)), people: rows(ROW), mart: rows(ROW), bat: (v) => (ob(v) ? obj({ hide: list(ent(), 500) }, v) : X), sys: list((v) => { if (!ob(v)) return X; const q = obj({ id: (i) => (typeof i === 'string' && /^[\w-]{1,20}$/.test(i) && !NO.test(i) ? i : X), t: str(), i: icon, r: rows(ROW) }, v); return q.t && q.r?.length ? q : X; }, 30) };
  const THEME = { preset: one('gray', 'black', 'green', 'brown', 'light', 'cream', 'ha'), opacity: num(0, 100), ...Object.fromEntries(['bg', 'panel', 'chip', 'ac', 'on', 'tx'].map((k) => [k, re(/^#[0-9a-f]{6}$/i)])) };
  const TOP = { type: str(60), weather: ent('weather'), height: num(2, 4), wall: color, outer: color, face: num(-360, 360), floor: str(20), check: bool, touch: one('3d'), cam: one('still'), preview: bool, edit: bool, start: bool };
  const HASS = /^(view_layout|grid_options|layout_options|visibility)$/; /* HA가 쓰는 자리. 카드는 읽지 않음 */

  let W = [], at = ''; const say = (t) => { if (W.length < 200) W.push(t); };
  function obj(S, v, free) { const o = {}; for (const [k, q] of Object.entries(v)) { if (NO.test(k) || q == null) continue; const f = S[k]; if (!f && !free) { say(`${at}의 "${str(30)(k)}"은 쓰지 않는 속성이라 뺐습니다`); continue; } const x = (f || any)(q); if (x === X) say(`${at}의 ${str(30)(k)} 값이 틀려 뺐습니다`); else { o[k] = x; if (f && typeof x === 'number' && Number.isFinite(q) && x !== q) say(`${at}의 ${k}가 너무 크거나 작아 ${x}로 바꿨습니다`); } } return o; }
  /* 설정 하나를 받아 {c: 걸러진 새 설정, er: 빠진 덩어리, wa: 고친 것}. 원본은 건드리지 않음 */
  const norm = (c) => {
    W = []; const er = [], bad = (t) => { if (er.length < 50) er.push(t); }; if (!ob(c)) return { c: null, er: ['설정이 아닙니다. AI가 준 코드 부분만 붙여 넣으세요'], wa: [] }; if (Array.isArray(c.cards) || Array.isArray(c.views)) return { c: null, er: ['대시보드 전체입니다. rooms로 시작하는 카드 설정만 넣으세요'], wa: [] };
    const all = (k, n, f) => { const v = c[k]; if (v == null) return []; if (!Array.isArray(v)) { bad(`${k}가 목록이 아닙니다`); return []; } if (v.length > n) bad(`${k}가 ${n}개를 넘어 나머지를 뺐습니다`); return v.slice(0, n).map((q, i) => f(q, i)).filter((q) => q !== X); };
    const { rooms, walls, windows, furniture, devices, info, plan, theme, ...rest } = c, o = {}; at = '집'; for (const k of Object.keys(rest)) if (HASS.test(k)) delete rest[k]; Object.assign(o, obj(TOP, rest));
    const ids = new Set(); o.rooms = all('rooms', 200, (v, i) => { at = `${i + 1}번째 방`; if (!ob(v)) return void bad(`${at}이 비었습니다`); at = `방 "${str(20)(v.name ?? v.id) ?? i + 1}"`; const r = obj(ROOM, v); if (!r.id || ids.has(r.id)) return void bad(`${at}의 id가 없거나 겹칩니다`); if (!r.rects?.length || r.rects.length !== v.rects.length) bad(`${at}의 rects가 잘못됐습니다`); ids.add(r.id); r.name ??= r.id; r.rects ??= []; return r; });
    if (!o.rooms.length) bad('rooms(방)가 없습니다');
    for (const [k, f, n] of [['walls', box, '벽'], ['windows', win, '창문']]) if (c[k] != null) o[k] = all(k, 2000, (v, i) => f(v) ?? void bad(`${i + 1}번째 ${n}${n === '벽' ? '이' : '이'} 잘못됐습니다`));
    if (furniture != null) o.furniture = all('furniture', 3000, (v, i) => { at = `${i + 1}번째 가구`; if (!ob(v)) return void bad(`${at}가 비었습니다`); if (typeof v.k === 'string') at = `가구 ${str(20)(v.k)}`; const f = obj(FUR, v, true); if (!f.k || f.x === X || f.z === X) return void bad(`${i + 1}번째 가구에 k, x, z가 없습니다`); if (v.o != null && !f.o) return void bad(`${i + 1}번째 문의 o가 잘못됐습니다`); if (f.k === 'glb' && !/^\/local\/.+\.(glb|gltf)(\?[\w=.&-]*)?$/i.test(f.url || '')) return void bad(`${i + 1}번째 가구(glb)의 url은 /local/파일.glb 모양이어야 합니다`); if (f.room && !ids.has(f.room)) delete f.room; return f; });
    if (devices != null) o.devices = all('devices', 2000, (v, i) => { at = `${i + 1}번째 기기`; if (!ob(v) || !ent()(v.e)) return void bad(`${at}에 e(엔티티)가 없습니다`); at = `기기 ${v.e}`; if (!ent(...DOM)(v.e)) return void say(`${at}은 지원하지 않는 종류라 뺐습니다`); const d = obj(DEV, v); if (!ids.has(d.r)) return void bad(`${at}의 방 "${str(20)(v.r) ?? ''}"이 없습니다`); if (v.p != null && !d.p) bad(`${at}의 위치가 잘못됐습니다`); return d; });
    at = '정보 탭'; if (ob(info)) o.info = obj(INFO, info); else if (info != null) say('집의 info 값이 틀려 뺐습니다'); at = '테마'; if (ob(theme)) { const t = obj(THEME, theme); if (Object.keys(t).length) o.theme = t; } at = 'plan'; if (ob(plan)) o.plan = obj({ auto: bool, pass: list((v) => { const q = box(v); return q && (v[4] != null ? [...q, num(0.5, 6)(v[4]) ?? 2.1] : q); }, 200), base: list(box, 2000) }, plan);
    return { c: o, er, wa: W };
  };
  /* 잘못 움직이면 위험한 기기. 이름이 아니라 HA가 알려 주는 종류로 정함 */
  const risky = (e, s) => /^lock\./.test(e) || (/^cover\./.test(e) && /^(garage|gate|door)$/.test(s?.attributes?.device_class));
  return { norm, risky };
})();
