/* 이벤트 모형을 가볍게: 만드는 함수는 그대로 두고, 움직이지 않는 조각들을 미리 줄이고 합쳐 둔 것(props.bin)으로 바꿔 끼움.
   굴곡의 방향(법선)과 색은 정밀한 모형의 것을 그대로 쓰므로 면이 줄어도 둥글게 보임. 파일이 없거나 맞지 않으면 원래 모형을 그대로 씀 */
import * as W from './props.js'; import BIN from './props.bin.gz'; import LAN from './lantern.webp';
const T = W.T;
/* 묶는 규칙은 굽는 쪽과 쓰는 쪽이 같은 함수를 씀 */
export function plan(root, solo) {
  const live = new Set([root]), lm = new Set(), seen = new Set(), walk = (v, d = 0) => { if (!v || typeof v !== 'object' || seen.has(v) || d > 4) return; if (v.isObject3D) return void live.add(v); if (v.isMaterial) return void lm.add(v); if (v.isTexture || ArrayBuffer.isView(v)) return; seen.add(v); for (const k of Object.values(v)) walk(k, d + 1); };
  root.traverse((o) => { for (const k of Object.values(o.userData)) walk(k); }); live.forEach((o) => o.isMesh && lm.add(o.material)); root.updateMatrixWorld(true);
  const ids = new Map(), id = (t) => (t ? (ids.has(t) || ids.set(t, ids.size + 1), ids.get(t)) : 0), G = new Map(), inv = new Map();
  root.traverse((m) => { if (!m.isMesh || Array.isArray(m.material)) return; const a = m.material; let w = m; while (!live.has(w)) w = w.parent; const own = solo || w === m, l = own || lm.has(a) || a.transparent || a.onBeforeCompile !== T.Material.prototype.onBeforeCompile;
    const k = [own ? 'm' + m.id : 'o' + w.id, l ? 'l' + a.id : [a.type, a.side, a.flatShading, a.roughness, a.metalness, a.clearcoat, a.clearcoatRoughness, a.transmission, a.sheen, a.sheenRoughness, a.sheenColor?.getHex(), a.alphaTest, a.depthWrite, a.toneMapped, ...['map', 'emissiveMap', 'bumpMap', 'normalMap', 'alphaMap', 'roughnessMap'].map((q) => id(a[q]))].join(), m.castShadow, m.receiveShadow, m.renderOrder, m.layers.mask, m.visible].join('|');
    let g = G.get(k); if (!g) G.set(k, (g = { w, own, live: l, mat: a, src: [] })); g.src.push(m); });
  return [...G.values()];
}
let LIB = null;
/* 모형 파일은 이 파일 안에 눌러 담겨 있음. 풀지 못하는 브라우저에서는 정밀한 원래 모형을 그 자리에서 만듦(느리지만 같은 모습) */
export const load = async () => { if (LIB) return; try { const b = await new Response(new Blob([BIN]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), n = new DataView(b).getUint32(0, true); LIB = { J: JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), b, o: 4 + n + ((4 - (n % 4)) % 4) }; W.lite.on = true; } catch (e) { LIB = null; } };
/* 연등 다섯 가지의 낮과 밤을 미리 찍어 둔 그림. 풀기는 다른 스레드에서 */
export const lantern = () => createImageBitmap(new Blob([LAN], { type: 'image/webp' }));
const LUT = new Uint16Array(256).map((_, i) => { const c = i / 255; return Math.round(65535 * (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)); });
const geo = (r) => { const g = new T.BufferGeometry(), at = (q, K) => new K(LIB.b, LIB.o + q[0], q[1]), lin = (q) => { const s = at(q, Uint8Array), d = new Uint16Array(s.length); for (let i = 0; i < s.length; i++) d[i] = LUT[s[i]]; return new T.BufferAttribute(d, 3, true); };
  const P = at(r.p, Uint16Array), p = new Float32Array(P.length); for (let i = 0; i < p.length; i++) p[i] = r.b[i % 3] + (P[i] / 65535) * r.b[3 + (i % 3)]; g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(at(r.n, Int8Array), 4, true)); if (r.c) g.setAttribute('color', lin(r.c)); if (r.e) g.setAttribute('em', lin(r.e)); if (r.u) { const U = at(r.u, Uint16Array), u = new Float32Array(U.length); for (let i = 0; i < u.length; i++) u[i] = r.ub[i % 2] + (U[i] / 65535) * r.ub[2 + (i % 2)]; g.setAttribute('uv', new T.BufferAttribute(u, 2)); } g.setIndex(new T.BufferAttribute(at(r.i, Uint16Array), 1)); return g; };
const baked = (a, r) => { const m = a.clone(); m.color?.set('#fff'); m.vertexColors = true; if (r.e) { m.emissive.setRGB(r.ek, r.ek, r.ek); m.emissiveIntensity = 1; m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec3 em; varying vec3 vEm;\nvoid main() { vEm = em;'); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying vec3 vEm;\nvoid main() {').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= vEm;'); }; m.customProgramCacheKey = () => 'em'; } else if (m.emissive) m.emissive.set(0); return m; };
export function fit(key, o, solo) {
  const R = LIB?.J[key]; if (!R) return o; const L = plan(o, solo); if (L.length !== R.length || L.some((g, i) => g.src.length !== R[i].k)) return o;
  L.forEach((g, i) => { const r = R[i], s = g.src[0]; if (!r.i) return; const q = geo(r); if (g.own && !s.isInstancedMesh) { s.geometry.dispose(); s.geometry = q; return; } const n = new T.Mesh(q, g.live ? g.mat : baked(g.mat, r)); Object.assign(n, { castShadow: s.castShadow, receiveShadow: s.receiveShadow, renderOrder: s.renderOrder, visible: s.visible, frustumCulled: false }); n.layers.mask = s.layers.mask; for (const m of g.src) { m.removeFromParent(); m.geometry.dispose(); m.dispose?.(); } g.w.add(n); });
  return o;
}

export const W3 = { ...W };
for (const k of 'buddha moktak pole hibiscus lounge picnic pinwheels teddy carnations nuts persimmon jack wine trolley bunch wreath magpie'.split(' ')) W3[k] = (...a) => {
  const o = W[k](...a), Q = o.userData.jack; /* 불빛을 호박 모양만큼 지울 때 쓰는 점. 조각을 바꿔 끼우기 전에 재 둠 */
  if (Q) Q.userData.hp = [0, 2].map((i) => { const m = Q.children[i], A = m.geometry.attributes.position, st = Math.max(1, Math.floor(A.count / 260)), L = [], v = new T.Vector3(); m.updateMatrix(); for (let j = 0; j < A.count; j += st) { v.fromBufferAttribute(A, j).applyMatrix4(m.matrix); L.push(v.x, v.y, v.z); } return L; });
  return fit(k + JSON.stringify(a), o, k === 'magpie');
};
