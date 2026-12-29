/* 벽 계산. 좌표는 미터, 상자는 모두 [x0, z0, x1, z1] */
const OUT = 0.2, INN = 0.1, EPS = 0.012;
const r3 = (v) => Math.round(v * 1000) / 1000;
const uniq = (a) => { const s = [...a].sort((p, q) => p - q), o = []; for (const v of s) if (!o.length || v - o[o.length - 1] > EPS) o.push(v); return o; };
const mid = (a, i) => (a[i] + a[i + 1]) / 2;
const has = (b, x, z) => x > b[0] && x < b[2] && z > b[1] && z < b[3];
/* 방 사각형 → 벽 상자. 바깥벽은 방 밖으로 20cm, 방 사이 벽은 경계 가운데 10cm. 같은 group이면 벽을 세우지 않음 */
function roomWalls(rooms) {
  const R = rooms.flatMap((r) => (r.rects || []).map((q) => [q, r.group || r.id])); if (!R.length) return [];
  const CT = R.flatMap(([q]) => cutL(q)), xs = uniq([...R.flatMap(([q]) => [q[0], q[2]]), ...CT.map((c) => c.x + c.dx * c.a)]), zs = uniq([...R.flatMap(([q]) => [q[1], q[3]]), ...CT.map((c) => c.z + c.dz * c.b)]), nx = xs.length - 1, nz = zs.length - 1;
  const C = Array.from({ length: nx }, (_, i) => Array.from({ length: nz }, (_, j) => R.find(([q]) => inQ(q, mid(xs, i), mid(zs, j)))?.[1] ?? null));
  /* 잘린 모서리가 있으면 칸 가운데가 아니라 벽 바로 옆이 누구 방인지로 봄 */
  const own = (x, z) => R.find(([q]) => inQ(q, x, z))?.[1] ?? null, at = (i, j) => (i < 0 || j < 0 || i >= nx || j >= nz ? null : C[i][j]), B = [], S = new Set();
  /* 방 사이에 남은 좁은 틈(35cm 이하)은 통째로 벽으로 채움 */
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) if (at(i, j) === null) {
    let a = i, b = i; while (a > 0 && at(a - 1, j) === null) a--; while (b < nx - 1 && at(b + 1, j) === null) b++; if (at(a - 1, j) !== null && at(b + 1, j) !== null && xs[b + 1] - xs[a] <= 0.35) { S.add(i + ',' + j); continue; }
    a = b = j; while (a > 0 && at(i, a - 1) === null) a--; while (b < nz - 1 && at(i, b + 1) === null) b++; if (at(i, a - 1) !== null && at(i, b + 1) !== null && zs[b + 1] - zs[a] <= 0.35) S.add(i + ',' + j);
  }
  const sol = (i, j) => S.has(i + ',' + j); for (const k of S) { const [i, j] = k.split(',').map(Number); B.push([xs[i], zs[j], xs[i + 1], zs[j + 1]]); }
  const V = {}, H = {}, put = (M, k, a, b) => { const o = (M[k] ||= [a, b]); o[0] = Math.min(o[0], a); o[1] = Math.max(o[1], b); };
  const span = (l, r, c) => (l !== null && r !== null ? [c - INN / 2, c + INN / 2] : l === null ? [c - OUT, c] : [c, c + OUT]);
  for (let i = 0; i <= nx; i++) for (let j = 0; j < nz; j++) { const l = CT.length ? own(xs[i] - 0.014, mid(zs, j)) : at(i - 1, j), r = CT.length ? own(xs[i] + 0.014, mid(zs, j)) : at(i, j); const q = sol(i - 1, j), w = sol(i, j); if (l === r && q === w || q && (w || r !== null) || w && l !== null) continue; const [a, b] = q ? [xs[i], xs[i] + OUT] : w ? [xs[i] - OUT, xs[i]] : span(l, r, xs[i]); B.push([a, zs[j], b, zs[j + 1]]); put(V, i + ',' + j, a, b); put(V, i + ',' + (j + 1), a, b); }
  for (let j = 0; j <= nz; j++) for (let i = 0; i < nx; i++) { const l = CT.length ? own(mid(xs, i), zs[j] - 0.014) : at(i, j - 1), r = CT.length ? own(mid(xs, i), zs[j] + 0.014) : at(i, j); const q = sol(i, j - 1), w = sol(i, j); if (l === r && q === w || q && (w || r !== null) || w && l !== null) continue; const [a, b] = q ? [zs[j], zs[j] + OUT] : w ? [zs[j] - OUT, zs[j]] : span(l, r, zs[j]); B.push([xs[i], a, xs[i + 1], b]); put(H, i + ',' + j, a, b); put(H, i + 1 + ',' + j, a, b); }
  /* 비스듬한 벽이 다른 방의 벽과 만나는 자리는 작은 기둥으로 이음 */
  if (CT.length) for (const s of slant(rooms)) for (const [x, z] of s.J || []) B.push([x - 0.05, z - 0.05, x + 0.05, z + 0.05]);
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
  const cut = (t) => { const L = solid.filter((q) => (ver ? t > q[1] - 1e-4 && t < q[3] + 1e-4 : t > q[0] - 1e-4 && t < q[2] + 1e-4)).map((q) => (ver ? [q[0], q[2]] : [q[1], q[3]])).sort((p, q) => p[0] - q[0]), m = []; for (const q of L) { const e = m[m.length - 1]; if (e && q[0] <= e[1] + EPS) e[1] = Math.max(e[1], q[1]); else m.push([...q]); } return m; };
  for (const [p, q] of cut((a + b) / 2)) { if (q - p > 0.45) continue; const d = Math.max(p - c0, c0 - q, 0); iv.push([d, Math.abs((p + q) / 2 - c0), p, q]); }
  iv.sort((p, q) => p[0] - q[0] || p[1] - q[1]); const e = iv[0]; if (!e || e[0] > tol) return null;
  return (ver ? [e[2], a, e[3], b] : [a, e[2], b, e[3]]).map(r3);
}
/* 문을 놓을 수 있는 벽의 한 줄 전체 길이 [시작, 끝]. 다른 벽과 만나는 곳은 넘지 않음 */
function run(solid, o, ver) {
  const c = ver ? (o[0] + o[2]) / 2 : (o[1] + o[3]) / 2, t = ver ? (o[1] + o[3]) / 2 : (o[0] + o[2]) / 2, w = ver ? o[2] - o[0] : o[3] - o[1], ok = (v) => { const f = fit(solid, ver ? [c - 0.01, v - 0.02, c + 0.01, v + 0.02] : [v - 0.02, c - 0.01, v + 0.02, c + 0.01], ver, 0.02); return f && Math.min(ver ? f[2] : f[3], c + w / 2) - Math.max(ver ? f[0] : f[1], c - w / 2) > w * 0.5; };
  let a = t, b = t; while (ok(a - 0.05) && t - a < 30) a -= 0.05; while (ok(b + 0.05) && b - t < 30) b += 0.05; return [r3(a), r3(b)];
}
