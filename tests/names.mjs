/* 선언하지 않은 이름을 쓰는 곳 찾기 (눌러 봐야만 드러나는 오류를 막음). node tests/names.mjs */
import ts from 'typescript'; import { fileURLToPath } from 'url';
const D = fileURLToPath(new URL('../dist/', import.meta.url)), F = ['home-dashboard-3d.js', 'home-dashboard-3d-editor.js'].map((f) => (process.argv[2] || D) + f).filter((f) => ts.sys.fileExists(f));
const P = ts.createProgram(F, { allowJs: true, checkJs: true, noEmit: true, noResolve: true, skipLibCheck: true, types: [], target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ES2022, lib: ['lib.es2023.d.ts', 'lib.dom.d.ts', 'lib.dom.iterable.d.ts'] });
/* 2304·2662·2663·18004 이름 없음, 2552 이름 없음(비슷한 이름 제안), 2448 선언 전 사용, 2588 상수에 대입, 1117 같은 키 두 번 */
const B = F.flatMap((f) => ts.getPreEmitDiagnostics(P, P.getSourceFile(f))).filter((d) => [2304, 2552, 2662, 2663, 18004, 2448, 2588, 1117].includes(d.code) || (d.code < 2000 && d.code !== 1117));
for (const d of B) { const { line } = d.file.getLineAndCharacterOfPosition(d.start); console.log(`실패 ${d.file.fileName.split('/').pop()}:${line + 1} ${ts.flattenDiagnosticMessageText(d.messageText, ' ')}`); }
console.log(`이름 검사 끝: ${B.length}건`); process.exit(B.length ? 1 : 0);
