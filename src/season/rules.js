/* 오늘이 무슨 날이고 무슨 날씨인지 정하는 규칙. 화면도 통신도 쓰지 않는 셈만 있어 브라우저 없이 시험함(tests/season.mjs).
   날짜는 부르는 쪽이 HA의 시간대로 셈해 [해, 달, 날]로 넘김 */
/* 이벤트마다: 이름, 며칠 전부터, 며칠 뒤까지, 날 (달, 날) 또는 음력 'L달/날'. c: 그 나라에서만 */
export const DAYS = {
  newyear: { n: '연말과 새해', d: ['1/1'], a: 2, b: 1 }, xmas: { n: '성탄절', d: ['12/25'], a: 7, b: 0 }, hallow: { n: '핼러윈', d: ['10/31'], a: 6, b: 0 },
  seol: { n: '설날', d: ['L1/1'], a: 1, b: 1, c: 'KR' }, full: { n: '정월대보름', d: ['L1/15'], c: 'KR' }, buddha: { n: '부처님오신날', d: ['L4/8'], a: 7, b: 0, c: 'KR' }, chuseok: { n: '추석', d: ['L8/15'], a: 1, b: 1, c: 'KR' },
  kids: { n: '어린이날', d: ['5/5'], c: 'KR' }, parents: { n: '어버이날', d: ['5/8'], c: 'KR' }, memorial: { n: '현충일', d: ['6/6'], c: 'KR' }, nation: { n: '국경일', d: ['3/1', '7/17', '8/15', '10/3', '10/9'], c: 'KR' },
};
/* 달력과 직접 적은 날로만 나오는 것 */
export const MORE = { bday: '생일', party: '모임', trip: '여행', holiday: '공휴일' };
export const EVENTS = { ...Object.fromEntries(Object.entries(DAYS).map(([k, v]) => [k, v.n])), ...MORE };
const DAY = 864e5, utc = (y, m, d) => Date.UTC(y, m - 1, d);
/* 브라우저가 가진 우리나라 음력. 못 쓰는 브라우저에서는 음력 명절만 나오지 않음 */
let LF; const lunar = (t) => { if (LF === undefined) { try { LF = new Intl.DateTimeFormat('en-u-ca-dangi', { month: 'numeric', day: 'numeric', timeZone: 'UTC' }); if (LF.resolvedOptions().calendar !== 'dangi') LF = null; } catch (e) { LF = null; } } if (!LF) return ''; const P = LF.formatToParts(t), g = (k) => P.find((x) => x.type === k)?.value; return 'L' + g('month') + '/' + g('day'); };
/* 날짜에 걸린 이벤트와 그날까지 남은 날 수(지났으면 음수). 가까운 것부터 */
export function near(ymd, country) {
  const t = utc(...ymd), O = [];
  for (const [k, e] of Object.entries(DAYS)) { if (e.c && e.c !== country) continue; for (let i = -(e.b || 0); i <= (e.a || 0); i++) { const u = t + i * DAY, q = new Date(u), s = q.getUTCMonth() + 1 + '/' + q.getUTCDate(); if (e.d.some((x) => (x[0] === 'L' ? x === lunar(u) : x === s))) { O.push([k, i]); break; } } }
  return O.sort((a, b) => Math.abs(a[1]) - Math.abs(b[1]));
}
/* '3/14'나 '음 8/15' 꼴로 적은 날인지 */
export const isDay = (ymd, s) => { const m = /^(음\s*)?(\d{1,2})\/(\d{1,2})$/.exec(String(s).trim()); return !!m && (m[1] ? lunar(utc(...ymd)) === `L${+m[2]}/${+m[3]}` : +m[2] === ymd[1] && +m[3] === ymd[2]); };
const WORD = { bday: /생일|생신|돌잔치|birthday/i, trip: /여행|휴가|출국|\b(trip|travel|vacation)\b/i, party: /모임|파티|집들이|손님|\b(party|guests?)\b/i };
/* 일정 제목에서 알아봄. 정한 말이 없으면 화면에 나타내지 않음(병원, 회사 일 같은 것) */
export const word = (s) => Object.keys(WORD).find((k) => WORD[k].test(s || '')) || '';
/* 오늘 보일 이벤트 하나. 생일 > 명절과 기념일(그날인 것, 가까운 것 먼저) > 여행과 모임 > 공휴일
   o: { ymd, country, off: [끈 이벤트], bdays: ['3/14'], now: [지금 진행 중인 일정 제목], holiday: 공휴일 달력이 켜짐 } */
