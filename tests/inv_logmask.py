"""불변식: HA 로그에 쓰기 전에 가리는 것(engine.js의 PRV)을 지나면, 설정이 어떻게 틀렸든 방·기기·가구 이름, 엔티티, /local 주소, 자리가 남지 않는다 (브라우저 없음, 10초 안)

   약속의 출처: docs/privacy.md("오류와 느려진 까닭은 내 HA의 로그"), engine.js의 PRV 머리말("로그는 남에게 붙여 넣기 쉬우므로 방·기기 이름, 기기 id, 집 안의 자리를 가림")
   하는 법: 진짜 집(fixtures)의 모든 글자 값을 표식이 든 값으로 바꾸고 아무 자리나 망가뜨려 형식 검사(src/schema.js)가 내는 말을 모은 뒤,
   카드가 로그에 쓰는 모양('설정: ' + 앞의 다섯 개)으로 만들어 PRV에 넣고 표식을 찾는다. 카드가 직접 만드는 다른 로그 문장도 같은 식으로 본다.
   inv_privacy.py는 브라우저에서 실제로 나가는 로그를 보지만 틀린 설정은 몇 가지뿐이다. 이 시험은 틀릴 수 있는 모양을 수천 가지 넣는다.

   쓰는 법: python3 tests/inv_logmask.py     SEED=7 N=3000"""
import json, os, sys, random, subprocess, glob, copy, re
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; ROOT = os.path.dirname(HERE[:-1]) + '/'
SEED = int(os.environ.get('SEED', '1')); N = int(os.environ.get('N', '2000'))
bad = []
def ok(n, c, x=''):
    print(('통과 ' if c else '실패 ') + n, '' if c else str(x)[:1200]); c or bad.append(n)
eng = open(ROOT + 'src/engine.js').read(); m = re.search(r'const PRV = \(m, S\) => .*?;(?= const |\n)', eng)
if not m: print('실패 engine.js에서 PRV를 찾지 못함 (로그를 가리는 곳이 없어졌거나 이름이 바뀜)'); sys.exit(1)
RUN = r"""
import fs from 'node:fs'; import vm from 'node:vm';
vm.runInThisContext(fs.readFileSync(process.argv.at(-1), 'utf8') + ';globalThis.SC=SC');
const In = JSON.parse(fs.readFileSync(0, 'utf8')); vm.runInThisContext(In.prv + ';globalThis.PRV=PRV');
const out = In.cfg.map((x) => { try { const a = SC.norm(x), L = [...a.er, ...a.wa]; return L.length ? [PRV('설정: ' + L.slice(0, 5).join(' / ') + (L.length > 5 ? ` 외 ${L.length - 5}건` : '')).slice(0, 400), L.map((q) => PRV(q))] : null; } catch (e) { return [PRV('설정: ' + e.message), []]; } });
process.stdout.write(JSON.stringify({ out, lines: In.lines.map((q) => PRV(q)) }));
"""
# 표식: 글자마다 다른 종류. 이름에는 따옴표·괄호·빈칸처럼 가리는 규칙을 헷갈리게 할 글자도 섞음
NAMES = ['QZNAMEQZ', 'QZNAMEQZ 방', '방 QZNAMEQZ', 'QZ"NAMEQZ', 'QZNAMEQZ (x 1, z 2)', "QZNAMEQZ's", 'QZNAMEQZ/거실', '기기 QZNAMEQZ', 'QZNAMEQZ\\', 'QZNAMEQZ" "x']
ENTS = ['light.qzentqz', 'sensor.qzentqz_temp_2', 'binary_sensor.qzentqz', 'LIGHT.QZENTQZ', 'light.qzentqz bad', 'qzentqz', 'light..qzentqz', 'x.qzentqz', 'light.qzentqz.jpg']
URLS = ['/local/qzfileqz.glb', '/local/qzfileqz', '/local/sub/qzfileqz.png', 'https://evil.example/qzfileqz.glb', '/api/image/serve/qzfileqz/512x512', 'local/qzfileqz.glb', '/LOCAL/qzfileqz.glb']
MARKS = ('QZNAMEQZ', 'NAMEQZ', 'qzentqz', 'QZENTQZ', 'qzfileqz')
BASES = [json.load(open(f)) for f in sorted(glob.glob(HERE + 'fixtures/*.json') + glob.glob(HERE + 'fixtures/old/*.json'))]; BASES = [b[0] if isinstance(b, list) else b for b in BASES]
def paths(o, p=()):
    yield p, o
    if isinstance(o, dict):
        for k in o: yield from paths(o[k], p + (k,))
    elif isinstance(o, list):
        for i in range(min(len(o), 8)): yield from paths(o[i], p + (i,))
def put(o, p, v):
    for k in p[:-1]: o = o[k]
    o[p[-1]] = v
