/* AI에게 줄 자료와 설정 읽기. js-yaml(MIT) 포함. 편집 화면에서 필요할 때만 불러옴 */
import { load } from 'js-yaml';
import GUIDE from '../AI-GUIDE.md';
import EXAMPLE from '../example.yaml';
export { GUIDE, EXAMPLE };
/* 물건 하나를 만들 때 AI에게 주는 규칙. 지시서의 그 자리를 그대로 써서 설명이 둘로 갈라지지 않게 함 */
export const MAKE = GUIDE.slice(GUIDE.indexOf('\n## models') + 1, GUIDE.indexOf('\n## furniture'));
/* 짧은 글이 수억 개로 불어나는 설정(YAML 별칭 폭탄)은 펼치기 전에 세어 보고 막음 */
const MAXT = 3e6, MAXN = 3e5;
/* 코드 블록을 닫는 줄이 없었는지. 답이 중간에 끊겼을 때 알려 주는 데 씀 */
export let cut = false;
export const parse = (t) => {
  cut = false;
  if (t.length > MAXT) throw new Error('설정이 너무 깁니다');
  /* 코드 블록이 여럿이면 rooms가 든 것 가운데 가장 긴 것. 닫는 줄이 없으면(답이 끊김) 끝까지 */
  const B = [...t.matchAll(/```[^\n]*\n([\s\S]*?)(?:```|$)/g)].map((q) => Object.assign(new String(q[1]), { cut: !q[0].slice(3).endsWith('```') })), R = B.filter((q) => /["']?rooms["']?\s*:/.test(q)).sort((a, b) => b.length - a.length), P = R[0] ?? B[0], s = String(P ?? t).replace(/\t/g, '  ').replace(/\u00a0/g, ' ') /* 웹 화면에서 복사하면 섞이는 빈칸 */
    /* 따옴표 없는 색. YAML에서 #은 주석이라 말없이 사라짐: wall: #e8dcc8, {k: sofa, c: #d3c6b1} */.replace(/^(\s*(?:-\s+)?\w+:[ ]+)(#[0-9a-f]{3,8})(?=\s*(?:#.*)?$)/gim, '$1"$2"').replace(/([{,]\s*\w+:\s*)(#[0-9a-f]{3,8})(?=\s*[,}])/gi, '$1"$2"'); let o, n = 0;
  cut = !!P?.cut;
  try { o = load(s); } catch (e) {
    /* JSON에 주석이나 끝 쉼표를 단 답 */ if (/^\s*\{/.test(s)) try { o = load(s.replace(/^\s*\/\/.*$/gm, '').replace(/([,\[{}\]"\d])[ \t]*\/\/[^\n"]*$/gm, '$1').replace(/,(\s*[}\]])/g, '$1')); } catch { /* 원래 오류로 */ }
    if (!o) { e.at = e.mark && s.split('\n')[e.mark.line]?.trim().slice(0, 40); throw e; }
  }
  const w = (v, d) => { if (++n > MAXN || d > 20) throw new Error('설정이 비정상적으로 크거나 깊습니다. 믿을 수 있는 곳에서 받은 것인지 확인하세요'); if (v && typeof v === 'object') for (const q of Object.values(v)) w(q, d + 1); }; w(o, 0); return o;
};
