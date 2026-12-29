/* AI에게 줄 자료와 설정 읽기. js-yaml(MIT) 포함. 편집 화면에서 필요할 때만 불러옴 */
import { load } from 'js-yaml';
import GUIDE from '../AI-GUIDE.md';
import EXAMPLE from '../example.yaml';
export { GUIDE, EXAMPLE };
export const parse = (t) => { const m = /```[a-z]*\n([\s\S]*?)```/i.exec(t); return load((m ? m[1] : t).replace(/\t/g, '  ')); };
