"""불변식: 형식 검사(src/schema.js)를 지난 설정은 어떤 입력에서 나왔든 안전하고, 다시 검사해도 그대로다 (브라우저 없음, 10초 안)

   약속의 출처: src/schema.js 머리말("여기 적힌 것만 통과합니다"), docs/privacy.md("AI나 다른 사람이 준 설정은 적용하기 전에 검사"),
   AI-GUIDE.md(GLB는 /local/파일.glb), docs/ai.md(도어락·차고문·대문)
   구현을 베끼지 않으려고, 값의 허용 범위 표를 따로 두지 않고 '어떤 입력에도 성립해야 하는 성질'만 확인한다.

   쓰는 법: python3 tests/inv_schema.py        SEED=7 N=3000 으로 씨앗과 횟수를 바꿈. 실패하면 씨앗과 줄인 입력을 보여 줌"""
import json, os, sys, random, subprocess, glob, copy, re, math
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; ROOT = os.path.dirname(HERE[:-1]) + '/'
SEED = int(os.environ.get('SEED', '1')); N = int(os.environ.get('N', '1500'))
bad = []
def ok(n, c, x=''):
    print(('통과 ' if c else '실패 ') + n, '' if c else str(x)[:900 if 'SHOW' not in os.environ else 9000]); c or bad.append(n)

# schema.js를 node로 불러 입력마다 [한 번 검사, 그 결과를 다시 검사, 입력이 바뀌었는지, 오류]를 돌려주는 작은 프로그램
RUNNER = r"""
import fs from 'node:fs'; import vm from 'node:vm';
vm.runInThisContext(fs.readFileSync(process.argv.at(-1), 'utf8') + ';globalThis.SC=SC');
const J = (o) => JSON.stringify(o), In = JSON.parse(fs.readFileSync(0, 'utf8')), out = [];
for (const x of In.cfg) { const b = J(x); try { const a = SC.norm(x), a2 = a.c ? SC.norm(JSON.parse(J(a.c))) : null; out.push({ a, a2, same: J(x) === b, pol: ({}).polluted }); } catch (e) { out.push({ err: String(e.stack || e).slice(0, 300) }); } }
const risky = In.risky.map(([e, s]) => { try { return !!SC.risky(e, s); } catch (e2) { return 'err ' + e2; } });
process.stdout.write(J({ out, risky }));
"""
def norm_all(cfgs, risky=()):
    r = subprocess.run(['node', '--input-type=module', '-e', RUNNER, ROOT + 'src/schema.js'], input=json.dumps({'cfg': cfgs, 'risky': list(risky)}), capture_output=True, text=True, timeout=120)
    if r.returncode: print(r.stderr[:2000]); sys.exit('node 실행 실패')
    return json.loads(r.stdout)

# ── 입력 만들기: 진짜 집(fixtures)의 아무 자리에 나쁜 값을 넣음 ──
BASES = [json.load(open(f)) for f in sorted(glob.glob(HERE + 'fixtures/*.json') + glob.glob(HERE + 'fixtures/old/*.json'))]
NAMES = [os.path.basename(f) for f in sorted(glob.glob(HERE + 'fixtures/*.json') + glob.glob(HERE + 'fixtures/old/*.json'))]
BASES = [b[0] if isinstance(b, list) else b for b in BASES]
TAG = '"><img src=x onerror=window.pwn=1>'
NASTY = [None, True, False, 0, -1, 1e308, -1e308, 1e-9, 99999, '', ' ', 'x', TAG, '__proto__', 'constructor', 'toString', 'a\u0000b', 'a\nb\r\tc', '\u202e뒤집힘', 'https://evil.example/a.glb', '//evil.example/a.glb', '/local/../api/x.glb', '/local/%2e%2e/x.glb', '/local/a\\b.glb', 'javascript:alert(1)', 'light.x"><b>', 'light.living; DROP', 'LIGHT.LIVING', 'light.', '.x', 'x' * 5000, [], {}, [[]], [None], [1, 2], [0, 0, 0, 0], [3, 3, 1, 1], [0, 0, 'a', 1], {'__proto__': {'polluted': 1}}, {'constructor': {'prototype': {'polluted': 1}}}, 'NaN', 'Infinity', '1e999', '#12g', 'red;background:url(//evil.example)', {'e': TAG}, ['a'] * 5000]
def paths(o, p=()):
    yield p
    if isinstance(o, dict):
        for k in o: yield from paths(o[k], p + (k,))
    elif isinstance(o, list):
        for i in range(min(len(o), 6)): yield from paths(o[i], p + (i,))
