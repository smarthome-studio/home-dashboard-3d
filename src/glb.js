/* GLB·glTF 파일을 읽어 카드가 쓸 수 있는 조각으로 바꿈. 같은 주소(HA 안)의 파일만 읽음. three.js GLTFLoader(MIT) 포함 */
import * as T from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
const C = new Map(), MAX = 40e6, TRI = 500000;
const own = (u) => { try { const q = new URL(u, location.href); return /^(blob|data):$/.test(q.protocol) || q.origin === location.origin; } catch { return false; } };
/* 3D 파일이 부르는 그림·데이터도 /local/ 안의 것만. 남이 만든 파일이 HA의 다른 주소(/api 등)를 부르지 못하게 */
const inLocal = (u) => { try { const q = new URL(u, location.href); return /^(blob|data):$/.test(q.protocol) || (q.origin === location.origin && q.pathname.startsWith('/local/') && !/%2f|%5c/i.test(q.pathname)); } catch { return false; } };
export const okUrl = (u) => typeof u === 'string' && /^\/(?![\/\\])/.test(u) && own(u) && /\.(glb|gltf)(\?|$)/i.test(u);
const read = async (u) => {
  if (typeof u !== 'string' || !/^\/local\/[^\\%\t\n\r]+$/.test(u) || !new URL(u, location.origin).pathname.startsWith('/local/')) throw new Error('/local/ 로 시작하는 파일만 넣을 수 있습니다');
  if (!okUrl(u)) throw new Error('/local/로 시작하는 .glb 또는 .gltf 주소만 쓸 수 있습니다');
  const r = await fetch(u, { redirect: 'error', signal: AbortSignal.timeout?.(20000) }); if (r.status === 404) throw new Error('파일이 없습니다. /config/www/ 폴더에 넣었는지, 이름의 대소문자가 같은지 확인하세요'); if (!r.ok) throw new Error('파일을 받지 못했습니다 (' + r.status + ')');
  if (+r.headers.get('content-length') > MAX) throw new Error('파일이 40MB를 넘습니다. 더 작은 파일을 쓰세요'); const b = await r.arrayBuffer(); if (b.byteLength > MAX) throw new Error('파일이 40MB를 넘습니다. 더 작은 파일을 쓰세요');
  const mg = new T.LoadingManager(); mg.setURLModifier((x) => (inLocal(x) ? x : 'data:,')); const L = new GLTFLoader(mg); let G; try { G = await L.parseAsync(b, T.LoaderUtils.extractUrlBase(u)); } catch (e) { const m = String(e?.message || e); throw new Error(/draco|ktx2|meshopt|basisu/i.test(m) ? '압축된(Draco, KTX2, Meshopt) 파일은 열 수 없습니다. 압축 없이 내보낸 GLB를 쓰세요' : '3D 파일을 읽지 못했습니다: ' + m.slice(0, 90)); }
  const S = G.scene || G.scenes?.[0]; if (!S) throw new Error('파일 안에 모양이 없습니다'); S.updateMatrixWorld(true); const P = [], B = new T.Box3(), v = new T.Vector3(); let tri = 0;
  S.traverse((o) => {
    if (!o.isMesh || !o.visible) return; const g = o.geometry, a = g.attributes, n = a.position?.count; if (!n) return; tri += (g.index ? g.index.count : n) / 3; if (tri > TRI) throw new Error('모양이 너무 복잡합니다(삼각형 ' + Math.round(tri / 1000) + '천 개 이상). 휴대폰에서 멈출 수 있어 막았습니다'); const m = [].concat(o.material)[0] || {}, I = g.index ? Array.from(g.index.array) : Array.from({ length: n }, (_, i) => i), q = new T.BufferGeometry(), p = new Float32Array(n * 3), u2 = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { o.getVertexPosition(i, v).applyMatrix4(o.matrixWorld); if (!Number.isFinite(v.x + v.y + v.z)) v.set(0, 0, 0); v.toArray(p, i * 3); B.expandByPoint(v); if (a.uv) { u2[i * 2] = a.uv.getX(i); u2[i * 2 + 1] = a.uv.getY(i); } } if (o.matrixWorld.determinant() < 0) for (let i = 0; i < I.length; i += 3) [I[i + 1], I[i + 2]] = [I[i + 2], I[i + 1]];
    q.setAttribute('position', new T.BufferAttribute(p, 3)); q.setAttribute('uv', new T.BufferAttribute(u2, 2)); q.setIndex(I);
    if (a.normal && !o.isSkinnedMesh) { const N = new Float32Array(n * 3), k = new T.Matrix3().getNormalMatrix(o.matrixWorld); for (let i = 0; i < n; i++) v.fromBufferAttribute(a.normal, i).applyMatrix3(k).normalize().toArray(N, i * 3); q.setAttribute('normal', new T.BufferAttribute(N, 3)); } else q.computeVertexNormals();
    const c = (m.color || new T.Color(0.8, 0.8, 0.8)).clone(); if (a.color && !m.map) { let r = 0, e = 0, l = 0; for (let i = 0; i < n; i++) { r += a.color.getX(i); e += a.color.getY(i); l += a.color.getZ(i); } c.multiply(new T.Color(r / n, e / n, l / n)); } if (m.map) m.map.name = m.map.name || m.uuid;
    P.push({ g: q, c: '#' + c.getHexString(), map: m.map || null, id: m.uuid || o.uuid, r: m.roughness ?? 0.8, m: Math.min(m.metalness ?? 0, 0.6), a: m.transparent ? Math.min(m.opacity ?? 1, 0.99) : 0, cut: m.alphaTest || 0, two: m.side === T.DoubleSide });
  });
  if (!P.length) throw new Error('파일 안에 모양이 없습니다'); const s = B.getSize(new T.Vector3()), c = B.getCenter(new T.Vector3()); for (const q of P) q.g.translate(-c.x, -B.min.y, -c.z);
  return { n: [s.x, s.y, s.z].map((x) => Math.max(x, 1e-4)), p: P, tri: Math.round(tri), size: b.byteLength };
};
/* 같은 파일은 한 번만 읽음. 실패는 기억하지 않아 파일을 넣고 다시 시도할 수 있음 */
export const load = (u) => { if (!C.has(u)) { if (C.size > 60) C.delete(C.keys().next().value); C.set(u, read(u).then((q) => (C.set(u + '#', q), q), (e) => { C.delete(u); throw e; })); } return C.get(u); };
export const got = (u) => C.get(u + '#') || null;
