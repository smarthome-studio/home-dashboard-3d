/* ── 비스듬한 벽: 방 네모의 모서리를 자름. q[6] = {nw|ne|se|sw: [가로 길이, 세로 길이, 창('win'|'big')]} ── */
const CNR = { nw: [0, 1, 1, 1], ne: [2, 1, -1, 1], se: [2, 3, -1, -1], sw: [0, 3, 1, -1] };
const cutL = (q) => { const o = q?.[6], R = []; if (!o || typeof o !== 'object') return R; const w = q[2] - q[0], h = q[3] - q[1]; for (const k in CNR) { const c = o[k]; if (!Array.isArray(c) || !(c[0] >= 0.05) || !(c[1] >= 0.05)) continue; const [i, j, dx, dz] = CNR[k]; R.push({ k, x: q[i], z: q[j], dx, dz, a: Math.min(c[0], w), b: Math.min(c[1], h), win: c[2] }); } /* 한 변의 두 모서리를 합쳐 변보다 길게 자르면 선이 엇갈리므로 비율대로 줄임 */ for (const [m, n, i, L] of [['nw', 'ne', 'a', w], ['sw', 'se', 'a', w], ['nw', 'sw', 'b', h], ['ne', 'se', 'b', h]]) { const p = R.find((e) => e.k === m), s = R.find((e) => e.k === n), t = p && s ? L / (p[i] + s[i]) : 1; if (t < 1 - 1e-6) { p[i] *= t; s[i] *= t; } } return R; };
const inQ = (q, x, z, e = 0) => x > q[0] - e && x < q[2] + e && z > q[1] - e && z < q[3] + e && cutL(q).every((c) => ((x - c.x) * c.dx) / c.a + ((z - c.z) * c.dz) / c.b > 1 - 1e-6 - e * Math.hypot(1 / c.a, 1 / c.b));
/* 네모의 실제 테두리 점들 (위에서 보아 시계 방향, 볼록) */
const outl = (q) => { const C = Object.fromEntries(cutL(q).map((c) => [c.k, c])), P = [], add = (x, z) => { const l = P[P.length - 1]; if (!l || Math.hypot(l[0] - x, l[1] - z) > 1e-4) P.push([x, z]); }; for (const k in CNR) { const [i, j] = CNR[k], c = C[k]; if (!c) add(q[i], q[j]); else { const h = [c.x + c.dx * c.a, c.z], v = [c.x, c.z + c.dz * c.b]; for (const p of k === 'nw' || k === 'se' ? [v, h] : [h, v]) add(...p); } } const f = P[0], l = P[P.length - 1]; if (P.length > 3 && Math.hypot(f[0] - l[0], f[1] - l[1]) < 1e-4) P.pop(); return P; };
/* 사방으로 m만큼 넓힌 네모. 잘린 선도 같은 거리만큼 밀려남 */
const grow = (q, m) => { const g = [q[0] - m, q[1] - m, q[2] + m, q[3] + m], o = {}; for (const c of cutL(q)) { const K = 1 + m * (1 / c.a + 1 / c.b - Math.hypot(1 / c.a, 1 / c.b)); o[c.k] = [c.a * K, c.b * K, c.win]; } if (q[6]) { g[4] = q[4] ?? null; g[5] = q[5] || 0; g[6] = o; } return g; };
const areaP = (P) => Math.abs(P.reduce((s, p, i) => { const n = P[(i + 1) % P.length]; return s + p[0] * n[1] - n[0] * p[1]; }, 0)) / 2;
const cenP = (P) => { let a = 0, x = 0, z = 0; P.forEach((p, i) => { const n = P[(i + 1) % P.length], c = p[0] * n[1] - n[0] * p[1]; a += c; x += (p[0] + n[0]) * c; z += (p[1] + n[1]) * c; }); return Math.abs(a) < 1e-6 ? P[0] : [x / (3 * a), z / (3 * a)]; };
/* 볼록한 두 모양이 겹친 부분 */
const clipP = (A, B) => { const s = Math.sign(B.reduce((t, p, i) => { const n = B[(i + 1) % B.length]; return t + p[0] * n[1] - n[0] * p[1]; }, 0)); let R = A; for (let i = 0; i < B.length && R.length; i++) { const a = B[i], b = B[(i + 1) % B.length], sd = (p) => s * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])), O = []; R.forEach((p, k) => { const n = R[(k + 1) % R.length], u = sd(p), v = sd(n); if (u >= 0) O.push(p); if (u * v < 0) { const t = u / (u - v); O.push([p[0] + (n[0] - p[0]) * t, p[1] + (n[1] - p[1]) * t]); } }); R = O; } return R; };
/* 비스듬한 벽 목록. P→Q가 방 안쪽 선, n은 바깥 방향, o는 건너편 방(없으면 집 밖), poly는 벽이 차지하는 바닥 모양 */
const slant = (rooms) => {
  const L = [], own = (x, z, no) => rooms.find((r) => (r.rects || []).some((q) => q !== no && inQ(q, x, z)));
  for (const r of rooms) (r.rects || []).forEach((q, ri) => { for (const c of cutL(q)) {
    const P = [c.x + c.dx * c.a, c.z], Q = [c.x, c.z + c.dz * c.b], l = Math.hypot(c.a, c.b), n = [(-c.dx * c.b) / l, (-c.dz * c.a) / l], M = [(P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2], o = own(M[0] + n[0] * 0.08, M[1] + n[1] * 0.08, q) || null;
    if (o && (o === r || (o.group && o.group === r.group))) continue; if (L.some((e) => Math.hypot(e.M[0] - M[0], e.M[1] - M[1]) < 0.06 && Math.abs(e.n[0] * n[0] + e.n[1] * n[1]) > 0.99)) continue;
    const d = { r, o, q, ri, k: c.k, P, Q, M, n, l, win: o ? null : c.win }, u = [(Q[0] - P[0]) / l, (Q[1] - P[1]) / l], at = (p, a, b) => [p[0] + u[0] * a + n[0] * b, p[1] + u[1] * a + n[1] * b];
    if (o) { d.t = [-0.05, 0.05]; d.poly = [at(P, -0.03, -0.05), at(P, -0.03, 0.05), at(Q, 0.03, 0.05), at(Q, 0.03, -0.05)]; d.A = []; d.Z = []; d.J = [P, Q]; }
    else { const g = cutL(grow(q, 0.2)).find((e) => e.k === c.k), P1 = [g.x + g.dx * g.a, g.z], Q1 = [g.x, g.z + g.dz * g.b], cp = !own(P[0] + c.dx * 0.03, P[1] - c.dz * 0.1, q), cq = !own(Q[0] - c.dx * 0.1, Q[1] + c.dz * 0.03, q), full = c.a > q[2] - q[0] - 0.01, fv = c.b > q[3] - q[1] - 0.01; d.t = [0, 0.2]; /* 옆이 다른 방이면 그 벽 속으로 조금 넣어 이음에 틈이 없게 */ d.A = cp && !full ? [[P[0] + c.dx * 0.01, P[1] - c.dz * 0.2], P1] : [at(P, -0.06, 0), at(P, -0.06, 0.2)]; d.Z = cq && !fv ? [Q1, [Q[0] - c.dx * 0.2, Q[1] + c.dz * 0.01]] : [at(Q, 0.06, 0.2), at(Q, 0.06, 0)]; d.poly = [P, ...d.A, ...d.Z, Q]; if (!(cp && !full)) (d.J = []).push(P); if (!(cq && !fv)) (d.J ||= []).push(Q); }
    d.at = (a, b) => at(P, a, b); L.push(d);
  } });
  return L;
};
