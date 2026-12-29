/* 화면에 태그를 넣는 길은 여기 하나뿐입니다 (tests/names.mjs가 지킴).
   $h`<b>${이름}</b>`: 끼워 넣는 값은 저절로 글자로 바뀌고, 다른 $h의 결과만 태그로 들어갑니다. put: $h의 결과가 아니면 무엇이든 글자로만 보여 줍니다. */
class Tags { constructor(s) { this.s = s; } toString() { return this.s; } [Symbol.toPrimitive](h) { if (h !== 'string') throw new Error('태그는 + 대신 $h로 이어야 합니다'); return this.s; } }
const esc = (x) => String(x).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`), enc = (v) => (v instanceof Tags ? v.s : Array.isArray(v) ? v.map(enc).join(v.every((x) => x === '' || x == null || x instanceof Tags || Array.isArray(x)) ? '' : ',') : v == null ? '' : esc(v));
const $h = (S, ...V) => new Tags(S[0] + V.map((v, i) => enc(v) + S[i + 1]).join('')), icon = (i, c) => $h`<ha-icon${c ? $h` class="${c}"` : ''} icon="${i}"></ha-icon>`;
const put = (e, v) => { if (v instanceof Tags) e.innerHTML = v.s; else e.textContent = v ?? ''; };
