"""심은 버그를 시험이 잡는지 확인 (뮤테이션). 저장소만 있으면 어디서나 돎. 저장소의 파일은 건드리지 않음(임시 폴더에 복사해서 심음)

   python3 tests/mutate.py --list                 번호와 설명
   python3 tests/mutate.py --check                시험 없이, 모든 버그가 지금 코드에 심어지는지만 확인 (--root 다른저장소 로 다른 사본을 봄)
   python3 tests/mutate.py M35 M39                고른 버그만. 버그마다 관련 시험을 순서대로 돌려 첫 실패에서 멈춤
   python3 tests/mutate.py ALL                    전부 (브라우저 시험이라 몇 시간 걸림. 나눠 돌리세요)
   python3 tests/mutate.py M00                    아무것도 안 심고 관련 시험 전부를 돌림 (기준. 여기서 실패하면 시험이나 환경이 문제)
   고르기: --tests "e41 inv_schema" 로 돌릴 시험을 바꿈, --all 은 잡힌 뒤에도 남은 시험을 다 돌림, --out 결과.json

   끝에 버그마다 '잡음 / 놓침 / 심지 못함'을 한 줄씩 찍고, 놓쳤거나 심지 못한 것이 있으면 1로 끝남.
   잡았다는 시험은 안 심은 코드로도 한 번 돌려 보고, 거기서도 실패하면 '시험 고장'으로 적음(잡은 것으로 치지 않음).
   '심지 못함'은 코드가 바뀌어 원래 조각이 없어졌다는 뜻이니 아래 목록을 지금 코드에 맞게 고칠 것.
   버그를 더하려면 M에 (번호, 파일, 원래 조각(파일에 꼭 한 번만 나와야 함), 바꾼 조각, 설명, 관련 시험)을 넣음. 시험 이름 뒤에 @이름=값,이름=값 을 붙이면 그 환경 변수로 돎"""