def make(R):
    c = copy.deepcopy(R.choice(BASES)); P = list(paths(c))
    for p, v in P:  # 글자 값은 모두 표식으로: 엔티티처럼 생긴 것은 엔티티 표식, 주소는 주소 표식, 나머지는 이름 표식
        if p and isinstance(v, str) and p[-1] not in ('k', 'type', 'id', 'r', 'room'):
            put(c, p, R.choice(ENTS) if re.match(r'^[a-z_]+\.[a-z0-9_]+$', v) else R.choice(URLS) if v.startswith('/') else R.choice(NAMES) if not v.startswith(('#', 'mdi:')) else v)
    P = [p for p, _ in paths(c) if p]
    for _ in range(R.choice([1, 2, 3, 6])):  # 그리고 아무 자리나 망가뜨림: 틀린 값, 모르는 속성(이름이 표식), 없는 방, 표식이 든 방 id
        p = R.choice(P); how = R.random()
        try:
            if how < .35: put(c, p, R.choice([None, -1, 'x', [], {}, 99999, R.choice(NAMES), R.choice(ENTS), R.choice(URLS)]))
            elif how < .6:
                o = c
                for k in p[:-1]: o = o[k]
                if isinstance(o, dict): o[R.choice(NAMES + ENTS)] = R.choice(NAMES)
            elif how < .8 and c.get('devices'): R.choice(c['devices'])['r'] = R.choice(NAMES + ['none'])
            elif c.get('rooms'): R.choice(c['rooms'])['id'] = R.choice(NAMES + ENTS)
        except (KeyError, IndexError, TypeError): pass
    return c
R = random.Random(SEED); CASES = [make(R) for _ in range(N)]
# 카드가 직접 만드는 로그 문장의 모양 (engine.js의 bad/log를 부르는 곳). 이름·주소·자리가 든 채로 PRV에 들어감
LINES = [f'팝업 {e}: boom' for e in ENTS[:3]] + [f'3D 파일 {u}: 파일이 없습니다' for u in URLS[:3]] + [f'벽 사진: {u} 을 불러오지 못함' for u in URLS[:3]] + ['가구 sofa (x 2.5, z -3.25): boom', '가구 glb (x 12, z 3): boom', "되돌려보기: Cannot read properties of undefined (reading 'light.qzentqz')", '기록: Entity sensor.qzentqz_temp_2 not found', '설정: 기기 light.qzentqz의 방 "QZNAMEQZ"이 없습니다']
r = subprocess.run(['node', '--input-type=module', '-e', RUN, ROOT + 'src/schema.js'], input=json.dumps({'cfg': CASES, 'prv': m[0], 'lines': LINES}), capture_output=True, text=True, timeout=180)
if r.returncode: print(r.stderr[:2000]); sys.exit('node 실행 실패')
res = json.loads(r.stdout); said = [x for x in res['out'] if x]
leak = {}; n_msg = 0
for line, each in said:
    for q in [line] + each:
        n_msg += 1
        q = re.sub(r'의 \w{1,20}은\(는\) 쓰지 않는 속성이라', '의 <속성>은(는) 쓰지 않는 속성이라', q)  # 속성 이름은 일부러 남김: 무엇을 잘못 적었는지 보여야 고칠 수 있음 (이름이나 엔티티를 속성 자리에 적은 경우만 남음)
        for k in MARKS:
            if k in q: leak.setdefault(re.sub(r'\d+', '#', re.sub(r'(QZ\S*NAMEQZ\S*|\S*qzentqz\S*|\S*QZENTQZ\S*|\S*qzfileqz\S*)', '<표식>', q))[:110], q[:200])
ok(f'충분히 많은 틀린 설정이 실제로 말을 냄 (설정 {N}개 가운데 {len(said)}개, 문장 {n_msg}개)', len(said) > N * .5, len(said))
ok('틀린 설정을 알리는 로그에 이름·엔티티·주소 표식이 하나도 남지 않음', not leak, (len(leak), list(leak.values())[:6]))
l2 = [q for q in res['lines'] if any(k in q for k in MARKS) or re.search(r'\(x -?[\d.]+, z -?[\d.]+\)', q)]
ok(f'카드가 직접 만드는 로그 문장 {len(LINES)}가지에도 남지 않음 (못 읽은 파일, 팝업·가구 오류, HA가 돌려준 오류 글)', not l2, l2[:6])
keep = [q for q in res['lines'] if '파일이 없습니다' in q or '불러오지 못함' in q or 'boom' in q]
ok('가려도 무슨 일인지는 남음 (무엇이 틀렸는지 읽을 수 있음)', len(keep) >= 9 and all(len(q) > 8 for q in res['lines']), res['lines'][:4])
print('실패', bad); sys.exit(bool(bad))