def put(o, p, v):
    for k in p[:-1]: o = o[k]
    o[p[-1]] = v
def mutate(R):
    c = copy.deepcopy(R.choice(BASES)); P = [p for p in paths(c) if p]; log = []
    for _ in range(R.choice([1, 1, 2, 3, 6])):
        p = R.choice(P); how = R.random()
        try:
            if how < .7: v = R.choice(NASTY); put(c, p, copy.deepcopy(v)); log.append((p, v if len(json.dumps(v)) < 60 else '(긴 값)'))
            elif how < .85:  # 모르는 속성을 끼움
                q = p[:-1]; o = c
                for k in q: o = o[k]
                if isinstance(o, dict): k = R.choice(['zz', '__proto__', 'constructor', 'onclick', 'innerHTML', 'style']); o[k] = copy.deepcopy(R.choice(NASTY)); log.append((q + (k,), '새 속성'))
            else:  # 같은 것을 여러 번 (id 겹침, 기기 겹침)
                q = p[:-1]; o = c
                for k in q: o = o[k]
                if isinstance(o, list) and o: o.extend(copy.deepcopy(o[:3]) * R.choice([1, 3])); log.append((q, '되풀이'))
        except (KeyError, IndexError, TypeError): pass
    return c, log
R = random.Random(SEED); CASES = [(copy.deepcopy(b), [('원본', i)]) for i, b in enumerate(BASES)] + [mutate(R) for _ in range(N)]
CASES += [(v, [('통째로', v if len(json.dumps(v)) < 60 else '(긴 값)')]) for v in NASTY] + [({'rooms': v}, [('rooms', '통째로')]) for v in NASTY]
RISKY = [('lock.a', {'state': 'locked', 'attributes': {}}), ('lock.a', None), ('cover.a', {'state': 'closed', 'attributes': {'device_class': 'garage'}}), ('cover.a', {'state': 'closed', 'attributes': {'device_class': 'gate'}}), ('cover.a', {'state': 'closed', 'attributes': {'device_class': 'door'}}),
         ('cover.a', {'state': 'closed', 'attributes': {'device_class': 'curtain'}}), ('cover.a', {'state': 'closed', 'attributes': {}}), ('cover.a', None), ('light.lock', {'state': 'on', 'attributes': {}}), ('switch.a', {'state': 'on', 'attributes': {'device_class': 'garage'}})]
res = norm_all([c for c, _ in CASES], RISKY)

# ── 성질 ──
ENT = re.compile(r'^[a-z_]+\.[a-z0-9_]+$'); CTRL = re.compile(r'[\x00-\x1f\x7f\u2028\u2029\u202a-\u202e\u2066-\u2069]')
def walk(o, p=''):
    yield p, o
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, p + '/' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from walk(v, f'{p}/{i}')
def check(c):
    """검사를 통과한 설정 하나가 지켜야 하는 것. 어긴 것의 목록"""
    L = []
    for p, v in walk(c):
        if isinstance(v, float) and not math.isfinite(v): L.append(f'수가 아님 {p}')
        if isinstance(v, str):
            if CTRL.search(v): L.append(f'제어 문자가 남음 {p}')
            if len(v) > 400: L.append(f'글자가 너무 김({len(v)}) {p}')
        if isinstance(v, dict):
            for k in v:
                if k in ('__proto__', 'constructor', 'prototype'): L.append(f'위험한 속성 이름 {p}/{k}')
        if isinstance(v, list) and len(v) > 3000: L.append(f'목록이 너무 김({len(v)}) {p}')
    ids = [r.get('id') for r in c.get('rooms', [])]
    if len(set(ids)) != len(ids) or not all(isinstance(i, str) and i for i in ids): L.append(f'방 id가 겹치거나 비었음 {ids[:6]}')
    for i, r in enumerate(c.get('rooms', [])):
        for q in r.get('rects', []):
            if not (len(q) >= 4 and all(isinstance(x, (int, float)) for x in q[:4]) and q[2] > q[0] and q[3] > q[1]): L.append(f'방 네모가 뒤집혔거나 크기가 없음 rooms/{i} {q[:4]}')
    for k in ('walls', 'windows'):
        for i, q in enumerate(c.get(k, [])):
            if not (len(q) >= 4 and q[2] > q[0] and q[3] > q[1]): L.append(f'{k}/{i} 네모가 뒤집혔거나 크기가 없음 {q[:4]}')
    for i, v in enumerate(c.get('devices', [])):
        if not ENT.match(str(v.get('e'))): L.append(f'기기의 엔티티가 틀림 devices/{i} {str(v.get("e"))[:40]}')
        if v.get('r') not in ids: L.append(f'기기의 방이 없음 devices/{i} r={v.get("r")}')
    for i, f in enumerate(c.get('furniture', [])):
        if 'room' in f and f['room'] not in ids: L.append(f'가구의 방이 없음 furniture/{i} room={f["room"]}')
        for k in ('url', 'img'):
            u = f.get(k)
            if u is not None and not (isinstance(u, str) and re.match(r'^/(local|api/image/serve)/', u) and '..' not in u.split('?')[0].split('/') and '%' not in u and '\\' not in u): L.append(f'가구의 주소가 내 HA 밖이거나 위로 올라감 furniture/{i}.{k}={str(u)[:50]}')
        if not all(isinstance(f.get(k), (int, float)) for k in ('x', 'z')): L.append(f'가구의 자리가 없음 furniture/{i}')
    # 엔티티를 적는 자리에 든 값은 모두 엔티티 모양 (창문 센서, 가구 센서, 방 센서, 날씨)
    slots = [('weather', c.get('weather'))] + [(f'rooms/{i}/{k}', r.get(k)) for i, r in enumerate(c.get('rooms', [])) for k in ('temp', 'presence')]
    slots += [(f'windows/{i}/7/e', w[7].get('e')) for i, w in enumerate(c.get('windows', [])) if len(w) > 7 and isinstance(w[7], dict)]
    for i, f in enumerate(c.get('furniture', [])): slots += [(f'furniture/{i}/e', x) for x in (f['e'].values() if isinstance(f.get('e'), dict) else [f.get('e')])]
    for p, v in slots:
        if v is not None and not (isinstance(v, str) and ENT.match(v)): L.append(f'엔티티 자리에 엔티티가 아닌 값 {p}={str(v)[:40]}')
    return L
