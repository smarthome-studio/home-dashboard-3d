/* 이름 하나뿐인 CSS 규칙(.x{…})이, 다른 뜻으로 켜고 끄는 상태 이름과 겹치지 않는지. 겹치면 상태가 바뀌는 순간 엉뚱한 모양이 걸림(알림 띠가 뜨면 카드 전체가 안 눌리던 일) */
import { readFileSync as rd, readdirSync } from 'fs'; import { fileURLToPath } from 'url';
const S = fileURLToPath(new URL('../src/', import.meta.url)), sets = { 카드: ['engine.js', ...readdirSync(S + 'season').filter((f) => f.endsWith('.js') && f !== 'mood.js').map((f) => 'season/' + f)], '편집 화면': readdirSync(S + 'editor').filter((f) => f.endsWith('.js')).map((f) => 'editor/' + f) }; let bad = 0, n = 0;
/* 켜고 끄는 바로 그 요소를 위한 규칙이라 괜찮은 것 */ const OK = new Set(['gn']);
for (const [k, F] of Object.entries(sets)) {
  const T = F.map((f) => rd(S + f, 'utf8')).join('\n'), bare = new Map(), tog = new Set();
  for (const m of T.matchAll(/(?:^|[},])\s*\.([a-zA-Z][\w-]*)\s*(?=[,{])[^{}]*\{([^}]*)\}/gm)) bare.set(m[1], m[2].slice(0, 70));
  for (const m of T.matchAll(/\.classList\.(?:toggle|add)\(((?:'[^']+'(?:, *)?)+)/g)) for (const c of m[1].matchAll(/'([^']+)'/g)) tog.add(c[1]);
  for (const c of tog) { n++; if (bare.has(c) && !OK.has(c)) { bad++; console.log(`실패 ${k}: 상태 이름 ${c}가 CSS 규칙 .${c}{${bare.get(c)}…}와 겹침`); } }
}
console.log(n < 20 ? '실패 상태 이름을 거의 못 찾음(시험이 낡음) ' + n : `통과 상태 이름 ${n}개 확인`); process.exit(bad || n < 20 ? 1 : 0);