import sys, os, re, json, time, shutil, subprocess, tempfile, random
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; ROOT = os.path.dirname(HERE[:-1]) + '/'
E = 'src/engine.js'; S = 'src/schema.js'; U = 'src/editor/ui.js'; U2 = 'src/editor/ui2.js'; A = 'src/editor/auto.js'; G = 'src/editor/geo.js'; H = 'src/html.js'
# 관련 시험 묶음. 잡을 것 같은 것, 빨리 끝나는 것을 앞에
CARD = 'e46 inv_command@HOUSE=모든_기기,SIZE=PC e20 e40 e18 e42 e11 e39'
SCH = 'inv_schema e26 e38 e9 e7 e31 e20 e42 e21'
ED = 'inv_save@HOUSE=방을_가리키는_집,SIZE=PC e41 e42 e2 e1 e35 e34 e37 e17 e45'
AU = 'e40 e18 e20 e22 e1 e27'
ST = 'names.mjs aud guide.mjs e8 e26 e7'
M = [
    ('M01', E, '{ const m = !held && this.mustHold(d, s, data, id);', '{ const m = false && this.mustHold(d, s, data, id);', '길게 누르기 검사 자체를 건너뜀', CARD),
    ('M02', E, "(d === 'lock' ? s !== 'lock' :", "(d === 'lock' ? s === 'lock' :", '도어락: 열기는 그냥 되고 잠그기에 길게 누르기', CARD),
    ('M03', E, 'if (this.h?.connected === false && this.h.connection) {', 'if (false && this.h.connection) {', '끊긴 동안에도 명령을 보냄', CARD),
    ('M04', E, "if (this.rp) { this.toast('되돌려보기 중에는 조작할 수 없습니다'); return Promise.resolve(); }", '', '되돌려보기 중에도 명령을 보냄', CARD),
    ('M05', E, 'const k = Math.min(1, el / 1300);', 'const k = Math.min(1, el / 300);', '길게 누르기가 0.3초로 줄어듦', CARD),
    ('M06', E, "if (q >= 1300 && n === 'pointerup') return fin();", "if (q >= 100 && n === 'pointerup') return fin();", '0.1초만 눌렀다 떼도 길게 누른 것으로 침', CARD),
    ('M07', E, 'if (t0 && Math.hypot(e.clientX - x, e.clientY - y) > 8) stop();', 'if (t0 && Math.hypot(e.clientX - x, e.clientY - y) > 8000) stop();', '누르다 손가락이 밀려도 취소되지 않음', CARD),
    ('M08', S, '/^(garage|gate|door)$/', '/^(garage)$/', '대문·문 커버가 위험한 기기에서 빠짐', CARD + ' e38 e26'),
    ('M09', E, 'data.position <= (S?.attributes.current_position ?? 0)', 'data.position >= (S?.attributes.current_position ?? 0)', '차고문: 더 여는 쪽이 길게 누르기 없이 됨', CARD),
    ('M10', E, "v.confirm) && (s === 'turn_off' || s === 'toggle' ||", "v.confirm) && (s === 'toggle' ||", '한 번 더 확인하는 기기가 그냥 꺼짐', CARD + ' e1 e5'),
    ('M11', E, "s.state === 'cleaning' ? 'pause' : 'start', {}, v.e, held)", "s.state === 'cleaning' ? 'start' : 'pause', {}, v.e, held)", '청소기 시작/멈춤이 뒤바뀜', CARD),
    ('M12', E, "if (on && v.d !== 'cover') return this.off(v, held);", "if (!on && v.d !== 'cover') return this.off(v, held);", '켜진 것을 누르면 켜고 꺼진 것을 누르면 끔', CARD),
    ('M13', E, 'this.rp || isDead(s) || SC.risky(v.e, s)) return;', 'this.rp || SC.risky(v.e, s)) return;', '끊긴 기기도 길게 누르면 명령', CARD),
    ('M14', E, 'if (held) { held = false; e.preventDefault(); return; } tap(e);', 'if (held) { held = false; } tap(e);', '길게 눌러 팝업이 뜬 뒤 떼면 기기도 켜짐', CARD),
    ('M15', E, 'if (T && x != null && e.timeStamp - d0 >= T && !this.dragged()) { clearTimeout(t); go(); }', '', '화면이 바쁠 때 길게 누르면 짧게 누른 것으로 침', CARD),
    ('M16', E, "return this.call(v.d, 'turn_off', {}, v.e, held); }", "return this.call(v.d, 'turn_on', {}, v.e, held); }", '끄기가 켜기 명령으로 나감', CARD),
    ('M17', E, "!['locked', 'locking', 'unknown'].includes(s.state)", "!['locking', 'unknown'].includes(s.state)", '잠긴 도어락을 열린 것으로 봄', CARD),
    ('M18', E, "tl ? s + '_tilt' : s, { entity_id: id, ...data })", "tl ? s + '_tilt' : s, { entity_id: id })", '명령의 값(밝기·온도·위치)이 빠진 채 나감', CARD),
    ('M19', E, "if (this.c?.preview || !this.h?.callService) return; m = PRV(", "if (!this.h?.callService) return; m = PRV(", '미리보기도 HA 로그에 씀', CARD + ' e1 e21'),
    ('M20', E, "const isDead = (s) => !s || s.state === 'unavailable';", 'const isDead = (s) => !s;', '끊긴(unavailable) 기기를 살아 있다고 봄', CARD),
    ('M21', U2, 'callService: async (d, s, q, t) => (this.sim(d, s, { ...q, ...t }), {})', 'callService: async (d, s, q, t) => h.callService(d, s, q, t)', '편집 화면의 3D로 보기가 실제 기기를 움직임', 'e1 e20 e35 e37 e42 e17 e34'),
    ('M22', S, 'NO = /^(__proto__|constructor|prototype)$/', 'NO = /^(constructor|prototype)$/', '__proto__ 속성이 걸러지지 않음', SCH),
    ('M23', S, 'if (!ids.has(d.r)) return void bad(', 'if (false) return void bad(', '없는 방의 기기가 검사를 통과', SCH),
    ('M24', S, 'if (f.room && !ids.has(f.room)) {', 'if (false) {', '없는 방을 가리키는 가구가 그대로 통과', SCH),
    ('M25', S, '&& !/\\/\\.{1,2}([/?#]|$)/.test(v) ? v : X)', '? v : X)', '주소의 ../ 가 걸러지지 않음', SCH + ' e6 e15 e17'),
    ('M26', S, 'ID = /^[a-z_]+\\.[a-z0-9_]+$/', 'ID = /^[a-z_]+\\.[a-z0-9_]+/', '엔티티 이름 끝에 아무 글자나 붙어도 통과', SCH + ' e8'),
    ('M27', S, '!q.includes(X) && q[2] > q[0] && q[3] > q[1] ? q : X', '!q.includes(X) ? q : X', '크기가 0이거나 뒤집힌 네모가 통과', SCH),
    ('M28', S, 'Number.isFinite(x) ? Math.min(b, Math.max(a, x)) : X', 'Number.isFinite(x) ? x : X', '수의 범위를 자르지 않음', SCH + ' e17'),
    ('M29', S, 'if (!r.id || ids.has(r.id)) return void bad(', 'if (!r.id) return void bad(', '방 id가 겹쳐도 통과', SCH),
    ('M30', S, 'if (no || (!f && !free)) { say(', 'if (no) { say(', '표에 없는 속성이 통과', SCH + ' e45'),
    ('M31', S, "String(v).replace(/[\\p{C}\\p{Zl}\\p{Zp}]+/gu, ' ').trim().slice(0, n)", 'String(v).trim().slice(0, n)', '글자의 제어 문자와 줄바꿈을 지우지 않음', SCH),
    ('M32', S, 'return v.slice(0, n).map((q, i) => f(q, i))', 'return v.map((q, i) => f(q, i))', '목록 개수 한도를 넘어도 다 받음', SCH),
    ('M33', S, "const bool = (v) => (typeof v === 'boolean' ? v : X)", 'const bool = (v) => (v != null ? !!v : X)', '참거짓 자리에 아무 값이나 통과', SCH),
    ('M34', E, "if (!Array.isArray(c.rooms)) throw new Error('rooms 설정이 필요합니다');\nconst { mini, ...c1 } = c, N = SC.norm(c1); this.c = N.c;", "if (!Array.isArray(c.rooms)) throw new Error('rooms 설정이 필요합니다');\nconst { mini, ...c1 } = c, N = SC.norm(c1); this.c = structuredClone(c1);", '카드가 형식 검사를 거치지 않은 설정을 그대로 씀', SCH + ' e10'),
    ('M35', U, 'if (JSON.stringify(this.d) === this.t0 && !this.un) { this.shut(); this.small(); return; }', '', '고친 것이 없어도 완료가 저장함', ED),
    ('M36', S, 'c.devices = (c.devices || []).filter((v) => !gone(v.r)); for', 'for', '방을 지워도 그 방의 기기가 남음(없는 방을 가리킴)', ED + ' e43'),
    ('M37', S, 'for (const f of c.furniture || []) if (gone(f.room)) delete f.room;', '', '방을 지워도 가구의 방 표시가 남음', ED + ' e43'),
    ('M38', S, "for (const k of ['air', 'with']) if (I[k])", "for (const k of ['with']) if (I[k])", '방을 지워도 그 방의 공기 센서 설정이 남음', ED + ' e12 e43'),
    ('M61', S, 'for (const q of I.alert?.doors || []) if (gone(q.r)) delete q.r;', '', '방을 지워도 문 알림의 방 표시가 남음', ED + ' e43'),
    ('M62', U, 'if ([...had].some((id) => !now.has(id))) SC.dropRooms(c, gone);', '', '저장할 때 사라진 방의 기기·센서를 정리하지 않음', ED + ' e43'),
    ('M63', E, "m = PRV(String(m).replace(/[\\r\\n\\t]+/g, ' '), this.h.states).slice(0, 400);", "m = String(m).replace(/[\\r\\n\\t]+/g, ' ').slice(0, 400);", 'HA 로그에 방·기기 이름, 엔티티, /local 주소를 가리지 않고 씀', 'inv_privacy@SIZES=PC e23 e21'),
    ('M64', U, "i.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.isComposing) fn(); })", "(i.onkeydown = (e) => e.key === 'Enter' && fn())", '편집 화면의 칸에 키보드로 글자가 안 들어감', 'e45'),
    ('M65', U, '2 * (l0 < 0 ? -1 : 1) * lc(dx, dz)', '0 * l0 + 2 * Math.abs(lc(p[0] - f.x, p[1] - f.z)) - (ax ? F.z1 - F.z0 : F.x1 - F.x0)', '작은 가구의 크기 점을 안으로 끌면 커짐', 'e45'),
    ('M66', E, "{ target_temp_low: two('target_temp_low'), target_temp_high: two('target_temp_high'), [k]: t }", "{ target_temp_low: A().target_temp_low, target_temp_high: A().target_temp_high, [k]: t }", '두 목표 온도를 연달아 바꾸면 먼저 것이 되돌아감', 'e47'),
    ('M67', E, 'const W = this.wl[j.w] || {}', 'const W = Object.values(this.wl)[0] || {}', '전력으로 보는 가전들이 기록을 나눠 씀', 'e47'),
    ('M68', E, 'if (this.hz) { this.need = true; this.lt = 0; return; }', '', '숨긴 카드가 계속 그림', 'e47'),
    ('M69', E, 'this.reGl(300); /* 떠나', '/* 떠나', '떠난 사이 그래픽을 잃으면 빈 화면으로 남음', 'e47'),
    ('M70', U, 'n(o, k) < n(c, k) && !(', 'n(o, k) < n(c, k) * 0.75 && !(', 'AI 답에서 가구가 조금 빠지면 알리지 않음', 'e47'),
    ('M71', U, "box.type === 'search' && box.value", 'false', '찾기 칸의 Esc가 글자를 지우지 않음', 'e47'),
    ('M72', E, 'R.no ? ', 'false ? ', '기록이 없는 날을 변화 없음이라고 함', 'e47'),
    ('M73', A, "out: ['mdi:tree', '', 0, 3.1]", "out: ['mdi:tree']", '자동 만들기에서 마당을 켜면 집이 깨짐', 'e47'),
    ('M74', A, 'lineUp(k, n, q[1] + 0.3, 0.4, q[1] + 0.1, q[3] - 0.1)', 'Math.min(q[1] + 0.3 + k * 0.4, q[3] - 0.1)', '카메라가 많으면 벽 끝에 겹침', 'e47'),
    ('M75', U, 'if (e.isComposing) return;', '', '조합 중 Esc가 편집 화면에 먹힘', 'e47'),
    ('M76', E, "this.s().state === 'unknown' && (!this.wt.pw || v.d === 'media_player') && ", 'false && ', '모르는 기기를 꺼졌다고 함', 'e47'),
    ('M77', E, "=== '°F' ? (v - 32) / 1.8 : v", "=== '°F' ? v : v", '화씨 온도가 모두 더운 색', 'e47'),
    ('M78', E, "(this.on(v) || this.unk(v))).sort", "(this.on(v) || this.lost(v))).sort", '외출 전 확인에서 모르는 전등이 빠짐', 'e47'),
    ('M79', E, "n ? `${n}개 켜짐` : m ? m : ", "n ? `${n}개 켜짐` : ", '모르는 기기뿐인 방을 모두 꺼짐이라고 함', 'e47'),
    ('M80', 'src/glb.js', '(inLocal(x) ? x', '(own(x) ? x', '3D 파일이 HA의 다른 주소를 부름', 'e6'),
    ('M81', U2, "catch (e) { if (this.dg !== g0 || this.gq !== me) return; say.className", 'catch (e) { say.className', '앞 파일의 늦은 실패가 새 안내를 덮음', 'e6'),
    ('M82', U, "...IL, ...Q.slice(0, 6)", "...Q.slice(0, 6)", 'AI 답에서 문 알림 목록이 비어도 알리지 않음', 'e47'),
    ('M83', E, '() => (f() || this.free()) && go(false)', '() => f() && go(false)', '모르는 전등을 팝업에서 끌 수 없음', 'e47'),
    ('M84', E, "return s?.state === 'unknown' ? null : isOn(this.v.e, s)", 'return isOn(this.v.e, s)', '모르는 전등을 끈 뒤 응답을 기다리지 않음', 'e47'),
    ('M85', E, "{}, undefined, !!v.confirm), !!v.confirm);", "{}, undefined, false), !!v.confirm);", '확인이 있는 리모컨 TV를 끌 수 없음', 'e47'),
    ('M93', E, "g = b.isConnected && !b.disabled && guard(); hb = ", "g = f; hb = ", '누르는 사이 끊기거나 뒤집혀도 명령을 보냄', 'e49'),
    ('M94', E, "return !!this.a().assumed_state || this.dunno();", "return this.dunno();", '리모컨 기기를 보이는 상태로만 막음', 'e49'),
    ('M95', E, ": v.d === 'lock' || SC.risky(v.e, s); }", ": v.d === 'lock'; }", '열린 차고문이 하나씩 확인에서 빠짐', 'e49'),
    ('M96', E, "if (!T || lost) {", "if (!T) {", '만드는 사이 그래픽을 잃으면 도면으로 남음', 'e49'),
    ('M97', E, "return this.retry(Math.max(5e3, this.clT + 601e3 - Date.now()));", "return;", '그래픽을 여러 번 잃으면 도면인 채로 남음', 'e51'),
    ('M98', E, "if (L0?.D && L0.dy === dy) L.D = L0.D;", "", '전력을 새로 받지 못하면 오늘 쓴 양이 사라짐', 'e49'),
    ('M99', U, "...(n(c, 'rooms') && { face:", "...(true && { face:", '빈 집에 붙여 넣어도 줄었다고 물음', 'e49 e40'),
    ('M100', U2, "if (R?.rects.length !== 1) return false;", "return false;", '잘린 자리에만 있는 방이 저장할 때 사라짐', 'e48'),
    ('M101', U, "if (this.c.info?.idle && !bk)", "if (this.c.info?.idle)", '백업의 대기 화면이 돌아오지 않음', 'e48'),
    ('M102', U, "if (k.focus && same4(k.focus, O[i]))", "if (k.focus)", '따로 정한 볼 곳이 지워짐', 'e48'),
    ('M103', A, "SC.dropRooms(d, () => true);", "delete d.info;", '자동 만들기가 내 카드를 지움', 'e48'),
    ('M104', U, "if (SC.risky(v.e) && !(this.c.devices", "if (false && !(this.c.devices", 'HA에 아직 없는 도어락을 묻지 않고 넣음', 'e49'),
    ('M105', U, "Y = [...Z('rooms', 'id'), ...Z('devices', 'e'), ...Z('models', 'id')];", "Y = [];", '개수가 같으면 기기가 바뀌어도 안 알림', 'e49'),
    ('M106', E, "(v.d === 'light' && !(v.confirm && isOn(v.e, s)))", "v.d === 'light'", '끌 때 확인하는 조명을 길게 눌러 끌 수 없음', 'e49'),
    ('M107', S, "for (const v of c.devices) if (v.al && gone(v.al)) delete v.al;", "", '지운 방의 표시가 기기에 남음', 'e49'),
    ('M108', E, "if (q.type !== 'grid' || !(q.flow_from || q.flow_to || q.power)) return [q];", "return [q];", '예전 HA의 에너지 계량기를 못 읽음', 'e49'),
    ('M109', U2, "g[1][6] = { ...g[1][6], [OP[k]]", "g[1][6] = { [OP[k]]", '옆방이 따로 자른 모서리와 창문이 사라짐', 'e50'),
    ('M110', U2, "for (const [g, k] of M) this.mateTo(g, q, k);", "", '짝 방의 세모가 안 따라옴', 'e50'),
    ('M111', U2, "T.length || keep ?", "T.length ?", '마지막 내 카드를 지우면 안 보이는 카드도 사라짐', 'e50'),
    ('M112', U2, "for (const [R, L] of gR)", "for (const [R, L] of [])", '떼어 낸 자리의 기기와 가구가 집 밖에 남음', 'e50'),
    ('M113', U, "tp(v, `은 HA의", "(TM.size && TM.has(v.e)) || tp(v, `은 HA의", '도어락에 붙인 두 번째 거짓 이름을 안 보임', 'e49'),
    ('M114', S, "(a[k] != null && a[k] !== false && b?.[k] == null) || ", "", '방 하나의 센서가 빠진 것을 안 알림', 'e50'),
    ('M115', U, "this.c = { ...hk, ", "this.c = { ", '백업의 카드 자리가 안 돌아옴', 'e50'),
    ('M116', U, "this.wd = !!this.d.plan.auto || this.wk() !== this.w0;", "this.wd = !!this.d.plan.auto || this.wd;", '되돌린 뒤 원래 있던 창문을 지움', 'e50'),
    ('M117', U, "topY(p.f) > 0.1 /*", "p.f.k !== 'rug' /*", '매트 위 책상의 노트북이 떨어짐', 'e50'),
    ('M132', S, "T.add((q.id = k));", "T.add(k);", 'id 없는 내 카드가 정보 탭 순서에서 빠짐', 'e52'),
    ('M133', U, "[, , , , 0.06, [0.5], null]", "[, , , , null, [0.5], null]", '높이를 안 적은 창문이 저장하면 0.9로 올라감', 'e52'),
    ('M134', E, "(cvTilt(a.supported_features) ? a.current_tilt_position : null)", "null", '조금 열린 기울기 블라인드를 더 열 수 없음', 'e52'),
    ('M135', E, "if (V !== 't') a = Math.max(0, a);", "a = Math.max(0, a);", '영하 온도 그래프가 화면 밖으로 나감', 'e52'),
    ('M136', E, "ids.length /* 빈", "true /* 빈", '기기 없는 집에서 되돌려보기가 안 열림', 'e52'),
    ('M137', E, "if ((this.paN = (this.paN || 0) + 1) <= 5)", "if (false)", '한 번 못 받은 기록을 다시 안 받음', 'e52'),
    ('M138', E, '!!(F & 176)', '!!(F & 48)', '기울기 위치만 되는 블라인드를 못 다룸', 'e53'),
    ('M139', E, '|| /ing$/.test(this.s()?.state)', '', '닫히는 중에 열기를 못 누름', 'e53'),
    ('M140', E, 'if (!this.pwr(v, !this.onP(v))', 'if (!this.pwr(v, !isOn(v.e, s))', '응답 전에 또 누르면 안 되는 명령이 나감', 'e53'),
    ('M141', E, '/^(media_player|cover)$/.test(v.d) ? this.st(v.e)?', '/^(media_player)$/.test(v.d) ? this.st(v.e)?', '한쪽만 되는 커튼에 안 되는 명령이 나감', 'e53'),
    ('M142', E, "} catch (e) { if (this.rp !== R) return; this.bad('되돌려보기'", "} catch (e) { this.bad('되돌려보기'", '앞의 되돌려보기 실패가 새 화면을 닫음', 'e53'),
    ('M143', E, '(this.sdg) this.shStop(); return; }', '(false) this.shStop(); return; }', '끄는 중에 떠나면 3D가 멈춰 있음', 'e54'),
    ('M144', E, 'this.pop || this.slp?.bk ||', 'this.pop || this.slp ||', '대기 화면에서 그래픽을 잃으면 빈 화면', 'e54'),
    ('M145', S, 'if (W.length === w0 && !(', 'if (false && !(', '묶음 안의 숫자를 말없이 바꿈', 'e54'),
    ('M146', S, "say('뚫린 통로(plan.pass) 하나의 자리가 틀려 뺐습니다')", 'undefined', '틀린 통로를 말없이 뺌', 'e54'),
    ('M148', E, 'this.elW(j.w); if (w > 8)', 'this.num(j.w); if (w > 8)', 'kW 전력 센서의 가전이 돌아가는 것을 모름', 'e55'),
    ('M149', E, 'if (K[d.e] && lc && K[d.e] !== lc)', 'if (false)', '끊긴 사이 다시 열린 문이 예전 시각부터 셈', 'e55'),
    ('M150', E, 'Date.now() - tE > 72e5 ? Date.now() : tE', 'tE', '끊긴 센서의 마지막 값을 지금 값처럼 그림', 'e55'),
    ('M151', E, 'let x = P.get(id); if (!x)', 'let x = null; if (!x)', '같은 그림을 기기마다 따로 만들어 올림', 'e55'),
    ('M152', E, '; fastUp(R.getContext())', '', '무늬를 뒤집으며 올려 처음 뜰 때 느림', 'e55'),
    ('M153', E, 'this.pg = a + (b - a) * q.value;', '', '그래픽 준비 동안 막대가 멈춤', 'e55'),
    ('M154', E, "isDead(t1) || t1.state === 'unknown' ? '' : t1.state", 't1?.state', '상태 센서가 끊기면 디스크 이상으로 알림', 'e55'),
    ('M155', E, "if (q !== D.q || Math.abs(q - D.v) > 0.001) go = true;", "go = true;", '다 움직인 커튼을 기다리는 동안 계속 다시 그림', 'e55'),
    ('M156', E, "if (rt) R.setRenderTarget(rt, 0); try", "try", '거울용 셰이더를 미리 준비하지 못함', 'e55'),
    ('M157', E, "{ clearTimeout(this.scT); this.scT = 0; this.scl(sw", "clearTimeout(this.scT); this.scT = 0; { this.scl(sw", '팬이 도는 동안 화면이 흐릿한 채로 남음', 'e55'),
    ('M158', E, "if (q !== D.q || Math.abs(q - D.v) > 0.001) go = true;", "if (q !== D.q) go = true;", '가려졌다 돌아온 커튼이 뚝뚝 끊기며 움직임', 'e55'),
    ('M159', E, "JSON.stringify(o.k || ''), o.map?.id, o.r,", "JSON.stringify(o.k || ''), o.r,", '크기가 다른 인덕션이 앞 그림을 늘려 씀', 'e55'),
    ('M160', E, "if (now != null && p.l >= p.b - 2 &&", "if (false &&", '아침에 되돌린 밝기를 깨울 때마다 다시 보내 직접 바꾼 밝기를 덮음', 'e55'),
    ('M161', E, "(p.f == null || Math.abs(now - p.f) > 2)) {", "true) {", '아침에 밝기를 되돌리는 명령이 안 먹히면 어두운 채로 남음', 'e55'),
    ('M162', E, "this.pop.upd(); } else this.sync(true); }, 250);", "this.pop.upd(); } else { this.sync(); this.dirty(); } }, 250);", '커튼의 실제 상태를 기다리는 6초 내내 다시 그림', 'e55'),
    ('M163', E, "if (drop() && !this.dead && no) this.k.toast(", "if (drop()) this.k.toast(", '팝업을 닫은 뒤 잘 된 명령을 안 됐다고 알림', 'e55'),
    ('M164', E, "if (!r0 && v.d === 'light'", "if (false && v.d === 'light'", '끊긴 채로 만든 조명이 살아나도 밝기를 못 밂', 'e55'),
    ('M165', E, "if (o && o.connected === false && h.connected !== false) {", "if (false) {", 'HA가 다시 이어져도 그사이의 기록을 안 물어봄', 'e55'),
    ('M166', E, "if (this.P.size) return this.scB();", "if (this.P.size) return;", '누르고 있다가 그냥 떼면 흐릿한 채로 남음', 'e55'),
    ('M167', E, "z = tzOk(this.h.config?.time_zone), d", "z = this.h.config?.time_zone, d", '오래된 웹뷰가 모르는 시간대면 대기 화면이 안 뜸', 'e55'),
    ('M168', E, "!this.h || !this.isConnected || document.hidden || this.rp) return; const n", "!this.h || document.hidden || this.rp) return; const n", '다른 화면에 가 있어도 계속 갱신함', 'e55'),
    ('M169', E, "...(c.info?.alert?.doors || []).map((d) => d.e), ...(c.info?.jobs", "...(c.info?.jobs", '문을 닫아도 열림 알림이 한참 남음', 'e55'),
    ('M170', E, 'if (this.gen === g) f(); }, ms); }', 'f(); }, ms); }', '치운 화면의 예약이 돎', 'e56'),
    ('M171', E, 'if (old()) return;\n      for (const j of J) {', '\n      for (const j of J) {', '늦게 온 기록 답이 새 답을 덮음', 'e56'),
    ('M172', E, "} catch (e) { if (old()) return; this.bad('기록', e);", "} catch (e) { this.bad('기록', e);", '앞서 보낸 기록 요청의 실패가 새 예약을 지움', 'e56'),
    ('M173', E, 'if (isDead(this.st(j.w))) { this.paU.add(j.w); continue; }', '', '단위를 모르는 전력 기록을 W로 읽음', 'e56'),
    ('M174', E, "f.on = v.d === 'vacuum' ? s.state !== 'cleaning' : !this.onP(v);", "f.on = v.d === 'vacuum' ? s.state !== 'cleaning' : !isOn(v.e, s);", '켜는 중에 길게 누르면 고리와 명령이 반대', 'e56'),
    ('M175', E, 'box.replaceWith(n.el); if (fo)', 'this.panel(); if (fo)', '한 칸이 살아나면 목록을 통째로 다시 만듦', 'e56'),
    ('M176', E, 'o.a, o.side, o.cut, o.mg, tt]', 'tt]', '투명도가 다른 재질이 섞임', 'e56'),
    ('M177', E, 'return [VER, this.cK, this.W', 'return [VER, this.W', '집 모양이 바뀌어도 옛 보관 그림', 'e56'),
    ('M178', E, 'TZ = tzOk(this.tz0); }', '}', '보는 기기의 시간대로 날짜를 셈', 'e56'),
    ('M179', E, 'this.swX?.(); this.S?.querySelectorAll', 'this.S?.querySelectorAll', '밀던 표시가 화면에 남음', 'e56'),
    ('M180', E, '[p.l, p.f].some(', '[p.l].some(', '되돌리지 못한 낮은 밝기를 원래 밝기로 기억', 'e56'),
    ('M181', S, 'if (W.length === w0 && lost(v, q)) say(', 'if (false) say(', '벽·창문의 틀린 값을 말없이 고침', 'inv_schema e56'),
    ('M182', S, 'r.push(h ?? (v[4] == null ? 0.06 : 0.9));', 'r.push(h ?? 0.9);', 'null로 쓴 창 높이가 0.9m로 바뀜', 'inv_schema e56'),
    ('M183', U, 'if (this.c.info?.idle && !bk)', 'if (this.c.info?.idle)', '백업에 없는 대기 화면이 끼어듦', 'e56'),
    ('M184', U, 'this.dnW = !!this.upF?.size; if', 'this.dnW = false; if', '사진을 올리는 중에 완료하면 사진이 빠짐', 'e56'),
    ('M185', U, 'for (const q of this.upF || []) q.abort();', '', '취소해도 사진 올리기가 계속됨', 'e56'),
    ('M186', U, 'this.mateTo([R[j], t], q, k);', ';', '맞물린 세모가 따라오지 않음', 'e56'),
    ('M187', U, 'fn(this.d); fo();', 'fn(this.d);', '네모를 지워도 화면을 맞추는 자리가 남음', 'e56'),
    ('M147', S, '(r !== v && keep?.(k, v, i) ? v : r)', 'r', '옆으로 옮기면 원래 높이가 바뀜', 'e54'),
    ('M131', E, "if (id && isDead(this.st(id))) {", "if (false) {", '끊긴 기기에 취소·되돌리기로 명령이 나감', 'e51'),
    ('M118', E, "if (v.d !== 'light' && this.qk(v) && this.can(v)) return this.act(v);", "", '짧게 눌러 켜고 끄는 옵션이 안 먹음', 'e51'),
    ('M119', E, "this.c.tap === 'toggle' && !(v.confirm &&", "this.c.tap === 'toggle' && !(false && v.confirm &&", '옵션을 켜면 끌 때 확인하는 기기에 길게 누르기가 없어짐', 'e51'),
    ('M120', E, "if (v.confirm && isOn(v.e, s)) return this.more(v.e, v);", "", '끌 때 확인하는 조명의 팝업을 못 엶', 'e51'),
    ('M121', E, "if (gl.isContextLost()) throw new Error('그래픽을 잃음');", "", '만드는 사이 그래픽을 잃으면 빈 화면', 'e51'),
    ('M122', E, "if (this.rtU && !this.up && !this.ldg) this.retry(", "if (false) this.retry(", '떠나 있던 카드가 3D를 다시 시도하지 않음', 'e51'),
    ('M123', E, "setTimeout(() => lose(e.pointerId));", "", '뗀 손가락이 남음', 'e51'),
    ('M124', E, "this.noP?.(); this.swX?.(); this.S?.querySelectorAll('.cl.sp').forEach((b) => b.slx?.());", "", '누른 채 떠난 손가락과 막대가 굳음', 'e51'),
    ('M125', E, "...(CF.has(d.e) && { confirm: true })", "", '두 자리 중 한쪽에서 끌 수 없음', 'e51'),
    ('M126', E, "(v.d === 'cover' && SC.risky(v.e, s) && isDead(s)) ||", "", '끊긴 차고문이 확인에서 빠짐', 'e51'),
    ('M127', E, "o.s = '새 버전이 있는지 알 수 없음'; o.q = 1;", "o.s = '최신';", '비교하지 못한 버전을 최신이라고 함', 'e51'),
    ('M128', E, "r[id]?.some((x) => x.change != null) ?", "r[id]?.length ?", '값 없는 통계를 0kWh라고 함', 'e51'),
    ('M129', S, "tap: b.tap === 'toggle' && a.tap !== 'toggle'", "tap: false", 'AI가 누르기 방식을 바꿔도 묻지 않음', 'e51'),
    ('M130', E, "if (this.hz && !this.up) {", "if (false) {", '가려진 동안에도 도면을 그림', 'e51'),
    ('M92', E, "if (this.dead) return; this.again(); const n", "if (this.dead) return; const n", '창을 연 동안 바뀐 기능의 조작부가 안 나옴', 'e47'),
    ('M89', E, "|| (!this.pend[v.e] && !this.on(v) && (v.any ?", "|| (false && (v.any ?", '연결이 끊긴 기기를 꺼졌다고 함', 'e47'),
    ('M90', U, "...[...T, ...I, ...F].map(", "...[...T, ...I].map(", 'AI 답에서 문에 이어 둔 센서가 빠진 것을 안 알림', 'e47'),
    ('M91', S, "Number.isFinite(+q)) ? +(x !== +q) : 2", "Number.isFinite(+q)) ? 0 : 2", '따옴표로 쓴 숫자를 말없이 줄임', 'e47'),
    ('M86', E, "if (C.w === v && !on && !no) {", "if (C.w === v && !on) {", '끄는 중에 끊긴 기기를 꺼졌다고 넘어감', 'e47'),
    ('M87', E, "if (!v) return this.ckEnd();", "if (!v) return;", '마지막 요약이 그대로 멈춤', 'e47'),
    ('M88', E, "new Set([...C.L, ...this.ckList()])", "new Set(C.L)", '확인하는 동안 켜진 것이 요약에 빠짐', 'e47'),
    ('M39', U, "this.tool = null; b.push(JSON.stringify(this.d));", "this.tool = null;", '되돌리면 다시 하기가 쌓이지 않음', ED),
    ('M40', U, "if (JSON.stringify(this.d) !== was) this.mark(was); this.all(); }", "this.mark(was); this.all(); }", '바뀐 것이 없어도 되돌리기 칸이 늘고 다시 하기가 지워짐', 'e43 ' + ED),
    ('M41', U, 'if (this.und.length > 80) this.und.shift(); this.red.length = 0;', 'if (this.und.length > 80) this.und.shift();', '새로 고친 뒤에도 예전 다시 하기가 남음', 'e43 ' + ED),
    ('M42', U, 'if (this.dg?.open || (this.c && this.isConnected', 'if ((this.c && this.isConnected', '고치는 중에 밖에서 온 설정이 덮어씀', ED + ' e27'),
    ('M43', U, "if (JSON.stringify(this.d) !== this.t0 && !confirm('바꾼 내용을 버리고 닫을까요?')) return;", '', '고친 것을 묻지 않고 버림', ED + ' e27'),
    ('M44', U, '그대로 저장할까요?\\n\\n취소를 누르면 돌아가서 빨간색으로 보이는 것을 벽으로 옮길 수 있습니다.`)) return;', '그대로 저장할까요?\\n\\n취소를 누르면 돌아가서 빨간색으로 보이는 것을 벽으로 옮길 수 있습니다.`)) {}', '문이 없어진다고 물은 뒤 아니요를 눌러도 저장', ED),
    ('M45', U, 'c.rooms = c.rooms.filter((r) => r.rects.length || emp.has(r.id));', 'c.rooms = c.rooms.filter((r) => r.rects.length);', '처음부터 비어 있던 방이 저장 때 사라짐', ED),
    ('M46', U, 'else if (SC.risky(v.e, S[v.e])) { if (!same(v.n, this.nm(v.e)))', 'else if (SC.risky(v.e, S[v.e])) { if (false)', '도어락 이름이 바뀌어도 적용 전에 알리지 않음', SCH),
    ('M47', U, 'n(o, k) < n(c, k) && !(', 'n(o, k) < 0 && !(', '붙여 넣은 설정이 줄어도 알리지 않음', SCH),
    ('M48', U, 'CF.has(v.e) && !v.confirm)', 'CF.has(v.e) && false)', '한 번 더 확인이 풀려도 알리지 않음', SCH),
    ('M49', U, '(o.info ||= {}).idle = clone(this.c.info.idle);', ';', 'AI 답을 적용하면 대기 화면 설정이 사라짐', SCH + ' e41 e12'),
    ('M50', U, 'const { idle, ...i } = info;', 'const { ...i } = info;', 'AI에게 주는 자료에 태블릿 기기 ID가 들어감', SCH),
    ('M51', U, "if (D === 'switch') v.confirm = true; return v;", 'return v;', '스위치(냉장고 플러그)에 한 번 더 확인이 안 붙음', AU + ' e5'),
    ('M52', U, 'else { v.boiler = true; v.confirm = true; } }', 'else { v.boiler = true; } }', '보일러에 한 번 더 확인이 안 붙음', AU),
    ('M53', A, 'if (!A || r.hidden || r.entity_category) continue;', 'if (!A) continue;', '숨긴 엔티티와 진단용 엔티티도 자동으로 넣음', AU),
    ('M54', A, 'nz(q.name) === nz(r.name)); if (x)', 'nz(q.name) !== nz(r.name)); if (x)', '기기 한꺼번에 넣기가 이름이 다른 방에 넣음', AU),
    ('M55', G, 'tol = 0.35', 'tol = 3.5', '벽에서 3.5m 떨어진 문·창문도 벽에 붙은 것으로 침', 'e1 e2 e3 e41 e42 e36 e25'),
    ('M56', H, 'replace(/[&<>"\']/g,', "replace(/[&<>']/g,", '속성 안의 따옴표를 바꾸지 않음', ST),
    ('M57', H, "else e.textContent = v ?? '';", "else e.innerHTML = v ?? '';", 'put이 글자를 태그로 넣음', ST + ' e21 e20'),
    ('M58', U, 'this.c = o; this.busy = true; this.shut(); this.small(); this.fire(); }', 'this.c = o; this.busy = true; this.shut(); this.small(); this.fire(); this.fire(); }', '완료가 두 번 저장', ED),
    ('M59', U, 'delete c.plan.base; if (!c.plan.pass.length && !o.plan?.pass) delete c.plan.pass;', 'if (!c.plan.pass.length && !o.plan?.pass) delete c.plan.pass;', '편집용 임시 값(plan.base)이 저장됨', ED),
    ('M60', E, "if (id) { const to = /^(cover|vacuum)$/.test(d) ? ''", "if (false) { const to = /^(cover|vacuum)$/.test(d) ? ''", '명령 뒤 응답 기다림 표시가 없어짐(응답 없음 알림도)', CARD),
    ('M188', E, 'if (this.sdg && this.up) return this.glid(t);', 'if (this.sdg && this.up) { this.need = true; this.lt = 0; return; }', '패널을 끄는 동안 눈과 팬이 멈춤', 'e57'),
    ('M189', E, 'else if (fan || fx) this.draw(1, true); else { this.lt', 'else if (fan || fx) this.draw(1); else { this.lt', '패널을 끄는 동안 집까지 매번 다시 그려 버벅임', 'e57'),
    ('M190', E, 'seat() { if (!this.moved) return this.frame();', 'seat() { return this.frame();', '패널을 옮기면 확대해 둔 화면이 풀림', 'e57'),
    ('M191', E, 'Math.min(this.shs[this.lv], this.shs[1]) + 58', 'this.shs[this.lv] + 58', '패널을 맨 위로 올리면 가려진 집이 움직임', 'e57'),
    ('M192', E, 'this.sgo = true; this.dirty(); };', 'this.dirty(); };', '손을 떼도 패널이 멈출 때까지 집이 기다림', 'e57'),
    ('M193', E, 'A.r.value.set((m * WXS) / 2, R, f);', 'A.r.value.set(WXS, 6, f);', '눈과 비가 집 둘레에만 내림', 'e57'),
    ('M194', E, 'q.g.instanceCount = m * m;', 'q.g.instanceCount = WXM * WXM;', '확대하면 눈과 비가 빽빽해짐', 'e57'),
    ('M195', E, '(!this.mvg && n - (this.fuT || 0) > 140)', '(n - (this.fuT || 0) > 140)', '큰 집은 한 장이 오래 걸려 가벼운 모델을 못 씀', 'e58'),
    ('M196', E, 'this.dirty(); }, 200);', '}, 200);', '돌리다 멈춰도 거친 모델이 남음', 'e58'),
    ('M197', E, 'Math.max(hx1 - hx0, hz1 - hz0) > 14 ? 8 : 0', 'false ? 8 : 0', '방 하나를 봐도 집 전체를 그림', 'e58'),
    ('M198', E, 'for (const g of [...this.pks, ...this.fans', 'for (const g of [...[], ...[]', '눈 오는 화면에서 청소기·팬을 조각조각 그림', 'e58'),
    ('M199', E, '* 0.95, C = [', '* 6, C = [', '가벼운 모델이 눈에 띄게 거침', 'e58'),
    ('M200', E, "if (!this.seX && (!this.c.season?.on || this.c.mini)) return this.seaOff();", 'if (this.c.mini) return this.seaOff();', '안 켠 집에도 꾸밈이 나옴', 'e59'),
    ('M201', E, "if (this.sea && this.seaDo('hitAt')) return; /* 장식을 누름 */", '', '장식을 누르면 그 밑의 방이 열림', 'e59'),
    ('M202', 'src/season/layer.js', 'catch (e) { return v0.seaBad(e); }', 'catch (e) { throw e; }', '꾸밈의 오류로 꾸밈이 얼어붙음', 'e59'),
    ('M203', 'src/season/layer.js', "this.k0 = k; this.act = Math.max(this.act, performance.now() - 9000); this.sync(); this.wake();", "this.k0 = k; this.wake();", '집을 돌릴 때 전구 빛이 집과 따로 놂', 'e59'),
    ('M204', 'src/season/layer.js', "Math.min(con(w0), con(mix(w0, w1, 0.6))) < 4.6", "false", '날씨 칸 글자가 안 읽힘', 'e59'),
    ('M205', 'src/season/layer.js', "if (i >= 0) L.splice(i, 1);", "", '꾸밈을 끄고 켤 때마다 눈이 쌓임', 'e59'),
    ('M206', E, "this.sxA = true; const g = this.gen; this.h.callWS", "const g = this.gen; this.h.callWS", '날씨 기록을 계속 다시 물음', 'e59'),
    ('M207', 'src/editor/ui2.js', "if (this.sP && !(this.tab === 'view' && this.sv2 === 'sea')) this.seaT(null);", "", '계절 미리 보기가 다른 탭에서도 남음', 'e59'),
    ('M208', E, "h = Math.ceil(this.H / q), mk", "h = Math.ceil((this.H - (this.pad?.b || 0)) / q), mk", '구름 그림자가 단추 줄 위에서 가로로 끊김', 'e60'),
    ('M209', E, "if (!mv && this.lt && t - this.lt < 22) return nx();", "if (this.lt && t - this.lt < 22) return nx();", '패널과 함께 집이 움직일 때 한 장씩 건너뜀', 'e57'),
    ('M210', E, "for (const el of [hd, this.navE]) el.addEventListener('pointerdown'", "for (const el of [hd]) el.addEventListener('pointerdown'", '방 단추 줄에서 밀면 카드는 그대로이고 방이 눌림', 'e39'),
    ('M211', E, "nc = this.sdg && !q && !pn.contains(e.target);", "nc = false;", '카드가 미끄러지는 동안 닿은 방 단추가 눌림', 'e39'),
    ('M212', E, "mod((q+ij)*5.-vc.xz+vr.x,2.*vr.x)-vr.x;", "mod((q+ij)*5.-vc.xz,2.*vr.x)-vr.x;", '확대·축소하면 눈과 비의 모양이 통째로 바뀜', 'e57'),
    ('M213', E, "> D[2]) { D = null; nc = true; }", "> 1e4) { D = null; nc = true; }", '짧게 민 것이 그 밑의 단추를 누름', 'e61'),
    ('M214', E, "left:0;top:0;z-index:32;", "left:0;top:0;z-index:30;", '길게 누르기 말풍선이 창 뒤에 숨음', 'e62'),
    ('M215', E, "up = y - q.top - h - 44,", "up = y - q.top - h / 2,", '길게 누르기 말풍선이 손가락에 가림', 'e62'),
    ('M216', E, ".nar .seg.gl{background:rgb(var(--sf,16 19 30))}", "", '아래 탭 줄 뒤로 목록의 글자가 비침', 'e60'),
    ('M217', E, "clamp(Math.floor(n * st + 1e-6), 1, 100)", "clamp(Math.round(n * st), 1, 100)", '3단 선풍기의 2단이 3단으로 켜짐', 'e63 e64'),
    ('M218', E, "(w.v === act || (w.tol && act != null && Math.abs(w.v - act) <= w.tol))", "w.v === act", '색온도를 기기가 반올림하면 됐는데도 기다림', 'e63'),
    ('M219', E, "if (this.pop?.v.d === 'cover') this.pop.upd(); }", "}", '커튼이 움직여도 열어 둔 창은 그대로', 'e64'),
    ('M221', E, "left:0;top:0;z-index:32;", "left:0;top:0;z-index:32;}.hb{pointer-events:none;position:absolute;", '알림 띠가 뜨면 카드 전체가 안 눌림', 'e68'),
    ('M222', U, "if (!o.rooms.length && !confirm(", "if (false && !confirm(", '방이 없는 집을 말없이 저장', 'e41'),
    ('M223', U2, "(typeof f.s === 'number' && f.s) || 1", "f.s || 1", '문 방향이 이상하면 도면에 NaN', 'e41'),
    ('M224', E, "Date.now() - off * 864e5, t0 = t1 - 864e5", "Date.now() + off * 864e5, t0 = t1 - 864e5", '되돌려보기가 다른 날을 보여 줌', 'e65'),
    ('M225', E, "Date.now() - c.t < 3e5) return;", "Date.now() - c.t >= 3e5) return;", '추세를 펼 때마다 기록을 다시 물음', 'e65'),
    ('M226', G, "const sol = (i, j) => S.has(i + ',' + j)", "const sol = (i, j) => S.has(i - ',' + j)", '방 사이 좁은 틈의 벽이 방 안으로 튀어나옴', 'e69'),
    ('M227', A, "f.z >= k[1] && f.z <= k[3]); if (Rq", "f.z < k[1] && f.z <= k[3]); if (Rq", '잘린 모서리에 가구를 놓음', 'e69'),
    ('M228', U2, "!put.has(e) && !R[e]?.hidden && q.every(", "!put.has(e) && q.every(", '숨긴 센서가 항목 찾기에 나옴', 'e69'),
    ('M229', U, "all = D[ax] === D[ax + 2] ? D[ax] : 0", "all = 0", '방을 옮겨도 창이 따라오지 않음', 'e69'),
    ('M230', E, "e.pointerType === 'mouse' ? 30 : 10]", "e.pointerType === 'mouse' ? 1e9 : 10]", '마우스로 길게 끌어도 불이 켜짐', 'e61'),
    ('M231', U, "requestAnimationFrame(() => this.dg === g && this.fit3());", "", '같이 보기를 켠 채 좁아지면 도면이 사라짐', 'e69'),
    ('M232', U, "[x, z] = [[0.3, 0.3], [-0.3, 0.3]", "[x, z] = [0.3, 0.3] || [[0.3, 0.3], [-0.3, 0.3]", '구석의 가구를 하나 더 놓으면 방 밖', 'e69'),
    ('M233', E, "u.am.value = this.fxV1(k, 'n') / 3;", "u.am.value = 1 / 3;", '눈의 양을 정해도 그대로', 'e71'),
    ('M234', 'src/season/layer.js', "if (my?.items) for (const q of my.items)", "if (0) for (const q of my.items)", '내 장식 대신 원래 장식이 나옴', 'e71'),
    ('M235', E, "if (this.fk !== fk) { this.fk = fk; this.v.setFx(fx); }", "", '효과를 바꿔도 화면이 그대로', 'e71'),
    ('M236', E, "n < 5 && a.index?.count > 4e5 && this.up && this.lgK === k && this.busyH(150)", "n < 1e9 && this.up && this.lgK === k && this.busyH()", '계속 만지면 가벼운 모델이 안 만들어짐', 'e72'),
    ('M238', E, "m < this.qn0.m * 0.8", "m < 0", '30장 묶임이 풀린 뒤 다시 맞추지 않음', 'e72'),
    ('M239', E, "o.receiveShadow = b.rs;", "o.receiveShadow = true;", '합친 천장 팬이 회색이 됨', 'e72'),
    ('M240', E, "(sk ? 'k' : gz ? 'z' + gz[0] : '')", "(sk ? 'k' : '')", '다른 재질이 셰이더를 돌려 씀(TV 화면이 새까맘)', 'e73'),
    ('M241', E, "if (Object.keys(this.wt).length < n)", "if (0)", '됐는데도 보내는 중이 남음', 'e63'),
    ('M242', E, "k: 'made' + (e || '')", "k: 'made'", '빛나는 부품이 다른 조명의 상태를 따라감', 'e74'),
    ('M243', 'src/editor/ui2.js', "if (im) this.hs.callWS({ type: 'image/delete'", "if (0) this.hs.callWS({ type: 'image/delete'", 'AI에게 보여 준 사진이 HA에 남음', 'e74'),
    ('M244', S, "'o', 'url', 'img', 'lk', 'nm', 'hinge', 'gy']) delete q[k]", "'o', 'url', 'img', 'lk', 'nm', 'hinge', 'gy']) q[k]", '수정본의 설정으로 종류와 기기를 바꿔 치움', 'e74'),
    ('M245', E, "(this.mT1 || 0) > 3e5 || (this.mTA || 0) > 1.5e6", "0", '부품이 지나치게 많은 설정이 폰을 멈춤', 'e74'),
    ('M246', U2, "'string' ? v.replace(/[\\p{C}\\p{Zl}\\p{Zp}`]+/gu, ' ').slice(0, 80) : v)); /* 이름에", "'string' ? v : v)); /* 이름에", '모양 이름으로 AI에게 지시를 끼워 넣음', 'e74'),
    ('M247', E, "if (q.L.length === L.length && ", "if (0 && ", '크기를 바꾼 수정본에서 남의 부품을 고침', 'e74'),
    ('M248', U2, "if (i < 0) throw new Error('기다리는 동안 그 가구가", "if (0) throw new Error('기다리는 동안 그 가구가", '기다리는 사이 바뀐 가구에 늦은 답을 넣음', 'e74'),
    ('M249', E, "if (!h) return; h = GATE(h); const o = this.h;", "if (!h) return; const o = this.h;", '카드가 HA의 틀린 속성에 멈춤', 'e75'),
    ('M250', E, "alone(v, f) { try { f(); } catch (e) {", "alone(v, f) { f(); try { } catch (e) {", '기기 하나의 오류로 나머지 화면이 멈춤', 'e75'),
    ('M251', U, "if (!h) return; h = GATE(h); const f", "if (!h) return; const f", '편집 화면이 HA의 틀린 속성에 멈춤', 'e75'),
    ('M253', E, "} catch (e) { no(e); q.result.close(); } }; });", "} finally { } }; });", '화면 그림을 저장하지 못하면 오류가 밖으로 새고 기다리던 쪽이 멈춤', 'e75'),
    ('M252', U2, "const q0 = m?.b && c.v.partsL", "const q0 = 0 && c.v.partsL", '크기를 바꾼 수정본을 다시 고치면 앞서 고친 것이 사라짐', 'e74'),
    ('M237', E, "if (m <= 18.3) { this.qnB", "if (m <= 21) { this.qnB", '재기 전의 느린 기기가 계속 버벅임', 'e72'),
]

