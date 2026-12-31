
/* ── HA 구역으로 집 자동 만들기 ──
   이름으로 방 종류를 짐작해 가운데에 현관·주방·거실, 양옆에 방과 욕실을 세움. 양옆 방은 모두 가운데와 맞닿으므로 어떤 조합이든 문으로 이어짐 */
const AK = [
  ['out', /마당|정원|외부|야외|실외|차고|주차|옥상|집 ?전체|서버|네트워크|날씨|기상|시스템|스마트 ?홈|마트|정보$|비활성|미사용|회사|부동산|weather|system|unused|disabled|garden|yard|garage|outdoor|outside|parking|server|network/i],
  ['bath', /욕실|화장실|샤워|bath|toilet|restroom|shower|\bwc\b/i], ['balcony', /발코니|베란다|테라스|balcon|veranda|terrace/i],
  ['closet', /드레스|옷방|파우더|closet|dressing|wardrobe/i], ['util', /세탁|다용도|창고|[팬펜]트리|보일러실|실외기실|laundry|utility|storage|pantry/i],
  ['entry', /현관|입구|entrance|entry|foyer/i], ['kitchen', /주방|부엌|식당|다이닝|kitchen|dining/i], ['living', /거실|리빙|living|lounge|family/i],
  ['hall', /복도|hall|corridor/i], ['study', /서재|작업|컴퓨터|공부|사무|study|office|work/i], ['master', /안방|부부|master/i], ['bed', /./],
];
/* 아이콘, 바닥, 작은 방, 양옆에 둘 때 세로 길이 */
const AR0 = { out: ['mdi:tree', '', 0, 3.1], bath: ['mdi:shower', 'btile', 1, 1.9], balcony: ['mdi:balcony', 'tile', 1, 1.6], closet: ['mdi:hanger', '', 1, 2], util: ['mdi:washing-machine', 'tile', 1, 1.9], entry: ['mdi:door', 'gtile', 1, 1.8], kitchen: ['mdi:silverware-fork-knife', '', 0, 2.8], living: ['mdi:sofa', '', 0, 3.6], hall: ['mdi:arrow-left-right', '', 1, 1.8], study: ['mdi:desk', '', 0, 2.9], master: ['mdi:bed-king', '', 0, 3.6], bed: ['mdi:bed', '', 0, 3.1] };
const ROOM = /[방실룸]\s*\d*$|침실|아이|아기|손님|게스트|room|kid|guest|nursery/i;
const kindOf = (n) => (AK.find(([, re]) => re.test(n)) || AK.at(-1))[0];
/* n개를 한 줄에 놓을 때 k번째 자리. at에서 st 간격으로 놓되, 끝(hi)을 넘으면 벽 안에서 고르게 나눔. 한 점에 겹치지 않음 */
const lineUp = (k, n, at, st, lo, hi) => { const s = Math.min(st, Math.max(0, hi - lo) / Math.max(1, n - 1)); return Math.max(lo, Math.min(at, hi - s * (n - 1))) + k * s; };
const OPN = /^(door|window|opening|garage_door)$/;
Object.assign(Home3dEditor.prototype, {
  /* 구역마다 집에 넣을 수 있는 기기 */
  arList() {
    const H = this.hs || {}, R = H.entities || {}, M = Object.create(null); for (const [id, x] of Object.entries(H.areas || {})) M[id] = { id, name: x.name || id, floor: x.floor_id || '', k: kindOf(x.name || id), dev: [], op: [], sen: {} };
    for (const e of Object.keys(H.states || {})) {
      const r = R[e], A = M[r?.area_id || H.devices?.[r?.device_id]?.area_id]; if (!A || r.hidden || r.entity_category) continue; const D = dom(e), a = H.states[e].attributes || {}, dc = a.device_class;
      if (KINDS[D] && D !== 'switch') A.dev.push(e); else if (D === 'binary_sensor' && OPN.test(dc)) A.op.push(e); else if (D === 'sensor') { const q = { temperature: 't', humidity: 'h', pm25: 'pm', carbon_dioxide: 'co2' }[dc]; if (q && !/cpu|칩|chip|프로세서|냉장|냉동|수온|물 ?온도|디스크|disk/i.test(this.nm(e) + e)) A.sen[q] ||= e; }
    }
    const L = Object.values(M), fl = {}; for (const x of L) fl[x.floor] = (fl[x.floor] || 0) + 1; const top = Object.keys(fl).sort((a, b) => fl[b] - fl[a])[0]; /* 방 이름 같지 않고 기기도 없는 구역(분류용으로 만든 것)은 뺌. 모든 구역이 비었으면 이름만으로 모두 넣음 */ const some = L.some((x) => x.dev.length + x.op.length); for (const x of L) { x.sure = x.k !== 'bed' || ROOM.test(x.name); x.no = some && !x.sure && !(x.dev.length + x.op.length); x.on = x.k !== 'out' && !x.no && (x.floor === top || !x.floor); } return L.sort((a, b) => b.on - a.on || a.name.localeCompare(b.name));
  },
  /* 고른 구역의 방 자리 [x0, z0, x1, z1] */
  arPlan(L) {
    const mid = [], take = (k) => { const i = P.findIndex((x) => x.k === k); if (i >= 0) mid.push(P.splice(i, 1)[0]); }, P = [...L]; for (const k of ['entry', 'kitchen', 'hall', 'living']) take(k);
    if (!mid.some((x) => x.k !== 'entry')) mid.push({ id: '', name: '복도', k: 'hall', dev: [], op: [], sen: {} });
    const wide = mid.some((x) => x.k === 'living' || x.k === 'kitchen'), W = wide ? 4.6 : 1.5, BW = 3.4, bi = mid.some((x) => x.k === 'living') ? P.findIndex((x) => x.k === 'balcony') : -1, bal = bi >= 0 ? P.splice(bi, 1)[0] : null, h0 = (x) => AR0[x.k][3];
    const col = [[], []], sum = (c) => c.reduce((n, x) => n + h0(x), 0); for (const x of P.sort((a, b) => h0(b) - h0(a))) (sum(col[0]) <= sum(col[1]) ? col[0] : col[1]).push(x);
    const mh = (x) => (x.k === 'living' ? 3.8 : x.k === 'kitchen' ? 2.8 : x.k === 'entry' ? 1.6 : 1.3), need = mid.reduce((n, x) => n + mh(x), 0), H = Math.max(need, wide ? 6.4 : 3, sum(col[0]), sum(col[1])), out = [], x0 = col[0].length ? BW : 0;
    { let z = 0; mid.forEach((x, i) => { const e = i === mid.length - 1 ? H : z + mh(x); out.push([x, [x0, z, x0 + W, e], 'm']); z = e; }); }
    col.forEach((c, s) => { const O = { bath: 0, util: 1, closet: 2, balcony: 5 }; c.sort((a, b) => (O[a.k] ?? 3) - (O[b.k] ?? 3) || h0(a) - h0(b)); const S = sum(c), big = c.filter((x) => !AR0[x.k][2]), g = H - S, B = big.reduce((n, x) => n + h0(x), 0); let z = 0; c.forEach((x, i) => { const h = B ? (AR0[x.k][2] ? h0(x) : h0(x) + (g * h0(x)) / B) : h0(x) + g / c.length, e = i === c.length - 1 ? H : z + h; out.push([x, s ? [x0 + W, z, x0 + W + BW, e] : [0, z, BW, e], s ? 'r' : 'l']); z = e; }); });
    if (bal) out.push([bal, [x0, H, x0 + W, H + 1.5], 'b']); return out.map(([x, q, s]) => [x, q.map(r3), s]);
  },
  /* 집 설정을 만듦. 화면은 열지 않고 편집 기능(벽, 문, 가구 붙이기)만 빌려 씀 */
  arMake(L, tp) {
    const keep = ['d', 'und', 'red', 'v', 'tool', 'sel', 'say', 'bad', 'wd'].map((k) => [k, this[k]]);
    try {
      const d = (this.d = { ...clone(this.c), rooms: [], walls: [], windows: [], furniture: [], devices: [], plan: { auto: true, pass: [] } }); /* 방에 딸리지 않은 것(내 카드, 가족, 알림, 배터리)은 남김 */ if (d.info) { SC.dropRooms(d, () => true); const I = d.info || {}; for (const q of [...(I.jobs || []), ...(I.check?.parts || []), ...(I.check?.flags || [])]) delete q.p; delete I.check?.pos; delete I.robot; if (d.info && !Object.keys(I).length) delete d.info; } this.und = []; this.red = []; this.v = { x: 0, z: 0, s: 80 }; const P = tp ? this.arTp(L, tp) : this.arPlan(L), RM = new Map(); let n = 0;
      for (const [x, q, , qs] of P) { const [ic, fl, sm] = AR0[x.k], r = { id: 'room' + ++n, name: x.name, icon: ic, rects: qs || [q] }; if (fl) r.floor = fl; if (sm) r.small = true; if (tp ? tp.r[x.i][3] : /^(kitchen|hall|living)$/.test(x.k) && P.find((p) => p[0] === x)[2] === 'm') r.group = 'open'; d.rooms.push(r); RM.set(x, r); if (x.sen.t) r.temp = x.sen.t; else { const c = x.dev.find((e) => dom(e) === 'climate' && this.hs.states[e]?.attributes.current_temperature != null); if (c) r.temp = c; } const A = { ...x.sen, ...(r.temp ? { t: r.temp } : {}) }; if (Object.keys(A).length) ((d.info ||= {}).air ||= {})[r.id] = A; }
      if (d.rooms.filter((r) => r.group).length < 2) for (const r of d.rooms) delete r.group; this.sync();
      const cx = (q) => (q[0] + q[2]) / 2, cz = (q) => (q[1] + q[3]) / 2, open = (o, x, z) => { const a = d.furniture.length, b = d.windows.length; this.tool = { k: 'open', o }; this.put([x, z]); return d.furniture.length > a ? d.furniture[a] : d.windows.length > b ? d.windows[b] : null; }, DR = new Map(), WN = new Map(), M = P.filter((p) => p[2] === 'm'), T0 = M[0]?.[1];
      /* 문과 창문 */
      const main = tp ? open('door', tp.d[0][1], tp.d[0][2]) : open('door', M[0][0].k === 'entry' ? cx(T0) : T0[2] - 0.7, T0[1]); if (tp) { DR.set(P[tp.d[0][3]][0], main); for (const [o, x, z, i] of tp.d.slice(1)) { const g = open(o, x, z), k = i != null && P[i][0]; if (!g || !k) continue; if (o === 'door') DR.has(k) || DR.set(k, g); else { if (k.k === 'balcony' || o === 'win') g[4] = 0.9; WN.has(k) || WN.set(k, g); } } } if (main) main.c = '#6b5a4a';
      for (const [x, q, s] of P) {
        if (s === 't') continue; if (s === 'l' || s === 'r') { const e = s === 'l' ? q[2] : q[0]; { const h = q[3] - q[1], Z = [x.k === 'bath' || h < 2.3 ? cz(q) : q[1] + 0.75, cz(q), q[3] - 0.65, q[1] + 0.65, q[1] + h * 0.3, q[1] + h * 0.7]; let f = null; for (const z of Z) { f = open('door', e, z); if (f && f.o[3] - f.o[1] > 0.6 && f.z > q[1] && f.z < q[3]) break; if (f) { d.furniture.pop(); f = null; } } DR.set(x, f); } if (!/^(bath|closet|util)$/.test(x.k)) WN.set(x, open('win', s === 'l' ? q[0] : q[2], cz(q))); }
        else if (s === 'b') { const w = open('big', cx(q), q[3]); if (w) w[4] = 0.9; WN.set(x, w); DR.set(x, open('big', cx(q), q[1])); }
        else if (x.k === 'entry') { if (M.length > 1) open('pass', M[1][0].k === 'kitchen' ? q[2] - 0.68 : cx(q), q[3]); DR.set(x, main); } else if (x === M[M.length - 1][0] && !P.some((p) => p[2] === 'b')) WN.set(x, open(x.k === 'living' ? 'big' : 'win', cx(q), q[3])); else if (x === M[0][0]) WN.set(x, open('win', q[0] + 1.6, q[1]));
      }
      for (const [x, w] of [...DR]) if (Array.isArray(w)) { if (!WN.get(x)) WN.set(x, w); DR.delete(x); }
      for (const [x, , s] of P) if (x.k === 'living' && !WN.get(x) && s === 'm') { const b = P.find((p) => p[2] === 'b'); if (b) { const q = b[1]; WN.set(x, d.windows.find((w) => Math.abs((w[1] + w[3]) / 2 - q[1]) < 0.3 && w[0] >= q[0] - 0.1 && w[2] <= q[2] + 0.1)); } }
      const WZ = d.windows.map((b) => (b[3] - b[1] > b[2] - b[0] ? [b[0] - 0.5, b[1], b[2] + 0.5, b[3]] : [b[0], b[1] - 0.5, b[2], b[3] + 0.5]));
      const put = this.arPut(WZ);
      const TV = new Map(), ent = (x, D) => x.dev.filter((e) => dom(e) === D);
      for (const [x, q, s] of P) {
        const r = RM.get(x), o = { room: r.id }, X = cx(q), Z = cz(q), w = q[2] - q[0], h = q[3] - q[1], out = s === 'l' ? q[0] : q[2], sg = s === 'l' ? 1 : -1, rot = s === 'l' ? 90 : -90; const tv = ent(x, 'media_player').find((e) => this.hs.states[e]?.attributes.device_class === 'tv' || /tv|티비|텔레비전/i.test(this.nm(e)));
        if (s === 't') { this.arFur(x, q, { ...o, cut: !!r.rects.some((e) => e[6]) }, put, tv, TV); continue; }
        if (s === 'm') {
          if (x.k === 'living') { const z = q[3] - Math.min(2.1, h / 2); put('sofa', q[0] + 0.5, z, 90, q, o) || put('sofa#2', q[0] + 0.5, z, 90, q, o); put('lowtv', q[2] - 0.25, z, -90, q, o) ; const v = put('tvw', q[2] - 0.05, z, -90, q, { ...o, fly: 1, set: tv ? { e: tv } : {} }); if (v && tv) TV.set(tv, [v.x - 0.1, v.z, 1.3]); put('rug', X, z, 90, q, { ...o, flat: 1, free: 1 }); put('coffee', X - 0.4, z, 90, q, { ...o, free: 1 }); put('plant', q[0] + 0.35, q[3] - 0.35, 0, q, { ...o, free: 1 }); }
          if (x.k === 'kitchen') { put('fridge#2', q[0] + 0.55, q[1] + 0.45, 0, q, o); put('counter', q[0] + 2.15, q[1] + 0.4, 0, q, { ...o, set: { w: 2.2, hob: -0.6, sink: 0.55 } }) || put('counter#s', q[0] + 2, q[1] + 0.4, 0, q, o); put('table2', X, q[1] + 2.05, 0, q, { ...o, free: 1 }) && [-0.4, 0.4].forEach((a) => put('chair2', X + a, q[1] + 2.62, 180, q, { ...o, free: 1, flat: 1 })); }
          if (x.k === 'entry') put('cabn', q[0] + 0.25, Z, 90, q, o); continue;
        }
        if (x.k === 'master' || x.k === 'bed') { put(x.k === 'master' ? 'bed' : 'bed#s', out + sg * 1.1, q[3] - (x.k === 'master' ? 1.25 : 0.9), rot, q, o); put('wardrobe', X, q[3] - 0.35, 180, q, o) || put('wardrobe', X + sg * 0.6, q[1] + 0.35, 0, q, o); }
        if (x.k === 'study') { put('desk', out + sg * 0.35, Z, rot, q, o) && put('ofchair', out + sg * 1.05, Z, rot + 180 > 180 ? rot - 180 : rot + 180, q, { ...o, free: 1 }); put('shelf', X, q[3] - 0.25, 180, q, o); }
        if (x.k === 'bath') { put('toilet', out + sg * 0.4, q[1] + 0.5, rot, q, o); put('basin2', X, q[1] + 0.25, 0, q, o); }
        if (x.k === 'closet') put('hangrail', out + sg * 0.35, Z, rot, q, { ...o, free: 1 }); if (x.k === 'util' ) put('washer', out + sg * 0.4, Z, rot, q, o);
        if (x.k === 'kitchen') put('counter#s', out + sg * 0.4, Z, rot, q, o); if (x.k === 'living') put('sofa#2', out + sg * 0.5, Z, rot, q, o);
        if (tv) { const v = put('tvw', s === 'l' ? q[2] - 0.05 : q[0] + 0.05, q[3] - 1, s === 'l' ? -90 : 90, q, { ...o, fly: 1, set: { e: tv } }); if (v) TV.set(tv, [v.x, v.z, 1.3]); }
      }
      /* 문·창문 센서 */
      const link = (e, x) => { const n = this.nm(e), dc = this.hs.states[e]?.attributes.device_class, w = WN.get(x), f = DR.get(x), win = dc === 'window' || (dc !== 'door' && /창|window/i.test(n)); if (/현관|front|entrance/i.test(n) && main && !main.e) { main.e = e; return; } const W0 = () => { if (!w || w[7]?.e) return; while (w.length < 7) w.push(w.length === 5 ? [0.5] : null); w[7] = { ...(w[7] || {}), e }; return 1; }, D0 = () => { if (!f || f.e) return; f.e = e; return 1; }; win ? W0() : D0() || W0(); };
      for (const [x] of P) for (const e of x.op) link(e, x);
      /* 기기 */
      for (const [x, q] of P) {
        const r = RM.get(x), Q = x.dev.filter((e) => dom(e) === 'light'), nx = Math.ceil(Math.sqrt(Q.length)), nz = Math.ceil(Q.length / nx), used = {}; const at = (e, i) => {
          const D = dom(e), k = (used[D] = (used[D] || 0) + 1) - 1, n = ent(x, D).length, w = WN.get(x); if (D === 'light') { const j = Q.indexOf(e); return [q[0] + (((j % nx) + 0.5) / nx) * (q[2] - q[0]), q[1] + ((Math.floor(j / nx) + 0.5) / nz) * (q[3] - q[1])]; } if (TV.has(e)) return TV.get(e);
          if (D === 'lock' && main) return [main.x, main.z + 0.12, 1.05]; if (D === 'cover' && w) { const V = w[3] - w[1] > w[2] - w[0], cx = clamp((w[0] + w[2]) / 2, q[0] + 0.1, q[2] - 0.1), cz = clamp((w[1] + w[3]) / 2, q[1] + 0.1, q[3] - 0.1); return V ? [cx, lineUp(k, n, cz, 0.6, q[1] + 0.1, q[3] - 0.1), 2] : [lineUp(k, n, cx, 0.6, q[0] + 0.1, q[2] - 0.1), cz, 2]; } if (D === 'camera') return [q[2] - 0.3, lineUp(k, n, q[1] + 0.3, 0.4, q[1] + 0.1, q[3] - 0.1), 2.1]; if (D === 'climate') return [lineUp(k, n, q[0] + 0.4, 0.5, q[0] + 0.1, q[2] - 0.1), q[1] + 0.25, 1.3];
          const nr = Math.ceil(x.dev.length / 4); return [lineUp(i % 4, 4, q[0] + 0.5, 0.6, q[0] + 0.2, q[2] - 0.2), lineUp(nr - 1 - Math.floor(i / 4), nr, q[3] - 0.5 - (nr - 1) * 0.5, 0.5, q[1] + 0.2, q[3] - 0.2)]; };
        x.dev.forEach((e, i) => { const p = at(e, i), v = this.mkDev(e, r, r3(p[0]), r3(p[1])); if (dom(e) === 'camera' && /^(master|bed|bath|closet)$/.test(x.k)) v.show = 'off'; if (p[2] != null) v.p[2] = p[2]; d.devices.push(v); });
        const o = { room: r.id }, one = (D, k, f, y) => { const e = ent(x, D)[0], v = e && d.devices.find((b) => b.e === e); if (!v || f?.(e) === false) return; const g = put(k, v.p[0], v.p[1], 0, q, { ...o, ...y, set: { e } }); if (g) { v.p[0] = g.x; v.p[1] = g.z; } };
        one('vacuum', 'robot', null, { flat: 1 }); one('fan', 'fan', (e) => /실링|ceiling/i.test(this.nm(e) + e), { fly: 1, free: 1 }); { const e = ent(x, 'fan').find((b) => /실링|ceiling/i.test(this.nm(b) + b)), v = e && d.devices.find((b) => b.e === e), f = v && d.furniture.find((b) => b.e === e); if (f) { f.x = v.p[0] = r3(cx(q)); f.z = v.p[1] = r3(cz(q)); } }
      }
      this.sync(); const c = this.out(); if (!c.weather) { const w = Object.keys(this.hs.states).find((e) => e.startsWith('weather.')); if (w) c.weather = w; } return c;
    } finally { for (const [k, v] of keep) this[k] = v; }
  },
  /* 직접 그린 방에 기기 한꺼번에 넣기. 이름이 같은 구역, 없으면 종류가 하나뿐인 구역의 기기 */
  devFor() {
    const d = this.d, nz = (s) => String(s).toLowerCase().replace(/[\s_.-]/g, ''), has = new Set(d.devices.map((v) => v.e)), L = this.arList().filter((x) => x.dev.length), out = [], use = new Set();
    for (const r of d.rooms) { const x = L.find((q) => !use.has(q) && nz(q.name) === nz(r.name)); if (x) { use.add(x); out.push([r, x]); } }
    for (const r of d.rooms) { const k = kindOf(r.name); if (k === 'bed' || k === 'out' || out.some((q) => q[0] === r) || d.rooms.filter((q) => kindOf(q.name) === k).length > 1) continue; const M = L.filter((q) => q.k === k); if (M.length === 1 && !use.has(M[0])) { use.add(M[0]); out.push([r, M[0]]); } }
    return out.map(([r, x]) => [r, x.dev.filter((e) => !has.has(e))]).filter(([r, D]) => D.length && r.rects.length);
  },
  devFill() {
    const P = this.devFor(), n = P.reduce((s, [, D]) => s + D.length, 0); if (!n) return;
    this.edit((d) => { for (const [r, D] of P) {
      const q = r.rects.reduce((a, b) => ((b[2] - b[0]) * (b[3] - b[1]) > (a[2] - a[0]) * (a[3] - a[1]) ? b : a)), Q = D.filter((e) => dom(e) === 'light'), nx = Math.ceil(Math.sqrt(Q.length)), nz = Math.ceil(Q.length / nx), used = {}, near = (b) => (b[0] + b[2]) / 2 > q[0] - 0.4 && (b[0] + b[2]) / 2 < q[2] + 0.4 && (b[1] + b[3]) / 2 > q[1] - 0.4 && (b[1] + b[3]) / 2 < q[3] + 0.4, w = d.windows.filter(near).sort((a, b) => Math.max(b[2] - b[0], b[3] - b[1]) - Math.max(a[2] - a[0], a[3] - a[1]))[0], X = (x) => clamp(x, q[0] + 0.15, q[2] - 0.15), Z = (z) => clamp(z, q[1] + 0.15, q[3] - 0.15); let i = 0;
      for (const e of D) { const D1 = dom(e), k = (used[D1] = (used[D1] || 0) + 1) - 1, f = d.furniture.find((b) => b.e === e), j = Q.indexOf(e);
        const p = f ? [f.x, f.z] : D1 === 'light' ? [q[0] + (((j % nx) + 0.5) / nx) * (q[2] - q[0]), q[1] + ((Math.floor(j / nx) + 0.5) / nz) * (q[3] - q[1])] : D1 === 'cover' && w ? [X((w[0] + w[2]) / 2 + k * 0.6), Z((w[1] + w[3]) / 2), 2] : D1 === 'climate' ? [X(q[0] + 0.4 + k * 0.5), Z(q[1] + 0.25), 1.3] : D1 === 'camera' ? [X(q[2] - 0.3), Z(q[1] + 0.3 + k * 0.4), 2.1] : [X(q[0] + 0.5 + (i % 4) * 0.6), Z(q[3] - 0.5 - Math.floor(i++ / 4) * 0.5)];
        const v = this.mkDev(e, r, r3(p[0]), r3(p[1])); if (p[2] != null) v.p[2] = p[2]; if (D1 === 'camera' && /^(master|bed|bath|closet)$/.test(kindOf(r.name))) v.show = 'off'; d.devices.push(v); } } });
    this.say = `기기 ${n}개를 넣었습니다. 끌어서 실제 자리로 옮기세요`; this.all();
  },
  devB() { const P = this.devFor(), n = P.reduce((s, [, D]) => s + D.length, 0); return n ? [this.btn(`방 이름에 맞는 기기 ${n}개 한꺼번에 넣기`, 'p', () => this.devFill(), 'mdi:auto-fix'), h$('p', '', `HA에 등록한 구역을 보고 넣습니다: ${P.map(([r, D]) => `${r.name} ${D.length}개`).join(', ')}`)] : []; },
  /* 가구 놓기: 벽에 붙여 보고 겹치거나 문을 막으면 놓지 않음. WZ는 창문 앞, old는 이미 있는 가구 */
  arPut(WZ, old = []) {
    const d = this.d;
    const box = (f) => { const F = foot(f), a = ((((f.r || 0) % 360) + 360) % 360) / 90, [X0, X1, Z0, Z1] = [[F.x0, F.x1, F.z0, F.z1], [F.z0, F.z1, -F.x1, -F.x0], [-F.x1, -F.x0, -F.z1, -F.z0], [-F.z1, -F.z0, F.x0, F.x1]][a] || [F.x0, F.x1, F.z0, F.z1]; return [f.x + X0, f.z + Z0, f.x + X1, f.z + Z1]; }, hit = (a, b) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > 0.02 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > 0.02;
    const no = [...old.map(box), ...d.furniture.filter((f) => f.o).map((f) => f.o), ...d.plan.pass].map((o) => (o[3] - o[1] > o[2] - o[0] ? [o[0] - 0.8, o[1], o[2] + 0.8, o[3]] : [o[0], o[1] - 0.8, o[2], o[3] + 0.8])), put = (k, x, z, r, q, o = {}) => {
      const it = AS?.ITEMS.find((i) => i[1] === k); if (!it) return null; const f = { k: k.split('#')[0], x: r3(x), z: r3(z), ...clone(it[3]), ...o.set, ...(r ? { r } : {}), room: o.room }; if (!o.free) { this.wallSnap(f, false); if (!FREE.test(f.k) && o.snap !== false) { const t = clone(f); this.wallSnap(t, true); if ((t.r || 0) === (f.r || 0)) Object.assign(f, t); } }
      if (!/^(rug)$/.test(f.k)) { const b = box(f); { const Rq = d.rooms.find((R) => R.id === o.room)?.rects.find((k) => k[6] && f.x >= k[0] && f.x <= k[2] && f.z >= k[1] && f.z <= k[3]); if (Rq && [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]].some(([x, z]) => cutL(Rq).some((c) => ((x - c.x) * c.dx) / c.a + ((z - c.z) * c.dz) / c.b < 0.98))) return null; } }
      /* 벽걸이 TV가 문과 창문을 덮지 않게 */ if (f.k === 'tvw') { const b = box(f), g = 0.1; if ([...d.furniture.filter((q) => q.o).map((q) => q.o), ...d.plan.pass, ...d.windows].some((w) => b[0] < w[2] + g && b[2] > w[0] - g && b[1] < w[3] + g && b[3] > w[1] - g)) return null; }
      if (!o.fly) { const b = box(f); if (b[0] < q[0] - 0.12 || b[1] < q[1] - 0.12 || b[2] > q[2] + 0.12 || b[3] > q[3] + 0.12) return null; if (!o.flat && no.some((c) => hit(b, c))) return null; if (o.tall && WZ.some((c) => hit(b, c))) return null; if (!o.flat) no.push(b); } d.furniture.push(f); return f; }; return put;
  },
  /* 빈 방(가구가 하나도 없는 방). 야외와 복도는 채울 것이 없어 뺌 */
  empty() { const d = this.d, L = d.rooms.filter((r) => !/^(out|hall)$/.test(kindOf(r.name)) && r.rects.length && !d.furniture.some((f) => !f.o && r.rects.some((q) => inQ(q, f.x, f.z)))); return L.every((r) => kindOf(r.name) === 'entry') ? [] : L; /* 현관만 남았으면 비워 둬도 됨 */ },
  /* 직접 그린 방에 가구 채우기. 이미 있는 가구와 문, 통로, 창문은 피함 */
  async fill(L) {
    if (this.fl) return; const g = this.dg; this.fl = true; if (!AS) { this.say = '가구 목록을 불러오고 있습니다'; this.all(); } try { await loadAs(); } finally { this.fl = false; } await this.free(); if (this.dg !== g) return; /* 기다리는 동안 닫았거나 다시 연 화면 */ const E = this.empty(); L = E.filter((r) => L.some((k) => k.id === r.id)); if (!AS) { this.say = '가구 목록을 불러오지 못했습니다. 새로 고친 뒤 다시 해 주세요'; return this.all(); }
    let n = 0; this.edit((d) => { const a = d.furniture.length, put = this.arPut(d.windows.map((b) => (b[3] - b[1] > b[2] - b[0] ? [b[0] - 0.5, b[1], b[2] + 0.5, b[3]] : [b[0], b[1] - 0.5, b[2], b[3] + 0.5])), d.furniture.filter((f) => !f.o && !/^rug$/.test(f.k)));
      for (const r of L) { const q = [...r.rects].sort((p, k) => (k[2] - k[0]) * (k[3] - k[1]) - (p[2] - p[0]) * (p[3] - p[1]))[0]; this.arFur({ k: kindOf(r.name), name: r.name }, q, { room: r.id, cut: !!q[6] }, put, null, new Map()); for (const f of d.furniture.slice(a)) { const lv = f.room === r.id && !f.lv0 ? this.lvl(f.x, f.z) : 0; if (lv) f.gy = r3((f.gy || 0) + lv); f.lv0 = 1; } } for (const f of d.furniture) delete f.lv0; n = d.furniture.length - a; });
    this.sel = this.tool = null; if (n) this.tab = 'fur'; this.say = n ? `가구 ${n}개를 놓았습니다. 끌어서 옮기고, 필요 없는 것은 눌러서 빼세요` : '방이 좁아 놓을 자리가 없습니다. 가구 탭에서 직접 골라 주세요'; this.all();
  },
  fillB(L = this.empty(), one) { return L.length ? this.btn(!one ? `빈 방 ${L.length}개에 가구 채우기` : `${L[0].name}에 가구 채우기`, 'p', () => this.fill(L), 'mdi:sofa-outline') : null; },
  /* 기본 평면의 방 하나에 가구 놓기. 벽마다 여러 자리를 대 보고 맞는 곳에만 둠 */
  arFur(x, q, o, put, tv, TV) {
    const d0 = () => this.d.furniture.length, un = (n) => { this.d.furniture.length = n; };
    const Z0 = { N: [0, 1], S: [180, 3], W: [90, 0], E: [-90, 2] }, on = (k, sides, at, m = {}) => { const it = AS?.ITEMS.find((i) => i[1] === k); if (!it) return null; const F = foot({ k: k.split('#')[0], ...clone(it[3]), ...m.set }), w = F.x1 - F.x0; for (const s of sides) { const [r, e] = Z0[s], ax = s === 'N' || s === 'S' ? 0 : 1, a = q[ax] + 0.06 + w / 2, b = q[ax + 2] - 0.06 - w / 2; if (b < a - 0.02) continue; const n = q[e] + (e < 2 ? 1 : -1) * (0.054 - F.z0); for (const t of at) { const u = a + Math.max(0, b - a) * t, f = put(k, ax ? n : u, ax ? u : n, r, q, { ...o, ...m }); if (f) return f; } } return null; }, A = [0, 1, 0.5, 0.25, 0.75], W = q[2] - q[0], H = q[3] - q[1], X = (q[0] + q[2]) / 2, Z = (q[1] + q[3]) / 2, k = x.k;
    const scr = (f) => { if (!f) return; const s = (((f.r || 0) % 360) + 360) % 360, i = s === 90 ? 1 : s === 270 ? -1 : 0, j = s === 0 ? 1 : s === 180 ? -1 : 0, px = i > 0 ? q[0] + 0.05 : i < 0 ? q[2] - 0.05 : f.x, pz = j > 0 ? q[1] + 0.05 : j < 0 ? q[3] - 0.05 : f.z, v = [0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2].reduce((u, k) => u || put('tvw', px + (i ? 0 : k), pz + (j ? 0 : k), f.r || 0, q, { ...o, fly: 1, set: tv ? { e: tv } : {} }), null); if (v && tv) TV.set(tv, [r3(v.x + i * 0.1), r3(v.z + j * 0.1), 1.3]); };
    if (k === 'living' && o.cut) {
      const S = this.solid(), has = (x, z) => [-0.75, 0, 0.75].every((v) => fit(S, [x - 0.02, z + v - 0.02, x + 0.02, z + v + 0.02], true, 0.15));
      for (const sd of [1, -1]) for (const t of [0.72, 0.6, 0.8, 0.5, 0.4, 0.3]) for (const gap of [2.7, 2.4, 2.1]) {
        const ex = sd > 0 ? q[2] : q[0], z = q[1] + (q[3] - q[1]) * t; if (!has(ex, z)) continue; const n0 = d0(), s = put('sofa#2', ex - sd * gap, z, sd > 0 ? 90 : -90, q, { ...o, free: 1 }); if (!s) continue; const g = put('lowtv', ex - sd * 0.26, z, sd > 0 ? -90 : 90, q, o); if (!g) { un(n0); continue; } scr(g); put('rug', ex - sd * (gap - 1), z, 90, q, { ...o, flat: 1, free: 1 }); put('coffee', ex - sd * (gap - 1.15), z, 90, q, { ...o, flat: 1, free: 1 }); on('plant', ['N', 'S', 'E', 'W'], [0, 1, 0.5]); return;
      }
    }
    if (k === 'living') { let done = 0; for (const [a, b] of [['W', 'E'], ['E', 'W']]) for (const t of o.cut ? [0, 0.1, 0.2, 0.3, 0.5, 0.7, 1] : [0.6, 0.8, 1, 0.4, 0.2]) { if (done) break; const s = on('sofa', [a], [t]) || on('sofa#2', [a], [t]); if (!s) continue; const g = put('lowtv', b === 'E' ? q[2] - 0.26 : q[0] + 0.26, s.z, b === 'E' ? -90 : 90, q, o); done = 1; if (g) scr(g); else scr({ r: b === 'E' ? -90 : 90, x: 0, z: s.z }); put('rug', X, s.z, 90, q, { ...o, flat: 1, free: 1 }); put('coffee', s.x + (a === 'W' ? 1.25 : -1.25), s.z, 90, q, { ...o, free: 1 }); } on('plant', ['S'], [0, 1], { free: 1 }); }
    if (k === 'kitchen') { (Math.max(q[2] - q[0], q[3] - q[1]) < 2.9 && on('counter#s', ['N', 'W', 'E'], [0, 1], { set: { w: 1.2, sink: 0 } })) || on('counter', ['N', 'W', 'E'], [1, 0, 0.5, 0.25, 0.75], { set: { w: 2.2, hob: -0.6, sink: 0.55 } }) || on('counter#s', ['N', 'W', 'E', 'S'], A) || on('counter#s', ['N', 'W', 'E', 'S'], A, { set: { w: 1.2, sink: 0 } }); on('fridge#2', ['N', 'W', 'E', 'S'], A, { tall: 1 }) || on('fridge1', ['N', 'W', 'E', 'S'], A); }
    if (k === 'master' || k === 'bed') { on(k === 'master' && W > 3 ? 'bed' : 'bed#s', ['W', 'E', 'N'], [1, 0.8, 0.5, 0]); if (!on('wardrobe', ['N', 'W', 'E', 'S'], A, { tall: 1 }) && k === 'bed') on('shelf', ['N', 'E', 'W'], A, { tall: 1 }); if (k === 'bed') on('desk#n', ['E', 'W', 'N', 'S'], A); if (tv) scr(on('lowtv', ['N', 'E', 'W', 'S'], A)); }
    if (k === 'study') { const t = on('desk', ['N', 'W', 'E', 'S'], [0.5, 0, 1]) || on('desk#n', ['N', 'W', 'E', 'S'], A); if (t) { const a = ((t.r || 0) * Math.PI) / 180; put('ofchair', t.x + Math.sin(a) * 0.65, t.z + Math.cos(a) * 0.65, ((t.r || 0) + 180) % 360, q, { ...o, free: 1, flat: 1 }); } on('shelf', ['E', 'W', 'S', 'N'], A, { tall: 1 }); }
    if (k === 'bath') { on('basin2', ['N', 'W', 'E', 'S'], A); on('toilet', ['W', 'E', 'N', 'S'], A); if (W * H > 4) on('tub', ['N', 'E', 'W', 'S'], A); }
    if (k === 'closet') { on('hangrail', ['W', 'E', 'N'], [0.5, 0, 1], { free: 1 }); on('wardrobe', ['E', 'W', 'N'], A, { tall: 1 }); } if (k === 'util') { /세탁|다용도|laund/i.test(x.name) ? on('washer', ['W', 'N', 'E', 'S'], A) : on('shelf', ['E', 'N', 'W'], A, { tall: 1 }); } if (k === 'entry') on('cabn', ['W', 'E'], [0.5, 1, 0]); if (k === 'balcony') on('plant', ['W', 'E'], [0.5], { free: 1 });
  },
  /* 기본 평면에 구역을 넣음. 한 방에 구역이 여럿이면 기기를 합침 */
  arTp(L, T) {
    return T.r.map(([k, n, rects], i) => { const A = L.filter((x) => x.to === i), sz = (x) => x.dev.length + x.op.length, m = [...A].sort((a, b) => (b.k === k) - (a.k === k) || sz(b) - sz(a))[0], q = rects.reduce((a, b) => ((b[2] - b[0]) * (b[3] - b[1]) > (a[2] - a[0]) * (a[3] - a[1]) ? b : a)); return [{ k, name: (!m || m.gen ? n : m.name), i, dev: A.flatMap((x) => x.dev), op: A.flatMap((x) => x.op), sen: Object.assign({}, ...A.map((x) => x.sen).reverse()) }, [...q], 't', clone(rects)]; });
  },
  /* 구역이 없는 기기와 이름으로 짐작한 방 */
  arLost(L) {
    const H = this.hs || {}, E = H.entities || {}, S = Object.keys(H.states || {}).filter((e) => { const r = E[e]; return KINDS[dom(e)] && dom(e) !== 'switch' && !r?.hidden && !r?.entity_category && !(r?.area_id || H.devices?.[r?.device_id]?.area_id); }), nz = (s) => String(s).toLowerCase().replace(/[\s_.-]/g, '');
    const A = L.filter((x) => nz(x.name)).sort((a, b) => nz(b.name).length - nz(a.name).length); return S.map((e) => { const t = nz(this.nm(e)), ks = AK.filter(([k]) => k !== 'bed' && k !== 'out').find(([, re]) => re.test(this.nm(e)))?.[0], a = A.find((x) => t.includes(nz(x.name))) || (ks && L.find((x) => x.k === ks)) || (/침실|bedroom/i.test(this.nm(e)) && L.find((x) => x.k === 'master')) || (/작은 ?방/.test(this.nm(e)) && L.find((x) => x.k === 'bed')) || null; return { e, a, g: !!a }; }).sort((x, y) => y.g - x.g || this.nm(x.e).localeCompare(this.nm(y.e)));
  },
  TPLS() { return TPL; }, flipTT(T) { return flipT(T); },
  /* 평면 그림 */
  arSvg(T) {
    const Q = T.r.flatMap((r) => r[2]), W = Math.max(...Q.map((q) => q[2])), H = Math.max(...Q.map((q) => q[3])), C = { living: '#d9b98c', kitchen: '#d9b98c', hall: '#d9b98c', bath: '#9fc3cc', entry: '#b4b7b5', util: '#b4b7b5', balcony: '#b7cdbb', closet: '#cbb9d6' }, sv = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), add = (n, a) => { const e = document.createElementNS('http://www.w3.org/2000/svg', n); for (const k in a) e.setAttribute(k, a[k]); sv.append(e); }; sv.setAttribute('viewBox', `-0.2 -0.2 ${W + 0.4} ${H + 0.4}`); sv.setAttribute('aria-hidden', 'true');
    for (const [k, , R, g] of T.r) for (const q of R) add('path', { d: `M${outl(q).map((p) => p.join(' ')).join('L')}Z`, fill: C[k] || '#e3cfae', stroke: g ? 'none' : '#2b303b', 'stroke-width': 0.14 }); for (const [o, x, z] of T.d) if (o === 'big' || o === 'win') { const v = Q.some((q) => Math.abs(q[0] - x) < 0.01 || Math.abs(q[2] - x) < 0.01) && !Q.some((q) => (Math.abs(q[1] - z) < 0.01 || Math.abs(q[3] - z) < 0.01) && x > q[0] + 0.01 && x < q[2] - 0.01), w = o === 'big' ? 1 : 0.6; add('path', { d: v ? `M${x} ${z - w}v${w * 2}` : `M${x - w} ${z}h${w * 2}`, stroke: '#3aa0e0', 'stroke-width': 0.24 }); } return sv;
  },
  /* 고르는 화면: 평면 → 구역 → 구역 없는 기기 */
  arPick() {
    const L = this.arList(), any = (x) => x.dev.length + x.op.length, st = (this.ap = { t: '', f: false }), _ = (this.apO = this.apM = undefined), box = h$('div', 'arp'), has = L.length > 0; if (has) { const n = (k) => L.filter((x) => x.on && k.includes(x.k)).length, b = n(['master', 'bed', 'study']), w = n(['bath']); if (b) st.t = b >= 4 ? 'a45' : b === 3 ? (w > 1 ? 'a25' : 'old') : b === 2 ? (w > 1 ? 'a25' : 'two') : n(['living']) ? 'two' : 'one'; } else st.t = 'a25';
    const G0 = L.map((x) => x); let lost = null, vis = L; const T = () => { const q = TPL.find((x) => x.id === st.t); return q && (st.f ? flipT(q) : q); }, gen = () => T().r.map(([k, n], i) => ({ id: 't' + i, name: n, k, dev: [], op: [], sen: {}, on: true, to: i, gen: true }));
    const go = this.btn('집 만들기', 'p go', async () => { if (go.disabled) return; go.disabled = true; try { await loadAs(); if (!go.isConnected || this.dg) return; /* 기다리는 동안 '뒤로'를 눌렀거나 편집을 열었음 */ if (!AS) throw new Error('가구 목록을 불러오지 못했습니다. 연결을 확인하고 다시 눌러 주세요'); const M = new Map(vis.map((x) => [x, { ...x, dev: [...x.dev], op: [...x.op] }])); for (const q of lost) if (q.a && M.has(q.a)) M.get(q.a).dev.push(q.e); const S = [...M.values()].filter((x) => (T() ? x.to >= 0 : x.on)); this.c = this.arMake(S, T()); this.lostN = lost.filter((q) => !q.a).length; } catch (e) { console.error('home-dashboard-3d auto', e); go.disabled = false; return alert('집을 만들지 못했습니다: ' + e.message); } this.fire(); this.small(); });
    const sel = (o, v, fn, lb) => { const s = h$('select'); s.setAttribute('aria-label', lb); for (const [k, n] of o) { const q = h$('option', '', n); q.value = k; s.append(q); } s.value = v; s.onchange = () => fn(s.value); return s; };
    const re = (fresh) => {
      const t = T(); if (fresh) { vis = has ? G0 : gen(); if (t && has) { const m = fitT(t, L.filter((x) => !x.no)); for (const x of L) x.to = x.on || (x.k !== 'out' && !x.no) ? m.get(x) ?? -1 : -1; } lost = this.arLost(vis); }
      const sw = Object.keys(this.hs?.states || {}).filter((e) => dom(e) === 'switch' && !this.hs.entities?.[e]?.hidden && !this.hs.entities?.[e]?.entity_category).length;
      const E = [h$('h3', '', '집 구조를 고르세요'), h$('p', '', '비슷한 것을 고르고 아래 단추만 누르면 됩니다. 잘 모르겠으면 그대로 두세요. 나중에 모두 고칠 수 있습니다.')], G = h$('div', 'tpg'); const AL = [...TPL, ...(has ? [{ id: '', m: 1, n: '방 이름만 보고', s: '맞는 구조가 없을 때' }] : [])], mo = this.apM || AL.find((q) => q.id === st.t)?.m; for (const q of mo ? AL : AL.filter((q) => !q.m)) { const b = this.btn('', '', () => { st.t = q.id; re(true); }); b.setAttribute('aria-pressed', String(st.t === q.id)); if (q.r) b.append(this.arSvg(st.f ? flipT(q) : q)); else { const i = document.createElement('ha-icon'); i.setAttribute('icon', 'mdi:auto-fix'); b.append(i); } const s = h$('span', '', q.n); s.append(h$('small', '', q.s)); b.append(s); G.append(b); } E.push(G); if (!mo) E.push(this.btn('다른 구조 더 보기 (타워형, 큰 집)', 'mo', () => { this.apM = true; re(false); })); if (t) E.push(this.fChk('좌우 뒤집기 (현관이 반대쪽일 때)', st.f, (v) => { st.f = v; re(false); }));
      const B = h$('div', 'ls'); let cnt = () => {}; const X = h$('details', 'mt'), sm = h$('p', 'sum'); X.open = this.apO ?? !t; X.ontoggle = () => { this.apO = X.open; }; X.append(h$('summary', '', t ? '방과 기기 자리 바꾸기 (안 해도 됩니다)' : '넣을 방 고르기')); if (has) { X.append(h$('p', '', t ? 'HA에 등록한 구역을 넣을 방입니다. 이름을 보고 짐작했으니 틀린 것만 바꾸세요.' : 'HA에 등록한 구역 가운데 집에 넣을 방입니다.')); for (const x of L) { const n = any(x) ? `기기 ${any(x)}개` : '기기 없음'; if (t) { const w = h$('div', 'ck'); w.append(h$('span', '', x.name), h$('small', '', n), sel([['-1', '빼기'], ...t.r.map(([, m], i) => [String(i), m])], String(x.to), (v) => { x.to = +v; cnt(); }, `${x.name} 자리`)); B.append(w); } else { const c = this.fChk(x.name, x.on, (v) => { x.on = v; cnt(); }); c.append(h$('small', '', n)); B.append(c); } } X.append(B); }
      if (lost.length) { const D = h$('div', 'arp'), g = lost.filter((q) => q.g).length, W = h$('div', 'ls'), sh = [...lost.filter((q) => q.g), ...lost.filter((q) => !q.g).slice(0, 60)]; D.append(h$('b', '', `구역이 없는 기기 ${lost.length}개${g ? ` (${g}개는 이름으로 방을 찾음)` : ''}`), h$('p', '', '여기서 고른 방은 이 화면에만 쓰고 HA의 구역은 바꾸지 않습니다.')); for (const q of sh) { const w = h$('div', 'ck'), s = h$('span', '', this.nm(q.e)); w.append(s, sel([['', '빼기'], ...vis.map((x, i) => [String(i), x.name])], q.a ? String(vis.indexOf(q.a)) : '', (v) => { q.a = v === '' ? null : vis[+v]; cnt(); }, `${this.nm(q.e)} 방`)); W.append(w); } D.append(W); if (sh.length < lost.length) D.append(h$('p', '', `${lost.length - sh.length}개는 여기에 없습니다. 나중에 "기기"에서 넣을 수 있습니다.`)); X.append(D); }
      const cam = [...vis.flatMap((x) => x.dev), ...lost.filter((q) => q.a).map((q) => q.e)].filter((e) => dom(e) === 'camera').length; if (cam) E.push(h$('p', 'wrn', `카메라 ${cam}대가 있습니다. 이 대시보드를 볼 수 있는 사람은 카메라도 볼 수 있습니다. 침실과 욕실 카메라는 홈 화면에 보이지 않게 넣습니다.`));
      cnt = () => { const n = t ? 1 : L.filter((x) => x.on).length; go.disabled = !n; go.replaceChildren(t ? '이 구조로 집 만들기' : n ? `방 ${n}개로 집 만들기` : '방을 하나 이상 고르세요'); const R = has ? L.filter((x) => (t ? x.to >= 0 : x.on)) : [], P = new Set(t || !has ? vis : R), a = lost.filter((q) => q.a && P.has(q.a) && (!has || !t || q.a.to >= 0)).length, m = R.reduce((s, x) => s + any(x), 0) + a, u = lost.filter((q) => !q.a).length; sm.textContent = `${m ? `기기 ${m}개를 방에 맞춰 놓습니다.` : '놓을 기기를 찾지 못해 집과 가구만 만듭니다. 기기는 나중에 넣을 수 있습니다.'}${u ? ` 방을 알 수 없는 기기 ${u}개는 빼 두었습니다.` : ''}${sw ? ` 스위치 ${sw}개는 조명인지 플러그인지 알 수 없어 넣지 않습니다. 만든 뒤 "기기"에서 고르면 됩니다.` : ''}`; }; cnt(); box.replaceChildren(...E, sm, go, ...(has || lost.length ? [X] : []), this.btn('뒤로', '', () => this.small()));
    }; re(true); this.box.replaceChildren(box);
  },
});
