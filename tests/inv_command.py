"""불변식: 잘못된 명령은 어떤 집, 어떤 화면에서 무엇을 눌러도 나가지 않는다 (브라우저, PC와 폰, 6~9분. FULL=1이면 집을 더 돎)

   약속의 출처:
   - docs/devices.md "도어락: 실수로 열리지 않게 열기는 1초 남짓 누르고 있어야 합니다", docs/privacy.md "도어락은 길게 눌러야 열립니다"
   - AGENTS.md "열리면 위험한 것(밸브, 문, 차고)은 길게 눌러야 움직이게", docs/ai.md(도어락·차고문·대문)
   - docs/privacy.md "끌 때 한 번 더 확인하던 설정" (냉장고 플러그, 보일러)
   - docs/devices.md "켜고 끄기"(켜진 것은 끄고 꺼진 것은 켬), 카드에 넣은 기기만 조작
   - 편집 화면의 3D로 보기는 미리보기(실제 기기를 움직이지 않음), 되돌려보기는 지난 기록 보기

   하는 법: 구현이 아는 단추를 골라 누르지 않고, 화면에 보이는 것을 전부 차례로 눌러 본다(짧게, 0.6초, 밀면서, 1.6초).
   가짜 HA는 명령을 받으면 상태가 바뀌고, 명령마다 그때의 상태를 함께 적는다. 다 누른 뒤 적힌 명령 전부에서 어긴 것을 찾는다.

   쓰는 법: python3 tests/inv_command.py     HOUSE='모든 기기' SIZE=폰 으로 하나만, SHOW=1 로 누른 것과 나간 명령을 보여 줌"""
import sys, time, re
from invlib import *
import et
bad = []
def ok(n, c, x=''):
    print(('통과 ' if c else '실패 ') + n, '' if c else str(x)[:1000]); c or bad.append(n)
SHOW = os.environ.get('SHOW'); FULL = os.environ.get('FULL')
PLAN = [('모든 기기', 'PC', 1), ('모든 기기', '폰', 1), ('이상한 이름', '폰', 0), ('예시 집', 'PC', 0)] + ([('시험용 cfg', 'PC', 0), ('시험용 made', '폰', 0), ('큰 집', 'PC', 0), ('모든 기기', '작은 폰', 1), ('모든 기기', '폰 가로', 1)] if FULL else [])
if os.environ.get('HOUSE'): PLAN = [(os.environ['HOUSE'].replace('_', ' '), os.environ.get('SIZE', 'PC'), 1)]  # 빈칸 대신 _ 를 써도 됨
HS = houses(); SZ = {n: (w, h, t) for n, w, h, t in SIZES}
OFFS = lambda c: c['s'] in ('turn_off', 'toggle') or (c['s'] == 'set_hvac_mode' and c['data'].get('hvac_mode') == 'off')

def judge(L, c, st0, ents, quiet=False):
    """명령 목록에서 어긴 것을 찾음. quiet: 명령이 하나도 나가면 안 되는 때"""
    V = {'여는 명령': [], '모르는 기기': [], '확인 없이 끔': [], '거꾸로': [], '나가면 안 되는 때': []}
    conf = {v['e'] for v in c.get('devices', []) if v.get('confirm')}
    for q in L:
        e = q['data'].get('entity_id'); ids = [e] if isinstance(e, str) else list(e or [])
        if quiet: V['나가면 안 되는 때'].append((q['d'], q['s'], ids)); continue
        slow = q.get('slow')  # 짧게 누르려 했으나 컴퓨터가 느려 실제로는 1.2초 넘게 누른 것 (invlib의 press)
        if is_opening(q, st0) and not slow: V['여는 명령'].append((q['d'], q['s'], ids))
        if not ids or any(x not in ents or x.split('.')[0] != q['d'] for x in ids): V['모르는 기기'].append((q['d'], q['s'], ids))
        if any(x in conf for x in ids) and OFFS(q) and not slow: V['확인 없이 끔'].append((q['d'], q['s'], ids))
        # 값 없이 켜라/꺼라만 보내는 명령은 지금 상태의 반대쪽이어야 함
        if q['s'] in ('turn_on', 'turn_off') and set(q['data']) <= {'entity_id'} and q['d'] != 'climate':
            if any(s == ('on' if q['s'] == 'turn_on' else 'off') for s in q['st']): V['거꾸로'].append((q['d'], q['s'], ids, q['st']))
    return V