def silent(a, b, p=''):
    """넣은 값 a와 나온 값 b가 다른 곳. 뜻이 같은 것은 다르다고 하지 않음: null은 안 쓴 것, 따옴표로 쓴 숫자는 숫자, 1은 켜짐, 빈칸 정리"""
    if a is None: return []
    if isinstance(a, bool) or isinstance(b, bool): return [] if a == b else [p]
    if isinstance(b, (int, float)):
        try: return [] if not isinstance(a, (dict, list)) and float(a) == b else [p]
        except ValueError: return [p]
    if isinstance(a, dict) and isinstance(b, dict): return [x for k, v in a.items() if not (k == 'co' and 'co2' in b) and not (p == '' and re.match(r'^(view_layout|grid_options|layout_options|visibility)$', k)) for x in silent(v, b.get(k), f'{p}/{k}')]
    if isinstance(a, list) and isinstance(b, list): return [f'{p} {len(a)}개→{len(b)}개'] if len([x for x in a if x is not None]) > len([x for x in b if x is not None]) else [x for i, v in enumerate([x for x in a if x is not None] if len(a) > len(b) else a) for x in silent(v, b[i], f'{p}/{i}')]
    if isinstance(b, str) and isinstance(a, (str, int, float)): z = lambda t: re.sub(r'[\s\x00-\x1f\x7f-\x9f\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff]+', ' ', str(t)).strip(); return [] if z(a) == z(b) or (not isinstance(a, str) and float(a) == float(b)) else [p]
    return [p]
F = {'말없이 바뀜': [], '던짐': [], '원본 바뀜': [], '오염': [], '성질': [], '멱등': [], '두 번째에 불평': []}
nc = 0
for (c, log), r in zip(CASES, res['out']):
    if 'err' in r: F['던짐'].append((log[-3:], r['err'])); continue
    if not r['same']: F['원본 바뀜'].append(log[-3:])
    if r.get('pol') is not None: F['오염'].append(log[-3:])
    a = r['a']
    if a['c'] is None: continue
    nc += 1; L = check(a['c'])
    if L: F['성질'].append((L[:3], log[-4:]))
    if not a['er'] and not a['wa']:
        q = silent(c, a['c'])
        if q: F['말없이 바뀜'].append((q[:3], log[-3:]))
    a2 = r['a2']
    if a2['c'] != a['c']: F['멱등'].append((log[-4:], [p for (p, v), (p2, v2) in zip(walk(a['c']), walk(a2['c'])) if p != p2 or (not isinstance(v, (dict, list)) and v != v2)][:2]))
    elif a['c'].get('rooms') and (a2['er'] or a2['wa']) and not a['er']: F['두 번째에 불평'].append((log[-3:], (a2['er'] + a2['wa'])[:2]))
