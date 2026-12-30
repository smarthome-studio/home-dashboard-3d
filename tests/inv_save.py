"""불변식: 편집 화면은 집을 잃어버리지 않는다. 어떤 집을 열어 무엇을 눌렀든 (브라우저, PC와 폰, 5~8분. FULL=1이면 예전 집 전부)

   약속의 출처: docs/edit.md("다 되면 완료를 누릅니다. 저장까지 저절로 됩니다", "실수하면 되돌리기를 누릅니다. 모두 버리려면 취소"),
   docs/privacy.md(설정은 내 HA의 대시보드 설정에만), src/schema.js 머리말(여기 적힌 것만 통과), tests/e41.py가 말하는 "예전 집을 열고 고쳐도 하나도 없어지지 않음"

   집마다 확인하는 것:
   1. 열고 바로 완료, 열고 취소: 저장이 일어나지 않음 (고친 것이 없는데 HA 설정을 건드리지 않음)
   2. 보이는 것을 차례로 눌러 고치는 동안: 고친 뒤에는 '다시 하기'가 비고, '되돌리기'는 한 번에 한 걸음씩 실제로 집을 바꾸며,
      끝까지 되돌리면 처음 집과 한 글자도 다르지 않고, 끝까지 다시 하면 고친 집과 같음
   3. 완료: 저장은 꼭 한 번. 저장된 설정은 형식 검사를 오류 없이 지나고(다시 검사해도 그대로), 없는 방을 가리키는 것이 없음
   4. 방 하나를 지우고 완료: 그 방과 그 방을 가리키던 것(기기, 공기 센서, 함께 켤 것)만 빠지고 가구·문 알림의 방 표시는 지워지며, 나머지 방과 기기는 그대로
   고치는 집의 모습은 편집 화면이 들고 있는 설정(ed.d)을 읽어서 봄(읽기만 함). 누르는 것은 모두 화면의 단추.

   쓰는 법: python3 tests/inv_save.py     HOUSE='방을 가리키는 집' SIZE=폰, SHOW=1"""
import sys, time, re
from invlib import *
import et
bad = []
def ok(n, c, x=''):
    print(('통과 ' if c else '실패 ') + n, '' if c else str(x)[:1000]); c or bad.append(n)
SHOW = os.environ.get('SHOW'); FULL = os.environ.get('FULL')
HS = houses(('one', 'two', 'risky', 'names', 'fx', 'old', 'big', 'example')); HS['방을 가리키는 집'] = house_refs(); SZ = {n: (w, h, t) for n, w, h, t in SIZES}
PICK = ['방을 가리키는 집', '방 둘', '이상한 이름', '시험용 cfg', '예전 v1.0.0-yaml', '예전 v1.3.2-auto3', '예시 집', '방 하나']
PLAN = [(n, ('PC', '폰')[i % 2]) for i, n in enumerate(PICK if not FULL else PICK + [n for n in HS if n not in PICK and not n.startswith('예전 odd')])] + [('방을 가리키는 집', 'PC')]
if os.environ.get('HOUSE'): PLAN = [(os.environ['HOUSE'].replace('_', ' '), os.environ.get('SIZE', 'PC'))]  # 빈칸 대신 _ 를 써도 됨
EDSKIP = ('취소', '완료', '저장된 것 지우기', '같이 보기', '3D로 보기', '크게 보기', '되돌리기', '다시 하기', '백업', '자료', 'AI')
D = "JSON.stringify(ed.d)"
SAVED = []  # (이름, 저장된 설정) → 끝에 한꺼번에 형식 검사