export function today(o) {
  const m = mine(o); if (m) return m; const ok = (k) => !(o.off || []).includes(k), W = (o.now || []).map(word); if (ok('bday') && ((o.bdays || []).some((s) => isDay(o.ymd, s)) || W.includes('bday'))) return 'bday';
  const d = near(o.ymd, o.country).find(([k]) => ok(k)); if (d) return d[0]; for (const k of ['trip', 'party']) if (ok(k) && W.includes(k)) return k; return o.holiday && ok('holiday') ? 'holiday' : '';
}
/* 내가 만든 이벤트. 적은 날(며칠 전과 뒤까지)이거나, 진행 중인 일정 제목에 정한 말이 있을 때. 가까운 날 먼저 */
export function mine(o) {
  let b = ''; let d = 99; const t = utc(...o.ymd); for (const e of o.my || []) { if ((o.off || []).includes(e.id)) continue; const w = (e.word || '').trim().toLowerCase(); if (w && (o.now || []).some((s) => String(s || '').toLowerCase().includes(w)) && d > 0) { b = e.id; d = 0; }
    for (let i = -(e.after || 0); i <= (e.before || 0); i++) { if (Math.abs(i) >= d) continue; const q = new Date(t + i * DAY); if ((e.days || []).some((s) => isDay([q.getUTCFullYear(), q.getUTCMonth() + 1, q.getUTCDate()], s))) { b = e.id; d = Math.abs(i); } } }
  return b;
}
/* 계절. 여름이 긴 것(6월~9월 20일)은 기상청이 기온으로 나눈 계절 길이에 맞춤. 남반구는 여섯 달 어긋나고, 적도 가까이는 늘 여름 */
export function season([, m, d], lat = 37) {
  if (Math.abs(lat) < 20) return 'summer'; const k = ((lat < 0 ? (m + 5) % 12 : m - 1) + 1) * 100 + d; return k >= 1201 || k < 301 ? 'winter' : k < 601 ? 'spring' : k < 921 ? 'summer' : 'autumn';
}
const KMH = { 'km/h': 1 / 3.6, 'm/s': 1, mph: 0.44704, kn: 0.514444, 'ft/s': 0.3048 }, KM = { km: 1, m: 0.001, mi: 1.609344, ft: 0.0003048 };
const num = (x, k) => (x == null || x === '' || !Number.isFinite(+x) || !k ? null : +x * k);
/* 강풍: 기상청 강풍주의보(육상 풍속 14m/s 또는 순간풍속 20m/s). 폭설: 눈이 오면서 시정 0.4km 아래(미국 기상청의 강한 눈) 또는 강풍 */
export const GALE = 14, GUST = 20, THICK = 0.4;
export function weather(s, a = {}) {
  const w = num(a.wind_speed, KMH[a.wind_speed_unit || 'km/h']), q = num(a.wind_gust_speed, KMH[a.wind_speed_unit || 'km/h']), v = num(a.visibility, KM[a.visibility_unit || 'km']), g = w >= GALE || q >= GUST;
  if (s === 'snowy' || s === 'snowy-rainy') return g || (v != null && v <= THICK) ? 'blizzard' : 'snow'; if (s === 'pouring' || s === 'lightning-rainy') return 'pour'; if (['rainy', 'lightning', 'hail'].includes(s)) return 'rain'; if (g) return 'gale'; if (s === 'windy' || s === 'windy-variant') return 'wind'; if (s === 'cloudy' || s === 'fog') return 'cloud'; return 'clear';
}
/* 눈 온 뒤: 눈이 그친 뒤 LEFT시간까지, 그 전이라도 영상 기온이 쌓여 MELT(도×시간)가 되면 녹은 것으로 봄. 비가 오면 바로 사라짐.
   H: 날씨 기록 [[언제(ms), 상태, 섭씨 기온]] 오래된 것부터 */
/* MELT: 영상 1도로 하루에 물 3~5mm가 녹음(Hydrol. Earth Syst. Sci. 30, 2613, 2026). 갓 온 눈 3~5cm에 해당. LEFT: 영하가 이어져도 사흘까지만 */
export const LEFT = 72, MELT = 24;
export function after(H, now) {
  let end = 0, heat = 0, on = false; for (let i = 0; i < H.length; i++) { const [t, s, c] = H[i], e = Math.min(now, H[i + 1]?.[0] ?? now), h = Math.max(0, e - t) / 36e5; if (/^snowy/.test(s)) { on = true; heat = 0; end = e; } else if (on) { if (/^(rainy|pouring|lightning-rainy)$/.test(s)) on = false; else heat += Math.max(0, c ?? 1) * h; } }
  return on && end < now && now - end < LEFT * 36e5 && heat < MELT;
}