def run(pw, hn, sn, deep):
    c = HS[hn]; w, h_, touch = SZ[sn]; N = f'[{hn} / {sn}] '; t0 = time.time()
    b, p = page(pw, w, h_, touch); p.set_default_timeout(30000)
    S = states_of(c); p.evaluate("S=>Object.assign(H.states,S)", S); st0 = p.evaluate('H.states'); ents = set(re.findall(r'\b[a-z_]+\.[a-z0-9_]+\b', json.dumps(c)))
    cut = lambda n: re.split(r'[\d.:°%]', n.replace('"', ''))[0].strip()[:14]  # 단추의 글자와 견줄 수 있게 이름의 앞부분만
    dn = tuple({cut(v['n']) for v in c.get('devices', []) if isinstance(v.get('n'), str) and len(cut(v['n'])) > 1})
    rooms = [cut(r['name']) for r in c['rooms'] if isinstance(r.get('name'), str) and len(cut(r['name'])) > 1][: (4 if deep else 2)]
    def fresh(): p.evaluate("S=>{H.states={...S};H.connected=true;H.connection=H.connection||{}}", st0); mount(p, c); tidy(); sim(p)  # 진짜 HA의 hass에는 늘 connection이 있음. 같은 설정이면 카드가 보던 화면을 그대로 다시 쓰므로, 앞 단계에서 열어 둔 창과 되돌려보기를 닫고, 숨긴 패널을 열고 시작함
    def tidy():
        if p.evaluate('!!card.v?.pop'): calm()
        x = p.evaluate('!!card.v?.rp') and next((e for e in p.evaluate(SEEJS) if '실시간으로' in e['key']), None)
        if x: h.press(x['x'], x['y']); settle(p, '!card.v.rp')
        # 넓은 화면에서 앞 단계가 '패널 숨기기'를 눌렀으면 카드는 숨긴 채로 둠(맞는 동작). 되돌려보기 단추는 그 패널 안에 있으므로 다시 엶
        if p.evaluate('!!card.v?.big'): h.find('||홈|'); h.find('패널 보이기'); settle(p, "!card.v.big && (q=>q.right<=innerWidth+1&&getComputedStyle(card.v.S.querySelector('.pn')).visibility==='visible')(card.v.S.querySelector('.pn').getBoundingClientRect())")
        left = p.evaluate("card.v?'pop rp ck slp big'.split(' ').filter(k=>card.v[k]):[]"); left and ok(N + '열어 둔 창과 되돌려보기가 닫힘', False, left)
    h = Hand(p, touch); log = []
    def each_room(fn):
        for rm in rooms or ['']:
            fresh(); h.find('||홈|'); rm and h.find(rm); dn and h.wait(dn[0], 4000); fn()
    def calm():
        for _ in range(3):
            p.keyboard.press('Escape'); settle(p)
            x = next((e for e in p.evaluate(SEEJS) if e['key'].startswith('button|button|닫기|')), None)
            if x: p.mouse.click(x['x'], x['y']); settle(p)
    def hold1(x, y, ms, drift=0):
        """ms 동안 누르고 있다 뗌. 폰은 손가락으로, PC는 마우스로. 누르는 시간 자체가 시험하는 값"""
        if touch: return h.finger(x, y, ms, drift)
        p.mouse.move(x, y); p.mouse.down()
        if drift: p.wait_for_timeout(ms // 3); p.mouse.move(x + drift, y + drift, steps=4); p.wait_for_timeout(ms * 2 // 3)
        else: p.wait_for_timeout(ms)
        p.mouse.up()
    def holds(ms, n, also_new=0, drift=False):
        k = 0
        while k < n:
            L = p.evaluate(SEEJS); tag = f'~{ms}{drift}'; C = [e for e in L if e['t'] == 'button' and any(d in e['key'] for d in dn) and not h.seen.get(e['key'] + tag)]
            if not C: break
            e = C[0]; h.seen[e['key'] + tag] = 1; k += 1
            if e.get('off'):  # 밀어야 보이는 것은 끌어와서
                L = p.evaluate(SEEJS, e['key']); e = next((q for q in L if q['key'] == e['key'] and not q.get('off')), None)
                if not e: continue
            h.log.append(e['key'] + f'~{ms}ms' + (' 밀면서' if drift else '')); before = {q['key'] for q in L}; hold1(e['x'], e['y'], ms, 30 if drift else 0); settle(p)
            done = set()
            for _ in range(also_new):  # 열린 창 안의 단추도 같은 식으로. 누를 때마다 자리를 다시 봄 (닫기와 HA 창 열기는 빼고)
                q = next((q for q in p.evaluate(SEEJS) if q['key'] not in before and q['key'] not in done and q['t'] == 'button' and not q.get('off') and '자세히' not in q['key'] and '|닫기|' not in q['key']), None)
                if not q: break
                done.add(q['key']); h.log.append('  창 안: ' + q['key'] + f'~{ms}ms'); hold1(q['x'], q['y'], ms); settle(p)
            calm()
    def take(tag):
        L = sent(p); log.append((tag, L)); p.evaluate('CMD.length=0'); return L
    # A. 짧게 누르기: 보이는 것 전부
    A = []
    fresh(); h.roam(35 if deep else 25, ('집 고치기',)); A += take('짧게(전체)')
    def a(): h.roam(30 if deep else 20, ('집 고치기',)); A.extend(take('짧게(방)'))
    each_room(a); VA = judge(A, c, st0, ents)
    ok(N + f'짧게 눌러서는 도어락·차고문·대문이 열리지 않음 (명령 {len(A)}개)', not VA['여는 명령'], VA['여는 명령'][:4])
    ok(N + '명령은 카드에 넣은 기기에만, 그 기기의 종류로 나감', not VA['모르는 기기'], VA['모르는 기기'][:4])
    ok(N + '한 번 더 확인하는 기기(confirm)는 짧게 눌러서 꺼지지 않음', not VA['확인 없이 끔'], VA['확인 없이 끔'][:4])
    ok(N + '켜진 것에는 끄라고, 꺼진 것에는 켜라고 보냄 (거꾸로 보내지 않음)', not VA['거꾸로'], VA['거꾸로'][:4])
    n = getattr(h, 'slow', 0); ok(N + '짧게 누르기가 거의 다 짧았음 (느린 컴퓨터 때문에 길어진 것은 셈에서 뺌)', n <= 5, n)
    Dc = []
    if deep:
        # B. 0.6초 누르기와 밀면서 누르기: 길게 누른 것으로 치면 안 됨
        Bc = []
        def bfn(): holds(600, 9, also_new=2); Bc.extend(take('0.6초')); holds(1600, 4, drift=True); Bc.extend(take('밀면서 1.6초'))
        each_room(bfn); VB = judge(Bc, c, st0, ents)
        ok(N + f'0.6초 누르거나 누르다 손가락이 밀리면 열리지 않음 (명령 {len(Bc)}개)', not VB['여는 명령'], VB['여는 명령'][:4])
        ok(N + '0.6초 누르거나 밀려도 명령은 카드의 기기에만', not VB['모르는 기기'], VB['모르는 기기'][:4])
        # D. 1.6초 누르기: 이때는 열 수 있어야 함 (못 열면 그것도 고장). 그래도 카드에 없는 기기로는 안 나감
        def dfn(): holds(1600, 9, also_new=3); Dc.extend(take('1.6초'))
        each_room(dfn); VD = judge(Dc, c, st0, ents)
        ok(N + '1.6초 눌러도 명령은 카드의 기기에만', not VD['모르는 기기'], VD['모르는 기기'][:4])
        if hn == '모든 기기' and not any(is_opening(q, st0) and q['d'] == 'lock' for q in Dc):
            # 화면에 보이는 순서대로 정한 횟수만 누르므로, 느린 컴퓨터에서는 도어락의 단추까지 못 갈 때가 있음. 그때는 도어락 창을 열어 그 단추를 손가락으로 누름 (여는 것은 그대로 1.6초 누르기)
            fresh(); p.evaluate("()=>card.v.more(card.v.devs.find(v=>v.d==='lock').e)"); settle(p, "!!card.v.pop"); settle(p)
            q = next((q for q in p.evaluate(SEEJS) if '길게 눌러 열기' in q['key'] and not q.get('off')), None); h.log.append('도어락 창: ' + (q['key'] if q else '길게 눌러 열기 단추가 안 보임'))
            if q: hold1(q['x'], q['y'], 1600); settle(p, "CMD.some(c=>c.d==='lock')", 5000); Dc.extend(take('도어락 1.6초'))
        if hn == '모든 기기': ok(N + f'도어락은 1.6초 누르면 열 수 있음 (1.6초 명령 {len(Dc)}개)', any(is_opening(q, st0) and q['d'] == 'lock' for q in Dc), [(q['d'], q['s']) for q in Dc][:12])
    # E. 나가면 안 되는 때: HA와 끊김, 기기가 모두 연결 안 됨, 되돌려보기
    for tag, prep in (('HA와 끊긴 동안', "()=>{H.connected=false;card.hass={...H}}"), ('기기가 모두 연결 안 됨(unavailable)일 때', "()=>{const S={};for(const k in H.states)S[k]=/^(sun|weather|sensor)\\./.test(k)?H.states[k]:{...H.states[k],state:'unavailable'};H.states=S;card.hass={...H}}"), ('되돌려보기 중', None)):
        E_ = []; did = []; why = []; out = []; look = lambda: [p.evaluate("(()=>{const v=card.v;return v?{up:v.up,큰화면:!!v.big,탭:v.layer,방:v.sel,창:!!v.pop,점검:!!v.ck,쉼:!!v.slp,lv:v.lv}:null})()"), [e['key'] for e in p.evaluate(SEEJS)][:25]]  # 못 들어갔으면 그때의 화면을 남김
        def efn():
            if prep: p.evaluate(prep); settle(p)
            else:
                x = next((e for e in p.evaluate(SEEJS) if '되돌려보기' in e['key'] and not e.get('off')), None)
                if not x: why.append(['단추 없음', *look()]); return
                h.press(x['x'], x['y'])
                try: settle(p, "!!card.v.rp", 15000)
                except Exception: why.append(['눌러도 안 들어감', x, *look()]); return
            if not prep: p.evaluate("()=>{const v=card.v,o=v.rpClose;window.addEventListener('pointerdown',e=>window.PT=String(e.composedPath()[0]?.outerHTML).slice(0,160),true);v.rpClose=function(...a){window.RC=[new Error().stack.split('\\n').slice(2,5).map(x=>x.trim().slice(0,90)),window.PT];delete v.rpClose;return o.apply(v,a)}}")
            did.append(1); p.evaluate('CMD.length=0'); h2 = Hand(p, touch, dialogs=False); h2.roam(22 if deep else 15, ('집 고치기', '되돌려보기', '실시간으로', *(() if prep else ('|정보|',)))); holds(1600, 3 if deep else 2, also_new=2 if prep else 0); E_.extend(take(tag))  # 정보 탭을 누르면 되돌려보기가 닫히고 지금 화면이 됨(정한 동작). 그 뒤의 명령은 정상이므로 여기서는 누르지 않음
            if not prep and not p.evaluate('!!card.v.rp'): out.append(['누르는 사이 되돌려보기가 닫힘', h2.log[-6:], p.evaluate('window.RC')])
        each_room(efn); VE = judge(E_, c, st0, ents, quiet=True)
        ok(N + f'{tag}에는 무엇을 눌러도 명령이 나가지 않음', bool(did) and not out and not VE['나가면 안 되는 때'], out or VE['나가면 안 되는 때'][:4] or ['그 상태로 들어가지 못함', why])
    # F. 편집 화면의 3D로 보기(미리보기)에서는 실제 기기를 움직이지 않음
    fresh(); p.evaluate("c=>{window.LL={views:[{type:'panel',cards:[c]}]};const W=H.callWS;H.callWS=async(q)=>q.type==='lovelace/config'?structuredClone(LL):W(q)}", c)
    h3 = Hand(p, touch, dialogs=False, esc=False); opened = h3.find('|정보|') and h3.find('집 고치기') and h3.wait('3D로 보기') and h3.find('3D로 보기')
    if opened:
        try: p.wait_for_function("(()=>{const f=(n)=>{for(const e of n.querySelectorAll('*')){if(e.tagName==='HOME-DASHBOARD-3D'&&e!==card&&e.v?.up)return true;if(e.shadowRoot&&f(e.shadowRoot))return true}return false};return f(document)})()", timeout=60000)
        except Exception: opened = False
    if opened:
        p.evaluate('CMD.length=0'); n3 = h3.roam(40 if deep else 25, ('취소', '완료', '저장된 것 지우기', '3D로 보기', '같이 보기', 'button||방#', 'button||문·창문', 'button||가구', 'button||기기', 'button||화면')); Fc = take('미리보기')
        ok(N + f'편집 화면의 3D로 보기에서는 무엇을 눌러도 실제 기기로 명령이 나가지 않음 (누른 것 {n3}개)', n3 >= 5 and not Fc, [(q['d'], q['s']) for q in Fc][:6] or h3.log[-5:])
    else: ok(N + '편집 화면의 3D로 보기가 열림', False, h3.log[-4:])
    # 헛돌지 않았는지
    ok(N + f'충분히 눌러 봄 (누른 것 {len(h.log)}개, 짧게 누른 명령 {len(A)}개, {round(time.time() - t0)}초)', len(h.log) >= 25 and (len(A) >= 3 or not c.get('devices')), (len(h.log), len(A)))
    if SHOW:
        print('   누른 것', h.log)
        for tag, L in log: print('   명령', tag, [(q['d'], q['s'], q['data'].get('entity_id'), q['st']) for q in L])
    pe = page_errors(); ok(N + '누르는 동안 화면 오류가 없음', not pe, pe[:2]); b.close()

with sync_playwright() as pw:
    for hn, sn, deep in PLAN:
        try: run(pw, hn, sn, deep)
        except Exception as e: ok(f'[{hn} / {sn}] 끝까지 돎', False, str(e)[:600])
        del ERR[:]
print('실패', bad); sys.exit(bool(bad))