def run(pw, hn, sn):
    c0 = HS[hn]; w, h_, touch = SZ[sn]; N = f'[{hn} / {sn}] '; t0 = time.time()
    b, p = page(pw, w, h_, touch); p.set_default_timeout(30000); p.evaluate("S=>Object.assign(H.states,S)", states_of(c0))
    asked = []; yes = [True]; p.on('dialog', lambda d: (asked.append(d.message[:50]), d.accept() if yes[0] else d.dismiss()))
    # 형식 검사를 한 번 지난 것이 이 집의 처음 모습 (예전 집은 열 때 지금 형식으로 읽힘)
    c = norm_node([c0])[0]['c']
    if not c or not c.get('rooms'): ok(N + '집이 형식 검사를 지남', False, 'rooms 없음'); b.close(); return
    c['type'] = TYPE
    def start():
        p.evaluate("c=>{out.length=0;ed.setConfig({type:'x',rooms:[]});ed.setConfig(structuredClone(c))}", c); h = Hand(p, touch, dialogs=False, esc=False)
        o = h.wait('집 고치기') and h.find('집 고치기') and h.wait('완료'); return h, o
    seen = lambda key: any(key in e['key'] for e in p.evaluate(SEEJS))
    def closed(): p.wait_for_function("!ed.dg?.open", timeout=15000); settle(p)
    # 1. 열고 바로 완료 / 열고 취소
    h, o = start(); ok(N + '편집 화면이 열림', o, h.log[-3:])
    if not o: b.close(); return
    d0 = p.evaluate(D); h.find('button||완료'); closed(); n1 = p.evaluate('out.length')
    h, o = start(); h.find('button||취소'); closed(); n2 = p.evaluate('out.length')
    ok(N + '고친 것 없이 완료하거나 취소하면 저장하지 않음', n1 == 0 and n2 == 0, (n1, n2, asked[-2:]))
    # 2. 고치며 되돌리기·다시 하기
    h, o = start(); d0 = p.evaluate(D); trail = [d0]; V = {'다시 하기가 남음': [], '헛 되돌리기': []}; steps = 0
    TABS = ('button||방#', 'button||문·창문', 'button||가구', 'button||기기')
    for t in TABS:
        h.find(t)
        for _ in range(9 if not FULL else 14):
            if not h.step(EDSKIP + TABS + ('button||화면',)): break
            steps += 1; d = p.evaluate(D)
            if d != trail[-1]:
                trail.append(d)
                if seen('|다시 하기|'): V['다시 하기가 남음'].append(h.log[-1])
    d1 = trail[-1]; un = 0
    while seen('|되돌리기|') and un < 200:
        a = p.evaluate(D); h.find('|되돌리기|'); un += 1
        if p.evaluate(D) == a: V['헛 되돌리기'].append(un)
    du = p.evaluate(D); re_ = 0
    while seen('|다시 하기|') and re_ < 200: h.find('|다시 하기|'); re_ += 1
    dr = p.evaluate(D)
    ok(N + f'고친 뒤에는 다시 하기가 비어 있음 (누른 것 {steps}개, 집이 바뀐 것 {len(trail) - 1}번)', not V['다시 하기가 남음'], V['다시 하기가 남음'][:3])
    ok(N + f'되돌리기는 한 번에 한 걸음씩 실제로 집을 바꿈 ({un}번)', not V['헛 되돌리기'] and un >= len(trail) - 1, (V['헛 되돌리기'][:5], un, len(trail) - 1))  # 글자를 한 자씩 넣으면 걸음이 더 많을 수 있음
    ok(N + '끝까지 되돌리면 처음 집과 똑같음', du == d0, [k for k in json.loads(d0) if json.loads(d0).get(k) != json.loads(du).get(k)])
    ok(N + f'끝까지 다시 하면 고친 집과 똑같음 ({re_}번)', dr == d1 and re_ == un, (re_, un, [k for k in json.loads(d1) if json.loads(d1).get(k) != json.loads(dr).get(k)]))
    # 3. 완료: 한 번만 저장, 저장된 것이 온전함
    yes[0] = True; h.find('button||완료'); closed(); n3 = p.evaluate('out.length')
    if d1 != d0:
        ok(N + '고치고 완료하면 꼭 한 번 저장함', n3 == 1, (n3, asked[-2:]))
        if n3: s3 = p.evaluate('out.at(-1)'); SAVED.append((N + '고친 뒤', s3)); dg = dangling(s3); ok(N + '고친 뒤 저장된 집에 없는 방을 가리키는 것이 없음', not dg, dg[:4])
    else: ok(N + '아무것도 안 바뀌었으면 완료가 저장하지 않음', n3 == 0, n3)
    # 4. 방 하나 지우기 (방이 둘 이상인 집)
    if len(c['rooms']) >= 2:
        for i in (0, 1):
            h, o = start(); h.find('button||방#'); rid = c['rooms'][i]['id']; nm = re.split(r'[\d.:°%]', c['rooms'][i]['name'])[0].strip()[:12]; gone = False
            for _ in range(len(c['rooms'][i]['rects']) + 1):  # 네모가 여럿인 방은 네모를 하나씩 지움. 방은 옆 칸의 방 목록에서 고름(도면에서는 가구에 가려 있을 수 있음)
                if not (h.find('button|button|' + nm) or h.find(f'도면|room|{i}')): break
                if not (h.wait('지우기|d|', 5000) and h.find('지우기|d|')): break
                settle(p); gone = rid not in [r['id'] for r in json.loads(p.evaluate(D))['rooms']]
                if gone: break
            if not gone: ok(N + f'{i + 1}번째 방을 화면에서 지울 수 있음', False, (h.log[-4:], asked[-2:])); h.find('button||취소'); closed(); continue
            h.find('button||완료'); closed(); n4 = p.evaluate('out.length'); s = p.evaluate('out.at(-1)') if n4 else None
            if not s: ok(N + f'{i + 1}번째 방을 지우고 완료하면 저장됨', False, (n4, asked[-2:])); continue
            SAVED.append((N + f'{i + 1}번째 방을 지운 뒤', s)); dg = dangling(s); I0 = c.get('info') or {}; I1 = s.get('info') or {}
            ok(N + f'{i + 1}번째 방을 지우면 그 방을 가리키던 것이 하나도 남지 않음 (기기, 가구의 방 표시, 공기 센서, 함께 켤 것, 문 알림)', not dg and all(rid not in (I1.get(k) or {}) for k in ('air', 'with')), dg[:5])
            keepR = [r for r in c['rooms'] if r['id'] != rid]; keepD = [v['e'] for v in c.get('devices', []) if v['r'] != rid]
            lost = [r['id'] for r in keepR if r['id'] not in [x['id'] for x in s['rooms']]] + [e for e in keepD if e not in [v['e'] for v in s.get('devices', [])]]
            lost += ['info.%s.%s' % (k, r) for k in ('air', 'with') for r in (I0.get(k) or {}) if r != rid and r not in (I1.get(k) or {})] + [k for k in ('idle', 'alert', 'tab') if k in I0 and k not in I1] + [k for k in ('weather', 'face', 'floor', 'height') if c.get(k) != s.get(k)]
            lost += ['문 알림 %s' % q['e'] for q in ((I0.get('alert') or {}).get('doors') or []) if q['e'] not in [x.get('e') for x in ((I1.get('alert') or {}).get('doors') or [])]]
            ok(N + f'{i + 1}번째 방을 지워도 다른 방·기기·센서·알림·집 설정은 그대로 ({len(keepR)}개 방, {len(keepD)}개 기기)', not lost, lost[:6])
    pe = page_errors(); ok(N + f'고치는 동안 화면 오류가 없음 ({round(time.time() - t0)}초)', not pe, pe[:2])
    if SHOW: print('   누른 것', h.log, asked)
    b.close()

with sync_playwright() as pw:
    for hn, sn in PLAN:
        try: run(pw, hn, sn)
        except Exception as e: ok(f'[{hn} / {sn}] 끝까지 돎', False, str(e)[:600])
        del ERR[:]
R = norm_node([s for _, s in SAVED]) if SAVED else []
er = [(n, r['er'][:2]) for (n, s), r in zip(SAVED, R) if r['er'] or not r['c']]
ch = [(n, [k for k in set(s) | set(r['c']) if k != 'type' and json.dumps(s.get(k), sort_keys=True) != json.dumps(r['c'].get(k), sort_keys=True)][:4]) for (n, s), r in zip(SAVED, R) if r['c'] and {k: v for k, v in s.items() if k != 'type'} != {k: v for k, v in r['c'].items() if k != 'type'}]
ok(f'저장된 설정 {len(SAVED)}개가 모두 형식 검사를 오류 없이 지남', SAVED and not er, er[:3])
ok('저장된 설정은 형식 검사를 다시 지나도 한 글자도 안 바뀜 (편집 화면이 형식 밖의 값을 저장하지 않음)', not ch, ch[:4])
print('실패', bad); sys.exit(bool(bad))