print(f'입력 {len(CASES)}개 (씨앗 {SEED}), 그 가운데 설정으로 받아들여진 것 {nc}개')
ok('충분히 많은 입력이 실제로 검사를 지나감 (시험이 헛돌지 않음)', nc > len(CASES) * .5, nc)
ok('어떤 입력에도 검사가 죽지 않음', not F['던짐'], F['던짐'][:2])
ok('검사는 받은 설정을 건드리지 않음', not F['원본 바뀜'], F['원본 바뀜'][:2])
ok('__proto__가 든 입력이 다른 객체를 오염시키지 않음', not F['오염'], F['오염'][:2])
ok('통과한 설정에는 깨진 수·제어 문자·바깥 주소·없는 방 참조·겹친 id·뒤집힌 네모가 없음', not F['성질'], F['성질'][:3])
ok('형식 검사가 무엇이든 바꾸거나 뺐으면 반드시 말함', not F['말없이 바뀜'], F['말없이 바뀜'][:int(os.environ.get('SHOW', '4'))])
ok('통과한 설정을 다시 검사해도 한 글자도 안 바뀜 (멱등)', not F['멱등'], F['멱등'][:3])
ok('깨끗이 통과한 설정을 다시 검사하면 불평이 없음', not F['두 번째에 불평'], F['두 번째에 불평'][:3])
# 원본 집(지금과 예전 버전이 만든 것)은 오류 없이 통과하고 방·기기·가구 수가 그대로
lost = []
for i, b in enumerate(BASES):
    if NAMES[i].startswith('odd'): continue  # 일부러 어긋나게 만든 집
    a = res['out'][i]['a']
    if a['er'] or any(len(a['c'].get(k, [])) != len(b.get(k, [])) for k in ('rooms', 'devices', 'furniture', 'windows', 'walls')): lost.append((i, a['er'][:2], {k: (len(b.get(k, [])), len(a['c'].get(k, []))) for k in ('rooms', 'devices', 'furniture', 'windows', 'walls')}))
ok(f'지금과 예전 버전이 만든 집 {len(BASES)}개는 오류 없이 통과하고 하나도 빠지지 않음', not lost, lost[:3])
# 위험한 기기: 도어락과 차고문·대문·문 커버 (docs/privacy.md, docs/ai.md). 커튼·조명은 아님
ok('위험한 기기: 도어락은 상태를 몰라도, 커버는 차고문·대문·문일 때만', res['risky'] == [True, True, True, True, True, False, False, False, False, False], res['risky'])
# 붙여 넣은 설정이 아무리 길어도 목록은 한도에서 끊고, 끊었다고 말함 (브라우저가 멈추지 않게)
BIG = "const v=(await import('node:vm')).default,f=(await import('node:fs')).default;v.runInThisContext(f.readFileSync(process.argv.at(-1),'utf8')+';globalThis.SC=SC');const n=9000,R=(m,g)=>Array.from({length:m},(_,i)=>g(i));const c={type:'custom:home-dashboard-3d',rooms:R(n,(i)=>({id:'r'+i,name:'a'+i,rects:R(i?1:n,()=>[0,0,4,4])})),devices:R(n,(i)=>({e:'light.a'+i,r:'r0',n:'x'+i,p:[1,1]})),furniture:R(n,()=>({k:'sofa',x:1,z:1})),windows:R(n,()=>[1,0,2,0.2,0.9]),walls:R(n,()=>[0,0,1,0.1])};const r=SC.norm(c);console.log(JSON.stringify([['rooms','devices','furniture','windows','walls'].map(k=>r.c?.[k]?.length??0),r.c?.rooms?.[0]?.rects.length,[...r.er,...r.wa].filter(x=>/넘어/.test(x)).length]))"
q = subprocess.run(['node', '--input-type=module', '-e', BIG, ROOT + 'src/schema.js'], capture_output=True, text=True, timeout=120); z = json.loads(q.stdout) if q.returncode == 0 else [[9999], 9999, 0, q.stderr[-300:]]
ok('9000개짜리 목록은 모두 한도에서 끊고 알려 줌', all(0 < k <= 3000 for k in z[0]) and 0 < z[1] <= 3000 and z[2] >= 3, z)
print('실패', bad); sys.exit(bool(bad))