def sh(c, **k): return subprocess.run(c, shell=True, capture_output=True, text=True, **k)
def plant_check(root):
    """버그마다 원래 조각이 몇 곳에 있는지. 한 곳이어야 심을 수 있음"""
    src = {}; out = {}
    for id, f, a, b, d, t in M:
        if f not in src: src[f] = open(root + f).read() if os.path.exists(root + f) else ''
        out[id] = src[f].count(a)
    return out
def run_test(tmp, spec, log):
    """시험 하나를 임시 사본에서 돌림. (실패했는가, 초, 까닭)"""
    name, _, envs = spec.partition('@'); env = dict({k: v for k, v in os.environ.items() if k not in ('H3D_ART', 'H3D_TMP', 'DIST')}, PYTHONDONTWRITEBYTECODE='1', H3D_ART=tmp + 'art',  PORT=str(random.randint(20000, 29000)))
    for kv in filter(None, envs.split(',')): k, _, v = kv.partition('='); env[k] = v
    c = ['node', name] if name.endswith('.mjs') else [sys.executable, name + '.py']; t0 = time.time()
    try: r = subprocess.run(c, cwd=tmp + 'tests', env=env, capture_output=True, text=True, timeout=int(os.environ.get('LIMIT', '900'))); s = r.stdout + r.stderr; code = r.returncode
    except subprocess.TimeoutExpired as e: s = str(e.stdout or '') + '\n시간 넘김'; code = 124
    open(log, 'w').write(s); f = code != 0 or bool(re.search(r'실패 \[.+\]|^실패 [^\[]', s, re.M)); why = ''
    if f: m = re.findall(r'^실패 ?[^\[\n].*|.*Error.*|.*시간 넘김.*', s, re.M); why = (m[0] if m else f'exit {code}')[:200]
    return f, round(time.time() - t0), why
