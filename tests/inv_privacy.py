"""불변식: 카드는 밖으로 아무것도 보내지 않고, 내 HA에도 필요한 것만 보낸다 (브라우저, PC와 폰, 4~6분)

   약속의 출처: docs/privacy.md("만든 사람이나 다른 서버로 아무것도 보내지 않습니다", 무엇이 어디에 남는지의 표, "이 기기에 저장된 것 지우기"),
   docs/troubleshooting.md(HA 로그에 남는 것), docs/ai.md(AI 자료에는 기기와 방 이름이 들어 있음, 설정 오류는 로그에 한 줄), AGENTS.md("카드는 밖으로 아무것도 보내지 않습니다")

   하는 법: 방·기기·가구 이름, 엔티티, 사람, 집 좌표와 이름, 폰, 사용자 ID에 종류마다 다른 표식을 넣은 집과 HA를 만들고,
   카드가 처음 뜰 때부터 모든 탭·창·길게 누르기·고장 상황·편집·AI 자료·저장·지우기까지 '보이는 것을 차례로 다 눌러 보며'
   밖으로 나갈 수 있는 모든 길(네트워크, HA 서비스·메시지·API, 화면 밖으로 나가는 이벤트, 콘솔, 클립보드, 내려받는 파일, 브라우저 저장소)을 적는다.
   그런 다음 적힌 것 전부에서 표식을 찾는다. 어느 단추를 눌렀는지는 구현을 따라 고르지 않는다(화면에 보이는 순서대로 전부).

   쓰는 법: python3 tests/inv_privacy.py     SIZES=PC 로 한 화면만, SHOW=1 로 누른 것과 나간 것을 모두 보여 줌. 끝에 '나가는 것 목록'을 찍음"""
import sys, time, re
from invlib import *
import et
bad = []
def ok(n, c, x=''):
    print(('통과 ' if c else '실패 ') + n, '' if c else str(x)[:1200]); c or bad.append(n)
SHOW = os.environ.get('SHOW'); WANT = os.environ.get('SIZES', 'PC,폰').split(',')
C = house_secret(); S, HX = ha_secret(C); DEV = {v['e'] for v in C['devices']}
# 카드가 알아도 되는 엔티티: 설정에 적힌 것 전부
KNOWN = set(re.findall(r'[a-z_]+\.%s_\w+' % MARK['엔티티'], json.dumps(C)))
# 어디에도 나가면 안 되는 것 (카드가 일하는 데 필요 없음). 사람·좌표·주소·사용자·카드에 없는 기기
NEVER = ['사람 이름', '사람 엔티티', '위도', '경도', '집 이름(주소)', '사용자 ID']
PHONE = ['폰 이름', '폰 기기 ID']
ADDABLE = {k for k in S if MARK['카드에 없는 기기'] in k}  # 편집 화면에서 사용자가 새로 놓을 수 있는 HA의 기기
INIT = "([S,HX,c])=>{for(const k in H.states)delete H.states[k];Object.assign(H.states,S);Object.assign(H,HX);wrapH({views:[{type:'panel',cards:[c]}]})}"
# 고장 난 HA: 기기 상태가 반쯤 비었거나 틀린 모양으로 옴 (통합이 죽었을 때 실제로 오는 모양)
BREAK = """()=>{let i=0;for(const k in H.states){const s=H.states[k];if(!/qzentqz/.test(k))continue;const m=i++%5;H.states[k]=m===0?{...s,state:'unavailable',attributes:{friendly_name:s.attributes.friendly_name}}:m===1?{...s,state:'unknown',attributes:{}}:m===2?{...s,attributes:{...s.attributes,hvac_modes:null,brightness:'x',current_position:'x',supported_color_modes:null,min_temp:null,max_temp:null}}:m===3?{entity_id:k,state:'on',attributes:{}}:s}card.hass={...H}}"""
STORE = """async()=>{const o={local:Object.entries(localStorage),session:Object.entries(sessionStorage),idb:[]};for(const d of await indexedDB.databases()){const db=await new Promise((r,j)=>{const q=indexedDB.open(d.name);q.onsuccess=()=>r(q.result);q.onerror=()=>j(q.error)});for(const n of db.objectStoreNames){const L=await new Promise(r=>{const out=[],c=db.transaction(n).objectStore(n).openCursor();c.onsuccess=()=>{const x=c.result;if(!x)return r(out);out.push([String(x.key),JSON.stringify(x.value,(k,v)=>v instanceof Blob?'[blob '+v.type+' '+v.size+']':typeof v==='string'&&v.length>200?v.slice(0,60)+'…('+v.length+'자)':v)]);x.continue()}});o.idb.push([d.name,n,L])}db.close()}return o}"""
LINKS = """()=>{const L=[],w=(n)=>{for(const e of n.querySelectorAll('*')){if(e.tagName==='A'&&e.href&&!e.href.startsWith(location.origin)&&!/^(blob|data):/.test(e.href))L.push([e.href,e.rel,e.referrerPolicy]);if(e.shadowRoot)w(e.shadowRoot)}};w(document);return L}"""

