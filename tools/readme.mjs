/* docs의 전체 내용을 README의 접힌 구역으로 넣음. docs를 고친 뒤: node tools/readme.mjs (--check: 맞는지만 봄) */
import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const R = fileURLToPath(new URL('../', import.meta.url)), A = '<!-- 여기부터는 docs에서 만듭니다. docs를 고치고 node tools/readme.mjs -->', Z = '<!-- 여기까지 -->';
const S = [['install', '설치하고 집 만들기', '그림으로 따라 하기, 이미 있는 대시보드에 넣기'], ['edit', '우리 집으로 고치기', '방, 가구, 높이, 화면 색, 단축키, 내 사진과 3D 파일'], ['devices', '기기와 화면 움직이기', '매일 쓰는 법, 기기별로 되는 일, 마우스와 터치, 제한'], ['ai', 'AI로 만들기', '준비할 사진과 순서'], ['troubleshooting', '문제 해결', '목록에 없을 때, 방이 엉뚱할 때, 로그 보기'], ['privacy', '개인정보와 보안', '무엇을 저장하고 무엇을 보내지 않는지']];
const body = (n) => fs.readFileSync(`${R}docs/${n}.md`, 'utf8').replace(/^# .*\n+/, '').replace(/^\[처음으로\]\(\.\.\/README\.md\)\n+/m, '').replace(/^(#{2,4}) /gm, '#$1 ').replace(/\]\((?!https?:|#|\.\.\/)([^)]+)\)/g, '](docs/$1)').replace(/\]\(\.\.\//g, '](').trim();
const all = `${A}\n\n${S.map(([n, t, d]) => `<details>\n<summary><b>${t}</b> · ${d}</summary>\n\n${body(n)}\n\n</details>`).join('\n\n')}\n\n${Z}`;
const f = R + 'README.md', o = fs.readFileSync(f, 'utf8'), i = o.indexOf(A), j = o.indexOf(Z); if (i < 0 || j < 0) { console.log('실패 README에 넣을 자리가 없습니다'); process.exit(1); }
const t = o.slice(0, i) + all + o.slice(j + Z.length); if (process.argv.includes('--check')) { if (t !== o) { console.log('실패 README가 docs와 다릅니다. node tools/readme.mjs 를 실행하세요'); process.exit(1); } console.log('README와 docs가 같음'); } else { fs.writeFileSync(f, t); console.log('README', t.split('\n').length, '줄'); }