def main():
    a = sys.argv[1:]; opt = lambda n: (a.pop(a.index(n)), True)[1] if n in a else False
    def val(n):
        if n in a: i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    root = val('--root'); root = (os.path.abspath(root) + '/') if root else ROOT; over = val('--tests'); out = val('--out'); every = opt('--all')
    if opt('--list'):
        for id, f, x, y, d, t in M: print(id, f, d, '|', t)
        return 0
    if opt('--check'):
        n = plant_check(root); badp = {k: v for k, v in n.items() if v != 1}
        for k, v in badp.items(): print(f'심지 못함 {k}: 원래 조각이 {v}곳 ({[m for m in M if m[0] == k][0][1]}) {[m for m in M if m[0] == k][0][4]}')
        print(f'{root}: 버그 {len(M)}개 가운데 {len(M) - len(badp)}개를 심을 수 있음'); return 1 if badp else 0
    if not a: print(__doc__); return 2
    ids = [m[0] for m in M] if 'ALL' in a else a; unknown = [i for i in ids if i != 'M00' and i not in [m[0] for m in M]]
    if unknown: print('모르는 번호', unknown); return 2
    tmp = tempfile.mkdtemp(prefix='h3d-mut-') + '/'; logs = tmp + 'logs/'; res = {}; base_ok = {}
    try:
        for n in os.listdir(root):
            if n in ('.git', 'node_modules') or n.startswith('.sbx'): continue
            (shutil.copytree if os.path.isdir(root + n) else shutil.copy)(root + n, tmp + n)
        for f in os.listdir(HERE):  # 시험은 이 파일이 있는 저장소의 것을 씀 (--root로 다른 코드를 볼 때도)
            if os.path.isfile(HERE + f): shutil.copy(HERE + f, tmp + 'tests/' + f)
        os.symlink(ROOT + 'node_modules', tmp + 'node_modules'); os.makedirs(logs)
        for f in os.listdir(tmp + 'tests/fixtures'):  # 시험들이 /tmp에서 읽음 (tests/run.sh와 같음)
            if f.endswith('.json'): shutil.copy(tmp + 'tests/fixtures/' + f, tempfile.gettempdir() + '/' + f)
        build = lambda: sh('node src/build.mjs', cwd=tmp)
        if build().returncode: print('안 심은 코드가 빌드되지 않음'); return 2
        need = ' '.join(over.split() if over else [t for m in M if m[0] in ids for t in m[5].split()])
        for pre, made in (('e22', 'tp_a34.json'), ('e5', 'made2.json')):  # 다른 시험이 쓰는 집을 만드는 시험 (run.sh와 같음)
            if re.search(r'\b(e2|e3|e6|e12|e16|e20|e23|e24|e25|e41)\b', need) and not os.path.exists(tempfile.gettempdir() + '/' + made): print(f'준비: {pre}', flush=True); run_test(tmp, pre, logs + f'pre-{pre}.log')
        for id in ids:
            if id == 'M00': f = x = y = None; d = '아무것도 안 심음 (기준)'; tests = sorted({t for m in M for t in m[5].split()})
            else: _, f, x, y, d, tests = [m for m in M if m[0] == id][0]; tests = tests.split()
            tests = over.split() if over else tests; row = res[id] = {'d': d, 'state': None, 'ran': []}
            if f:
                src = open(tmp + f).read()
                if src.count(x) != 1: row['state'] = '심지 못함'; row['why'] = f'원래 조각이 {src.count(x)}곳'; print(f'심지 못함 {id} {d}: {row["why"]}', flush=True); continue
                open(tmp + f, 'w').write(src.replace(x, y))
            try:
                if f and build().returncode: row['state'] = '잡음'; row['by'] = '빌드'
                else:
                    for t in tests:
                        fl, sec, why = run_test(tmp, t, f'{logs}{id}-{t.split("@")[0]}.log'); row['ran'].append([t, fl, sec, why])
                        if fl and not row.get('by'): row['by'] = t
                        if fl and not every: break
                    row['state'] = '잡음' if row.get('by') else '놓침'
            finally:
                if f:
                    open(tmp + f, 'w').write(src)
                    if build().returncode: raise SystemExit(f'{id} 뒤에 원래 코드로 되돌려 빌드하지 못함')
            # 잡았다는 시험이 버그 없이도 실패하면 잡은 것이 아님. 처음 잡은 시험마다 안 심은 코드로 한 번 돌려 봄
            if f and row.get('by') and row['by'] != '빌드':
                if row['by'] not in base_ok: base_ok[row['by']] = not run_test(tmp, row['by'], f'{logs}base-{row["by"].split("@")[0]}.log')[0]
                if not base_ok[row['by']]: row['state'] = '시험 고장'; row['why'] = f'{row["by"]} 시험이 버그를 안 심어도 실패함'
            print(f'{row["state"]} {id} {d}' + (f' ← {row["by"]}' if row.get('by') else '') + '  [' + ', '.join(f'{t.split("@")[0]} {"X" if fl else "o"} {sec}초' for t, fl, sec, _ in row['ran']) + ']', flush=True)
            if out: json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
    finally:
        if not os.environ.get('KEEP'): shutil.rmtree(tmp, ignore_errors=True)
        else: print('임시 폴더', tmp)
    print('\n── 결과 ──')
    for id, r in res.items(): print(f'{r["state"]} {id} {r["d"]}' + (f' ← {r["by"]}' if r.get('by') else '') + (f' ({r["why"]})' if r.get('why') else ''))
    n = lambda s: sum(1 for r in res.values() if r['state'] == s); base = 'M00' in res
    print(f'잡음 {n("잡음")}, 놓침 {n("놓침")}, 심지 못함 {n("심지 못함")}' + (f', 시험 고장 {n("시험 고장")}' if n('시험 고장') else ''))
    if base: return 1 if res['M00']['state'] == '잡음' else 0  # 기준은 아무것도 실패하지 않아야 함
    return 1 if n('놓침') or n('심지 못함') or n('시험 고장') else 0
if __name__ == '__main__': sys.exit(main())