class Run:
    def __init__(s, pw, name, w, h, touch):
        s.name, s.touch, s.ph, s.hands = name, touch, '준비', []; s.sent, s.net, s.con, s.blocked, s.links, s.steps, s.dl = [], [], [], [], set(), {}, []
        s.b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
        s.x = s.b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch, accept_downloads=True)
        # 밖으로 가는 요청은 적고 끊음 (시험이 실제로 밖에 닿지 않게)
        s.x.route('**/*', lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1') else (s.blocked.append((s.ph, r.request.url)), r.abort()))
        s.x.on('page', lambda q: s.blocked.append((s.ph, '새 창: ' + q.url)) if q is not getattr(s, 'p', q) else None)
        s.p = p = s.x.new_page(); p.set_default_timeout(30000); p.expose_function('pyrec', lambda k, d: s.sent.append((s.ph, k, d))); p.add_init_script(RECJS)
        p.on('request', lambda r: s.net.append((s.ph, r.url))); p.on('websocket', lambda q: s.net.append((s.ph, q.url)))
        p.on('console', lambda m: s.con.append((s.ph, m.type, m.text))); p.on('pageerror', lambda e: s.con.append((s.ph, 'pageerror', str(e))))
        p.on('download', lambda d: s.dl.append((s.ph, d.suggested_filename)))
        s.answer = None; s.asked = []  # 묻는 창: None이면 번갈아 예/아니요, True면 늘 예
        p.on('dialog', lambda d: (s.asked.append((s.ph, d.message[:80])), d.accept() if (s.answer or (s.answer is None and len(s.asked) % 2)) else d.dismiss()))
        s.load()
    def load(s):
        s.p.goto(f'http://127.0.0.1:{et.PORT}/'); s.p.wait_for_function('window.up'); s.p.evaluate(INIT, [S, HX, C])
    def hand(s, answer=None, esc=True):
        h = Hand(s.p, s.touch, dialogs=False, esc=esc); s.answer = answer; s.hands.append((s.ph, h)); return h
    def go(s, ph, h, n, skip=(), hold=0, only=()):
        """한 구간을 돌아다님. 구간 이름을 붙여 무엇이 언제 나갔는지 알 수 있게 함"""
        s.ph = ph
        if hold:  # 길게 누르면 창이 열려 다른 것을 가리므로, 한 번 누를 때마다 닫고 다음 것으로
            k = 0
            while k < n and h.step(skip, hold, only): k += 1; s.calm()
        else: k = h.roam(n, skip, hold, only)
        s.steps[ph] = s.steps.get(ph, 0) + k; s.links |= {tuple(l) for l in s.p.evaluate(LINKS)}; return k
    def calm(s):
        """열린 창을 닫고 홈으로"""
        for _ in range(3):
            s.p.keyboard.press('Escape'); settle(s.p)
            c = next((e for e in s.p.evaluate(SEEJS) if e['key'].startswith('button|button|닫기|')), None)
            if c: s.p.mouse.click(c['x'], c['y']); settle(s.p)

def journey(r):
    p = r.p; EDSKIP = ('취소', '완료', '저장된 것 지우기')
    # 1. 카드: 처음 뜸 → 보이는 것 전부 누름 → 길게 누름 → 그래서 새로 보이는 것
    r.ph = '카드 처음 뜸'; m = mount(p, C); ok(f'[{r.name}] 표식이 든 집이 3D로 뜸', m == '3d', m)
    def holds(ph, n, brk=False):
        """방마다 들어가 그 방의 기기를 길게 눌러 봄 (전체 보기에는 기기 단추가 없으므로)"""
        for rm in C['rooms']:
            mount(p, C); brk and p.evaluate(BREAK); h.find('||홈|'); h.find(rm['name']); h.wait(MARK['기기 이름']); r.go(ph, h, n, ('집 고치기',), 1450, (MARK['기기 이름'],)); r.calm()
    h = r.hand(); r.go('카드 누르기', h, 140, ('집 고치기',)); holds('카드 길게 누르기', 8); mount(p, C); r.go('카드 누르기', h, 60, ('집 고치기',)); r.calm()
    # 2. 고장: 상태가 깨져서 오고, HA가 명령과 조회를 모두 거절함
    r.ph = '고장'; mount(p, C); p.evaluate(BREAK); p.evaluate('window.FAILHA=1'); h = r.hand(); r.go('고장', h, 70, ('집 고치기',)); holds('고장', 3, True); p.evaluate('window.FAILHA=0')
    # 3. 틀린 설정: 없는 방의 기기, 모르는 속성, 없는 3D 파일. (설정 오류는 로그에 한 줄 남는다고 docs/ai.md가 말함)
    r.ph = '틀린 설정'; r.load(); c2 = copy.deepcopy(C); c2['devices'].append({'e': 'light.%s_9' % MARK['엔티티'], 'r': 'none', 'n': MARK['기기 이름'] + ' 없는 방', 'p': [1, 1]}); c2['devices'][0]['zz'] = MARK['기기 이름']; c2['rooms'][0]['zz'] = 1
    c2['furniture'].append({'k': 'glb', 'x': 1, 'z': 1, 'url': '/local/%s.glb' % MARK['파일 이름']}); m = mount(p, c2); settle(p, "!card.v||card.v.up||card.v.ld?.classList.contains('show')", 60000)
    # 4. HA의 카드 편집 칸(작은 화면): AI로 만들기, 자동으로 만들기, 백업 따위
    r.ph = '카드 편집 칸'; r.load(); p.evaluate("c=>{document.body.innerHTML='<div id=r style=\"padding:16px;max-width:560px\"></div>';document.getElementById('r').append(ed);ed.hass=H;ed.setConfig(c)}", C); settle(p)
    h = r.hand(); r.aiok = h.find('AI로 만들기') and h.wait('자료 복사') and h.find('자료 복사')  # 처음 그대로(기기 목록과 지금 설정이 든) 자료부터 받음
    r.go('카드 편집 칸', h, 160, ('집 고치기', '완료', '저장된 것 지우기')); r.calm()
    # 5. 카드에서 바로 고치기 → 모든 탭 → 3D로 보기 → 완료(HA에 저장, 화면이 다시 읽힘)
    r.ph = '편집'; r.load(); mount(p, C); h = r.hand(esc=False); a = h.find('|정보|') and h.find('집 고치기'); ok(f'[{r.name}] 카드의 정보 탭에서 편집 화면이 열림', a, h.log[-3:])
    TABS = ('button||방#', 'button||문·창문', 'button||가구', 'button||기기', 'button||화면')
    for t in TABS:  # 탭마다 그 안의 것을 누름 (한 탭에서 길을 잃어 다른 탭을 못 보는 일이 없게)
        h.find(t); r.go('편집', h, 60, EDSKIP + TABS + ('같이 보기', '3D로 보기', '크게 보기'))
    h.find(TABS[0]); r.go('편집(3D로 보기)', h, 40, EDSKIP + TABS + ('크게 보기',))
    if not any('3D로 보기' in e['key'] and '|on|' not in e['key'] for e in p.evaluate(SEEJS)): h.find('3D로 보기')  # 도면으로 돌아옴
    r.ph = '저장'; n0 = len(r.sent); done = h.find('완료')
    try: p.wait_for_function('window.up && !window.card', timeout=20000)  # 저장한 뒤 화면을 다시 읽음
    except Exception: pass
    r.saved = any(k == 'ws' and '"lovelace/config/save"' in d for _, k, d in r.sent[n0:]); r.h5 = h
    # 6. 브라우저에 남은 것 → 지우기 → 다시 봄
    r.ph = '지우기'; p.wait_for_function('window.up'); p.evaluate(INIT, [S, HX, C]); mount(p, C); settle(p); r.store = p.evaluate(STORE)
    h = r.hand(answer=True, esc=False); a = h.find('|정보|') and h.find('집 고치기') and h.find('button||화면') and h.find('button||조작'); c = a and h.find('저장된 것 지우기'); settle(p); r.cleared = bool(c); r.store2 = p.evaluate(STORE); r.h6 = h
    r.ph = '끝'; r.b.close()

RUNS = []
with sync_playwright() as pw:
    for nm, w, h, t in SIZES:
        if nm not in WANT: continue
        r = Run(pw, nm, w, h, t); RUNS.append(r); t0 = time.time()
        try: journey(r)
        except Exception as e:
            ok(f'[{nm}] 끝까지 돌아다님', False, f'{r.ph}에서 멈춤: {str(e)[:500]}')
            try: r.b.close()
            except Exception: pass
        r.sec = round(time.time() - t0)

WS_OK = {'lovelace/config', 'lovelace/config/save', 'history/history_during_period', 'recorder/statistics_during_period', 'energy/get_prefs', 'call_service'}
# 명령에 실어 보내도 되는 값의 이름 (HA 서비스의 인자). 이름·좌표가 들어갈 자리가 없음
ARG_OK = {'entity_id', 'brightness', 'brightness_pct', 'color_temp_kelvin', 'rgb_color', 'hs_color', 'temperature', 'target_temp_high', 'target_temp_low', 'hvac_mode', 'fan_mode', 'swing_mode', 'preset_mode', 'percentage', 'oscillating', 'direction', 'position', 'tilt_position', 'humidity', 'mode', 'volume_level', 'is_volume_muted', 'source', 'fan_speed', 'code'}
EV_OK = {'hass-notification', 'hass-more-info', 'config-changed', 'location-changed'}
INV = {}  # 나가는 것 목록: (길, 종류) → [횟수, 든 표식의 종류]
def note(way, kind, marks):
    q = INV.setdefault((way, kind), [0, set()]); q[0] += 1; q[1] |= set(marks)
for r in RUNS:
    N = f'[{r.name}] '; V = {k: [] for k in ('밖', 'HA http', '길', 'ws', '명령', '로그', '콘솔', '이벤트', '자료', '저장소')}
    if SHOW:
        for ph, k, d in r.sent: print('   나감', ph, k, d[:400])
        for n_, h in r.hands: print('   누른 것', n_, h.log)
    # (a) 바깥
    for ph, u in r.blocked: V['밖'].append((ph, u[:200]))
    for ph, u in r.net:
        if not u.startswith(('http://127.0.0.1', 'blob:', 'data:', 'about:')): V['밖'].append((ph, u[:200])); continue
        if u.startswith('http://127.0.0.1'):
            path = re.sub(r'^http://127\.0\.0\.1:\d+', '', u); kind = re.sub(r'[^/]+$', '…', path.split('?')[0]) if path != '/' else '/'; note('내 HA에서 받는 파일(GET)', kind, marks_in(path))
            if not re.match(r'^/($|hacsfiles/home-dashboard-3d/|local/|api/camera_proxy/|api/camera_proxy_stream/|api/image/serve/)', path) or [m for m in marks_in(path) if m not in ('파일 이름', '엔티티')]: V['HA http'].append((ph, path[:200]))
    # (b) HA로 가는 메시지와 명령
    for ph, k, d in r.sent:
        M = marks_in(d)
        try: j = json.loads(d)
        except Exception: j = d
        if k == 'ws':
            ty = j.get('type'); sub = ty + (':%s.%s' % (j.get('domain'), j.get('service')) if ty == 'call_service' else ''); note('HA 메시지(WebSocket)', sub, M)
            if ty not in WS_OK: V['ws'].append((ph, '모르는 종류', d[:200])); continue
            ids = set(re.findall(r'\b[a-z_]+\.[a-z0-9_]+\b', json.dumps([j.get(x) for x in ('entity_ids', 'statistic_ids', 'target')])))
            if ph.startswith(('편집', '저장', '지우기')): ids -= ADDABLE; M = [m for m in M if m != '카드에 없는 기기']  # 편집하며 새로 놓은 기기는 설정에 든 것
            if ty in ('history/history_during_period', 'recorder/statistics_during_period') and (ids - KNOWN or [m for m in M if m != '엔티티']): V['ws'].append((ph, '설정에 없는 것을 물음', sorted(ids - KNOWN)[:4], M))
            if ty == 'call_service' and not (j.get('domain') == 'weather' and j.get('service') == 'get_forecasts' and ids <= {C['weather']} and M in ([], ['엔티티'])): V['ws'].append((ph, '날씨 예보가 아닌 서비스', d[:200]))
            if ty in ('lovelace/config', 'energy/get_prefs') and M: V['ws'].append((ph, '조회에 표식', d[:200]))
            if ty == 'lovelace/config/save' and [m for m in M if m in NEVER + ['HA 구역']]: V['ws'].append((ph, '저장하는 설정에 HA의 다른 정보가 섞임', M))
        elif k == 'service':
            dom, svc, data = j[0], j[1], (j[2] if len(j) > 2 and isinstance(j[2], dict) else {})
            if dom == 'system_log':
                msg = str(data.get('message', '')); kind = re.sub(r'^\[[^\]]*\] ', '', msg).split(':')[0].split('(')[0].strip()[:20]; note('HA 로그(system_log.write)', kind, M)
                # 문서가 말한 두 가지만 이름이 들어갈 수 있음: 못 읽은 파일의 주소, 틀린 설정 한 줄
                # 로그에는 어떤 이름도, 엔티티도, /local 주소도, 좌표도 남지 않음 (틀린 설정과 못 읽은 파일을 알릴 때도)
                if svc != 'write' or set(data) - {'logger', 'level', 'message'} or data.get('logger') != 'home_dashboard_3d' or M or re.search(r'/(local|api)/(?!…)', msg) or re.search(r'\b[a-z_]+\.[a-z0-9_]*qz', msg) or re.search(r'\(x -?[\d.]+, z -?[\d.]+\)', msg): V['로그'].append((ph, msg[:300], M))
            elif dom == 'notify':
                note('HA 알림 서비스(대기 화면 밝기)', 'notify.' + svc.replace(MARK['폰 이름'], '<설정한 폰>'), [m for m in M if m not in PHONE])
                if svc != C['info']['idle']['n'] or data.get('message') != 'kiosk_set_brightness' or set(data) - {'message', 'data'} or [m for m in M if m not in PHONE]: V['명령'].append((ph, d[:200]))
            else:
                note('기기 명령(HA 서비스)', '%s.%s' % (dom, svc), M); e = data.get('entity_id'); E_ = set(e if isinstance(e, list) else [e])
                if not E_ <= (DEV | (ADDABLE if ph.startswith(('편집', '저장', '지우기')) else set())) or any(x.split('.')[0] != dom for x in E_ if x) or set(data) - ARG_OK or [m for m in M if m != '엔티티']: V['명령'].append((ph, d[:200]))
        elif k.startswith('event:'):
            ty = k[6:]; note('화면(HA 프런트엔드)으로 올리는 이벤트', ty, M)
            if ty not in EV_OK or [m for m in M if m in NEVER and not (ty == 'hass-more-info' and m == '사람 엔티티')]: V['이벤트'].append((ph, ty, d[:160], M))
        elif k.startswith(('clipboard', 'file:')):
            ai = not d.lstrip().startswith(('{', '[')); note('사용자가 눌러 받는 자료(%s)' % ('클립보드' if k.startswith('clip') else '파일'), ('AI 자료' if ai else '백업·설정') + ' ' + k.split(':')[-1], M)
            if [m for m in M if m in NEVER + (PHONE if ai else [])]: V['자료'].append((ph, k, [m for m in M if m in NEVER + PHONE], d[:120]))
        elif k == 'blob': note('브라우저 안에서만 쓰는 그림(blob)', str(d), [])
        else:
            note('그 밖의 길', k, M); V['길'].append((ph, k, d[:200]))
    # (c) 콘솔
    for ph, ty, tx in r.con:
        M = marks_in(tx)
        if 'home' in tx or M: note('브라우저 콘솔', ty + ' ' + re.sub(r'[\d.]+', '#', tx)[:24], M)
        if [m for m in M if m in NEVER + PHONE + ['카드에 없는 기기', 'HA 구역']]: V['콘솔'].append((ph, ty, tx[:300], M))  # 콘솔은 이 브라우저 안에만 있고, 로그에서 가린 자세한 것을 여기서 봄. 그래도 카드와 상관없는 것은 안 됨
    # (d) 저장소: docs/privacy.md의 표에 있는 것만. 도면 사진·마지막 3D 그림(IndexedDB), 밝기·대기 화면·화질(localStorage)
    st = getattr(r, 'store', None) or {'local': [], 'session': [], 'idb': []}
    for k, v in st['local']:
        note('브라우저 저장소 localStorage', k, marks_in(v))
        if not re.match(r'^hd3d_(br|idle|night|q|slow)$', k) or marks_in(v): V['저장소'].append(('local', k, v[:120]))
    for k, v in st['session']:
        note('브라우저 저장소 sessionStorage(탭을 닫으면 사라짐)', k, marks_in(v))
        if k != 'hd3d_warn' or [m for m in marks_in(v) if m in NEVER + PHONE]: V['저장소'].append(('session', k, v[:120]))
    for db, sn, L in st['idb']:
        for k, v in L:
            note('브라우저 저장소 IndexedDB', f'{db}/{sn}', marks_in(k + v))
            if db not in ('home3d', 'home3d-editor') or marks_in(k + v): V['저장소'].append(('idb', db, k[:80], v[:160], marks_in(k + v)))
    ok(N + '(a) 만든 사람이나 다른 서버로 가는 요청이 하나도 없음 (모든 탭·창·편집·저장·고장 상황에서)', not V['밖'], V['밖'][:5])
    ok(N + '(a) 내 HA에서 받는 것은 카드 파일, 내가 올린 파일, 카메라 사진뿐이고 주소에 이름이 실리지 않음', not V['HA http'], V['HA http'][:5])
    ok(N + '(b) HA로 가는 길은 서비스 호출과 메시지 둘뿐 (API 호출, 인증 정보 읽기, 다른 창으로 보내기 없음)', not V['길'], V['길'][:5])
    ok(N + '(b) HA 메시지의 종류가 정해진 여섯 가지뿐이고, 설정에 적힌 엔티티만 물음', not V['ws'], V['ws'][:5])
    ok(N + '(b) 기기 명령은 설정에 든 기기에만 가고, 값 말고는(이름·좌표) 실리지 않음', not V['명령'], V['명령'][:5])
    ok(N + '(c) HA 로그(system_log)에 방·기기·사람 이름, 엔티티, /local 주소, 좌표, 집 주소가 남지 않음 (틀린 설정·못 읽은 파일·고장을 알릴 때도)', not V['로그'], V['로그'][:5])
    ok(N + '(c) 브라우저 콘솔에 사람·집 좌표·주소·사용자 ID·폰·카드에 없는 기기가 남지 않음 (방·기기 이름은 문제를 알릴 때 남을 수 있음: 목록에 적음)', not V['콘솔'], V['콘솔'][:5])
    ok(N + '(b) 화면으로 올리는 이벤트는 알림·HA 창 열기·설정 바뀜뿐이고 사람·좌표·주소가 실리지 않음', not V['이벤트'], V['이벤트'][:5])
    ok(N + 'AI 자료와 백업에 사람·좌표·주소·사용자 ID가 없고, AI 자료에는 폰 이름도 없음', not V['자료'], V['자료'][:5])
    ok(N + '(d) 브라우저에 남는 것은 문서의 표에 있는 것뿐이고 이름·엔티티가 들어 있지 않음', not V['저장소'], V['저장소'][:5])
    if getattr(r, 'store2', None) is not None:
        left = [k for k, _ in r.store2['local'] if k.startswith('hd3d_')] + [f'{a}/{b}' for a, b, L in r.store2['idb'] if L] + ['session:' + k for k, _ in r.store2['session']]
        ok(N + '"이 기기에 저장된 것 지우기"를 누르면 카드가 남긴 것이 하나도 없음', r.cleared and not left, ('단추를 못 찾음' if not r.cleared else left, r.h6.log[-6:]))
    lk = [l for l in r.links if 'noreferrer' not in (l[1] or '') and l[2] != 'no-referrer']
    ok(N + '밖으로 가는 링크(사용자가 눌러야 열림)는 내 HA 주소를 넘기지 않음 (rel=noreferrer)', not lk, lk[:5])
    for l in r.links: note('사용자가 눌러야 열리는 바깥 링크', re.sub(r'^(https?://[^/]+).*', r'\1', l[0]), [])
    # 시험이 헛돌지 않았는지: 실제로 여러 곳을 눌렀고, 나가야 할 것은 나갔음
    kinds = {k for _, k, _ in r.sent}; cmd = [d for _, k, d in r.sent if k == 'service' and not d.startswith(('["system_log"', '["notify"'))]; ai = [1 for ph, k, d in r.sent if k.startswith('clipboard') and MARK['방 이름'] in d and MARK['엔티티'] in d and not d.lstrip().startswith('{')]
    ok(N + f'충분히 돌아다님 (누른 횟수 {r.steps}, {getattr(r, "sec", "?")}초)', r.steps.get('카드 누르기', 0) >= 30 and r.steps.get('카드 길게 누르기', 0) >= 5 and r.steps.get('편집', 0) >= 80 and r.steps.get('카드 편집 칸', 0) >= 5 and r.steps.get('고장', 0) >= 15, (r.steps, [(n, h.log[-25:]) for n, h in r.hands]))
    ok(N + '돌아다니는 동안 기기 명령, 기록 조회, HA 창 열기, 저장, 자료 받기가 실제로 일어남 (아무것도 안 눌러서 조용한 것이 아님)', len(cmd) >= 5 and 'ws' in kinds and 'event:hass-more-info' in kinds and getattr(r, 'saved', False) and bool(ai), (len(cmd), sorted(kinds), getattr(r, 'saved', None), len(ai)))
    ok(N + '표식 찾기가 실제로 돎 (저장하는 설정에서 방 이름·엔티티 표식이 잡힘)', any(k == 'ws' and 'config/save' in d and {'방 이름', '엔티티'} <= set(marks_in(d)) for _, k, d in r.sent))

print('\n── 나가는 것 목록 (길 / 종류 / 횟수 / 든 표식) ──')
for (way, kind), (n, M) in sorted(INV.items()): print(f'  {way} | {kind} | {n}번 | {", ".join(sorted(M)) or "-"}')
print('실패', bad); sys.exit(bool(bad))
