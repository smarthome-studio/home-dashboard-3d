/* AI에게 줄 자료와 설정 읽기. js-yaml(MIT) 포함. 편집 화면에서 필요할 때만 불러옴 */
import { load } from 'js-yaml';
import GUIDE from '../AI-GUIDE.md';
import EXAMPLE from '../example.yaml';
export { GUIDE, EXAMPLE };
/* 짧은 글이 수억 개로 불어나는 설정(YAML 별칭 폭탄)은 펼치기 전에 세어 보고 막음 */
const MAXT = 3e6, MAXN = 3e5;
export const parse = (t) => {
  if (t.length > MAXT) throw new Error('설정이 너무 깁니다'); const m = /```[a-z]*\n([\s\S]*?)```/i.exec(t), o = load((m ? m[1] : t).replace(/\t/g, '  ')); let n = 0;
  const w = (v, d) => { if (++n > MAXN || d > 20) throw new Error('설정이 비정상적으로 크거나 깊습니다. 믿을 수 있는 곳에서 받은 것인지 확인하세요'); if (v && typeof v === 'object') for (const q of Object.values(v)) w(q, d + 1); }; w(o, 0); return o;
};
