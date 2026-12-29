/* 코드 규칙 검사. node tests/names.mjs [dist 폴더]
   1) 선언하지 않은 이름, 상수에 대입, 없는 this.메서드() 2) 태그가 든 글자는 $h로만, innerHTML은 put 안에서만 */
import ts from 'typescript'; import { fileURLToPath } from 'url';
const D = process.argv[2] || fileURLToPath(new URL('../dist/', import.meta.url)), F = ['home-dashboard-3d.js', 'home-dashboard-3d-editor.js'].map((f) => D + f).filter((f) => ts.sys.fileExists(f)), K = ts.SyntaxKind;
const P = ts.createProgram(F, { allowJs: true, checkJs: true, noEmit: true, noResolve: true, skipLibCheck: true, types: [], target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ES2022, lib: ['lib.es2023.d.ts', 'lib.dom.d.ts', 'lib.dom.iterable.d.ts'] });
const B = [], say = (s, n, m) => B.push(`${s.fileName.split('/').pop()}:${s.getLineAndCharacterOfPosition(n.getStart ? n.getStart() : n).line + 1} ${m}`);
for (const f of F) {
  const s = P.getSourceFile(f); for (const d of ts.getPreEmitDiagnostics(P, s)) if ([2304, 2552, 2662, 2663, 18004, 2448, 2588, 1117].includes(d.code) || d.code < 2000) say(s, d.start, ts.flattenDiagnosticMessageText(d.messageText, ' '));
  (function v(n, inPut) {
    if (ts.isVariableDeclaration(n) && n.name.getText() === 'put') inPut = true;
    if (ts.isPropertyAccessExpression(n) && /^(innerHTML|outerHTML|insertAdjacentHTML)$/.test(n.name.text) && !inPut) say(s, n, `${n.name.text}은 put()으로만 씁니다`);
    if (ts.isClassLike(n)) { const M = new Set(), nm = (m) => m.name?.getText(); for (const m of n.members) if (ts.isMethodDeclaration(m)) { if (M.has(nm(m))) say(s, m, `메서드 ${nm(m)}이 두 번 있어 앞엣것이 사라집니다`); M.add(nm(m)); } ts.forEachChild(n, function f(q) { if (ts.isClassLike(q)) return; if (ts.isBinaryExpression(q) && q.operatorToken.kind === ts.SyntaxKind.EqualsToken && ts.isPropertyAccessExpression(q.left) && q.left.expression.kind === ts.SyntaxKind.ThisKeyword && M.has(q.left.name.text)) say(s, q, `this.${q.left.name.text}에 값을 넣어 같은 이름의 메서드가 가려집니다`); ts.forEachChild(q, f); }); }
    /* 태그처럼 생긴 글자는 어떤 모양이든(중간에 값이 끼어 끊겨도) $h 안에만 있어야 함 */
    if ((ts.isTemplateExpression(n) || ts.isNoSubstitutionTemplateLiteral(n) || ts.isStringLiteral(n)) && /<\/?(div|span|i|b|u|p|s|q|em|small|h[1-6]|button|section|svg|path|ha-icon|img|input|time|header|canvas|circle|rect|g|text)(?=[\s>/]|$)/i.test(ts.isTemplateExpression(n) ? [n.head, ...n.templateSpans.map((q) => q.literal)].map((q) => q.text).join('\u0001') : n.text) && !(ts.isTaggedTemplateExpression(n.parent) && n.parent.tag.getText() === '$h')) say(s, n, '태그가 든 글자에 $h가 없습니다: ' + n.getText().slice(0, 60));
    if (ts.isTaggedTemplateExpression(n) && /<(style|script)\b/i.test(n.getText())) say(s, n, '<style>은 el()로 만들어 textContent로 넣습니다 ($h 안에서는 >가 깨짐)');
    if (ts.isNewExpression(n) && n.expression.getText() === 'Tags' && !/^\$h/.test(n.parent?.parent?.getText() || '')) say(s, n, 'Tags는 $h만 만듭니다');
    ts.forEachChild(n, (c) => v(c, inPut));
  })(s, false);
  /* 클래스에 없는 this.메서드() */
  ts.forEachChild(s, function c(n) { if (ts.isClassLike(n)) { const M = new Set(), ext = !!n.heritageClauses; (function w(m) { if (ts.isBinaryExpression(m) && /^this\.\w+$/.test(m.left.getText())) M.add(m.left.name.text); ts.forEachChild(m, w); })(n); for (const m of n.members) if (m.name) M.add(m.name.getText()); for (const x of s.text.matchAll(/^  (?:async )?(\w+)\(/gm)) M.add(x[1]); /* 다른 파일에서 덧붙이는 메서드 */ (function w(m) { if (ts.isClassLike(m) && m !== n) return; if (ts.isCallExpression(m) && ts.isPropertyAccessExpression(m.expression) && m.expression.expression.kind === K.ThisKeyword && !m.questionDotToken) { const k = m.expression.name.text; if (!M.has(k) && !(ext && k in { append: 1, toggleAttribute: 1, attachShadow: 1, dispatchEvent: 1, replaceChildren: 1, addEventListener: 1, removeEventListener: 1, getBoundingClientRect: 1, querySelector: 1, remove: 1, closest: 1, setAttribute: 1, contains: 1 })) say(s, m, `this.${k}()가 없습니다`); } ts.forEachChild(m, w); })(n); } ts.forEachChild(n, c); });
}
for (const b of B) console.log('실패 ' + b); console.log(`규칙 검사 끝: ${B.length}건`); process.exit(B.length ? 1 : 0);
