/* 원숭이 시험용 도우미. 페이지에 넣어 씀. window.MK */
(() => {
  const MK = (window.MK = { dlg: [], dl: [], clip: [], fc: 0, yes: true });
  window.alert = (m) => { MK.dlg.push(['alert', String(m).slice(0, 200)]); };
  window.confirm = (m) => { MK.dlg.push(['confirm', String(m).slice(0, 200)]); return MK.yes; };
  window.prompt = (m) => { MK.dlg.push(['prompt', String(m).slice(0, 200)]); return null; };
  const ac = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { MK.dl.push(this.download || this.href); return; };
  const ic = HTMLInputElement.prototype.click; HTMLInputElement.prototype.click = function () { if (this.type === 'file') { MK.fc++; return; } return ic.call(this); };
  try { Object.defineProperty(navigator, 'clipboard', { value: { writeText: async (t) => { MK.clip.push(String(t).length); }, readText: async () => '' }, configurable: true }); } catch (e) {}
  const J = (o) => JSON.stringify(o);
  const hash = (s) => { let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0; return h; };
  MK.vis = (e) => { if (!e.getClientRects().length) return false; const s = getComputedStyle(e); if (s.visibility === 'hidden' || s.pointerEvents === 'none') return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  MK.lab = (e) => { let t = e.getAttribute('aria-label') || ''; if (!t && /^(INPUT|SELECT|TEXTAREA)$/.test(e.tagName)) { const f = e.closest('.f,label,.ck'); t = (f?.querySelector('label,b,span')?.textContent || f?.textContent || e.placeholder || e.title || '').trim(); } if (!t) t = (e.textContent || e.title || '').trim(); return (e.tagName.toLowerCase() + (e.type && e.tagName === 'INPUT' ? ':' + e.type : '') + ' ' + t.replace(/\s+/g, ' ').slice(0, 50)).trim(); };
  MK.SEL = 'button,input,select,textarea,summary,a[href],[role=tab],[role=button],[role=slider],[tabindex="0"]';
  MK.ctl = (root, within) => { let L = [...root.querySelectorAll(MK.SEL)]; if (within) L = L.filter((e) => within.contains(e)); return L.filter((e) => MK.vis(e) && !(e.type === 'file')); };
  MK.list = (root, within) => MK.ctl(root, within).map((e) => ({ l: MK.lab(e), dis: !!e.disabled, tag: e.tagName, type: e.type || '', opts: e.tagName === 'SELECT' ? [...e.options].map((o) => o.value) : undefined, val: e.value }));
  MK.dom = (root) => { let s = root.innerHTML.replace(/ style="[^"]*"/g, ''); for (const e of root.querySelectorAll('input,select,textarea,details')) s += '|' + (e.value ?? '') + (e.checked ? 'c' : '') + (e.open ? 'o' : ''); return hash(s); };
  /* 편집 화면의 상태 요약 */
  MK.sig = () => { const e = window.ed; return { d: e.dg ? J(e.d) : null, c: J(e.c), out: window.out.length, say: e.say || '', tab: e.tab, sv2: e.sv2, sel: J(e.sel || null), tool: J(e.tool || null), vw: e.vw || '', v3: !!e.v3, sp: !!e.sp3, dg: !!e.dg, dlg: MK.dlg.length, dl: MK.dl.length, clip: MK.clip.length, fc: MK.fc, calls: window.calls.length, und: e.und?.length || 0, red: e.red?.length || 0, v: J(e.v || null), img: !!e.img, dom: MK.dom(e.shadowRoot), foc: MK.lab(e.shadowRoot.activeElement || document.body).slice(0, 30) }; };
  MK.diff = (a, b) => { const o = []; for (const k of Object.keys(a)) if (a[k] !== b[k]) o.push(k === 'd' || k === 'c' || k === 'dom' ? k : `${k}:${String(a[k]).slice(0, 40)}→${String(b[k]).slice(0, 60)}`); return o; };
  /* 두 설정의 다른 곳 (경로 목록) */
  MK.paths = (a, b, p = '', L = []) => { if (L.length > 12) return L; if (a === b) return L; if (typeof a !== 'object' || typeof b !== 'object' || !a || !b || Array.isArray(a) !== Array.isArray(b)) { L.push(`${p}: ${J(a)?.slice(0, 50)} → ${J(b)?.slice(0, 50)}`); return L; } for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) MK.paths(a[k], b[k], p + '/' + k, L); return L; };
  const fin = (o, p, L) => { if (typeof o === 'number') { if (!Number.isFinite(o)) L.push('수가 아님 ' + p); } else if (o && typeof o === 'object') for (const k of Object.keys(o)) { if (L.length > 6) return; fin(o[k], p + '/' + k, L); } };
  /* 설정 하나의 불변식. 어긴 것의 목록 */
  MK.inv = (D, ed, tag = '') => {
    const L = []; if (!D) return L; fin(D, tag, L);
    const co = (q, n, p) => { for (let i = 0; i < n; i++) if (typeof q?.[i] !== 'number' || !Number.isFinite(q[i])) { L.push(`좌표가 비었음 ${tag}${p}[${i}]=${J(q?.[i])}`); return false; } return true; };
    const ids = new Set(); (D.rooms || []).forEach((r, i) => { if (!r.id || ids.has(r.id)) L.push(`방 id 겹침/없음 ${tag}rooms/${i} ${r.id}`); ids.add(r.id); (r.rects || []).forEach((q, n) => { if (co(q, 4, `rooms/${i}/rects/${n}`) && !(q[2] > q[0] && q[3] > q[1])) L.push(`방 크기 0 이하 ${tag}rooms/${i}/rects/${n} ${J(q.slice(0, 4))}`); }); });
    (D.windows || []).forEach((w, i) => { if (co(w, 4, `windows/${i}`) && !(w[2] > w[0] && w[3] > w[1])) L.push(`창 크기 0 이하 ${tag}windows/${i} ${J(w.slice(0, 4))}`); });
    (D.walls || []).forEach((w, i) => co(w, 4, `walls/${i}`)); (D.plan?.pass || []).forEach((w, i) => co(w, 4, `plan/pass/${i}`)); (D.plan?.base || []).forEach((w, i) => co(w, 4, `plan/base/${i}`));
    (D.furniture || []).forEach((f, i) => { co([f.x, f.z], 2, `furniture/${i}(${f.k})/xz`); if (f.o) co(f.o, 4, `furniture/${i}/o`); if (f.room && !ids.has(f.room)) L.push(`가구의 방이 없음 ${tag}furniture/${i} ${f.room}`); if (typeof f.k !== 'string' || !f.k) L.push(`가구 종류 없음 ${tag}furniture/${i}`); });
    const es = new Set(); (D.devices || []).forEach((v, i) => { if (!ids.has(v.r)) L.push(`기기의 방이 없음 ${tag}devices/${i} ${v.e} r=${v.r}`); if (v.p) co(v.p, 2, `devices/${i}/p`); if (es.has(v.e)) L.push(`기기 겹침 ${tag}${v.e}`); es.add(v.e); });
    return L;
  };
  /* 저장될 설정이 형식 검사를 통과하는지, 형식 검사가 값을 바꾸는지 */
  MK.vet = (ed, o) => { const c = structuredClone(o), r = ed.vet(c); const L = r.er.map((x) => '형식 오류: ' + x); if (r.c) { const P = MK.paths(o, r.c).filter((x) => !/\/n: undefined/.test(x)).filter((x) => { const m = /: (-?[\d.]+) → (-?[\d.]+)$/.exec(x); return !(m && Math.abs(m[1] - m[2]) < 0.0015); /* 1mm 반올림 */ }); for (const x of P.slice(0, 4)) L.push('형식 검사가 값을 바꿈 ' + x); } return L; };
  /* 집 밖: 기기는 제 방 안, 가구는 집 둘레 0.6m 안 */
  MK.out = (D) => { const R = (D.rooms || []).flatMap((r) => r.rects), o = {}; if (!R.length) return o; const bx = [Math.min(...R.map((q) => q[0])), Math.min(...R.map((q) => q[1])), Math.max(...R.map((q) => q[2])), Math.max(...R.map((q) => q[3]))]; const inn = (x, z, q, m) => x >= q[0] - m && x <= q[2] + m && z >= q[1] - m && z <= q[3] + m; (D.devices || []).forEach((v) => { const r = D.rooms.find((r) => r.id === v.r); if (v.p && r && !r.rects.some((q) => inn(v.p[0], v.p[1], q, 0.31))) o['dev ' + v.e] = J(v.p.slice(0, 2)); }); (D.furniture || []).forEach((f, i) => { if (!inn(f.x, f.z, bx, 0.6)) o['fur ' + (f.id || '') + f.k + (f.o ? 'door' : '')+ '#' + J([f.w, f.d, f.nm || '', f.c || ''])] = J([f.x, f.z]); }); return o; };
})();
