"""불변식 시험(inv_*.py)이 함께 쓰는 것: 여러 종류의 집, 여러 화면 크기, HA 상태 만들기, 상태로 기다리기. 시험이 아님 (run.sh가 돌리지 않음)

   집은 모두 꾸민 값이다. 실제 집의 이름·주소·엔티티는 넣지 않는다."""
import json, os, glob, copy
from et import *
import et

TYPE = 'custom:home-dashboard-3d'
# 화면 크기: (이름, 폭, 높이, 손가락)
SIZES = [('PC', 1280, 900, False), ('태블릿', 1024, 768, True), ('폰', 390, 844, True), ('폰 가로', 844, 390, True), ('작은 폰', 320, 568, True)]
TAG = '"><img src=x onerror=window.pwn=1>'

def state_for(e, name=None, **over):
    """엔티티 하나의 그럴듯한 HA 상태"""
    d = e.split('.')[0]; a = {'friendly_name': name or e}
    s = {'light': 'off', 'switch': 'on', 'fan': 'off', 'climate': 'heat', 'cover': 'closed', 'lock': 'locked', 'vacuum': 'docked', 'media_player': 'off', 'humidifier': 'off', 'camera': 'idle', 'sensor': '21', 'binary_sensor': 'off'}.get(d, 'on')
    if d == 'light': a['supported_color_modes'] = ['onoff']
    if d == 'climate': a.update(hvac_modes=['off', 'heat'], current_temperature=21, temperature=22, min_temp=5, max_temp=35)
    if d == 'cover': a.update(current_position=0, supported_features=15, device_class='garage' if 'garage' in e else 'gate' if 'gate' in e else 'door' if 'door' in e else 'curtain')
    a.update(over.pop('attributes', {})); x = E(e, over.pop('state', s), **a); x.update(over); return x

def states_of(c):
    """집에 든 기기마다 상태를 만들어 줌 (이미 et.HASS에 있으면 그대로)"""
    return {v['e']: state_for(v['e'], v.get('n')) for v in c.get('devices', []) if isinstance(v, dict) and isinstance(v.get('e'), str) and v['e'] not in et.HASS['states']}

def house_risky():
    """모든 종류의 기기가 든 집. 위험한 것(도어락, 차고문·대문·문 커버), 한 번 더 확인하는 것(냉장고 플러그, 보일러), 보통 것"""
    D = [('light.inv_main', 'a', '거실등', {}), ('switch.inv_fridge', 'a', '냉장고 플러그', {'confirm': True}), ('climate.inv_boiler', 'a', '보일러', {'boiler': True, 'confirm': True}), ('fan.inv_fan', 'a', '선풍기', {}), ('vacuum.inv_vac', 'a', '청소기', {}), ('media_player.inv_tv', 'a', 'TV', {}),
         ('humidifier.inv_hum', 'a', '가습기', {}), ('cover.inv_curtain', 'a', '커튼', {}), ('lock.inv_front', 'b', '현관 도어락', {}), ('cover.inv_door', 'b', '자동문', {}), ('cover.inv_garage', 'c', '차고문', {}), ('cover.inv_gate', 'c', '대문', {}), ('switch.inv_plain', 'c', '보통 스위치', {})]
    return {'type': TYPE, 'rooms': [{'id': 'a', 'name': '거실', 'rects': [[0, 0, 5, 4]]}, {'id': 'b', 'name': '현관', 'rects': [[5, 0, 7, 4]]}, {'id': 'c', 'name': '차고', 'rects': [[0, 4, 7, 8]]}],
            'devices': [{'e': e, 'r': r, 'n': n, 'p': [(0.6 + i * 0.7) % 4 + (5.2 if r == 'b' else 0.3), 1 + (4 if r == 'c' else 0) + (i % 3) * 0.8, 1], **x} for i, (e, r, n, x) in enumerate(D)], 'furniture': [{'k': 'sofa', 'x': 2, 'z': 3}], 'windows': [[1, 7.9, 3, 8.1, 0.9]], 'season': {'on': True, 'days': ['3/14', '음 8/15'], 'plan': 'calendar.inv_plan', 'off': ['trip']}} # 꾸밈을 켠 채로도 같은 약속

def house_big(n=36):
    R, D, F = [], [], []
    for i in range(n):
        x = (i % 6) * 4; z = (i // 6) * 3.5; R.append({'id': 'r%d' % i, 'name': '방 %d' % i, 'rects': [[x, z, x + 4, z + 3.5]]})
        for k in range(3): D.append({'e': 'light.big%d' % (i * 3 + k), 'r': 'r%d' % i, 'n': '등 %d' % (i * 3 + k), 'p': [x + 1 + k, z + 1]})
        for k, f in enumerate(('sofa', 'bed', 'plant', 'shelf')): F.append({'k': f, 'x': x + .8 + k * .8, 'z': z + 2.4})
    return {'type': TYPE, 'rooms': R, 'devices': D, 'furniture': F}

def house_names():
    """이상한 이름: 태그, 따옴표, 아주 긴 이름, 그림 글자, 오른쪽에서 왼쪽으로 쓰는 글자, 빈 이름, 내장 이름"""
    N = [TAG, "O'Brien \"방\"", '방' * 80, '🏠🛋️ 거실', 'غرفة المعيشة', ' ', 'constructor', '<script>window.pwn=2</script>', '${alert(1)}{{7*7}}', 'a&amp;b &lt;i&gt;']
    R = [{'id': 'n%d' % i, 'name': n, 'rects': [[(i % 5) * 3, (i // 5) * 3, (i % 5) * 3 + 3, (i // 5) * 3 + 3]]} for i, n in enumerate(N)]
    return {'type': TYPE, 'rooms': R, 'devices': [{'e': 'light.nm%d' % i, 'r': 'n%d' % i, 'n': N[(i + 1) % len(N)], 'p': [(i % 5) * 3 + 1, (i // 5) * 3 + 1]} for i in range(len(N))] + [{'e': 'lock.nm_lock', 'r': 'n0', 'n': TAG, 'p': [2, 2, 1]}], 'furniture': [{'k': 'sofa', 'x': 1, 'z': 2, 'nm': TAG}]}

def houses(kinds=('empty', 'one', 'two', 'risky', 'names', 'fx', 'old', 'big', 'example')):
    """이름 → 설정. 빈 집, 방 하나, 방 둘, 모든 기기, 이상한 이름, 시험용 집 셋, 예전 버전이 만든 집, 큰 집, 예시 집"""
    H = {}
    if 'empty' in kinds: H['빈 집'] = {'type': TYPE, 'rooms': []}
    if 'one' in kinds: H['방 하나'] = {'type': TYPE, 'rooms': [{'id': 'a', 'name': '내 방', 'rects': [[0, 0, 3, 3]]}]}
    if 'two' in kinds: H['방 둘'] = {'type': TYPE, 'rooms': [{'id': 'a', 'name': '거실', 'rects': [[0, 0, 4, 4]]}, {'id': 'b', 'name': '안방', 'rects': [[4, 0, 7, 4]]}], 'devices': [{'e': 'light.living', 'r': 'a', 'n': '등', 'p': [2, 2]}, {'e': 'climate.living', 'r': 'b', 'n': '보일러', 'p': [5, 1]}], 'furniture': [{'k': 'sofa', 'x': 1, 'z': 3}, {'k': 'bed', 'x': 5.5, 'z': 2.5}], 'windows': [[1, 3.95, 3, 4.15, 0.9]]}
    if 'risky' in kinds: H['모든 기기'] = house_risky()
    if 'names' in kinds: H['이상한 이름'] = house_names()
    if 'fx' in kinds:
        for f in sorted(glob.glob(ROOT + 'tests/fixtures/*.json')): H['시험용 ' + os.path.basename(f)[:-5]] = json.load(open(f))  # 새 기능이 든 집을 더하면 저절로 들어감
    if 'old' in kinds:
        for f in sorted(glob.glob(ROOT + 'tests/fixtures/old/*.json')): H['예전 ' + os.path.basename(f)[:-5]] = json.load(open(f))
    if 'big' in kinds: H['큰 집'] = house_big()
    if 'example' in kinds:
        import yaml; H['예시 집'] = {'type': TYPE, **yaml.safe_load(open(ROOT + 'example.yaml'))}
    for k in H: H[k] = copy.deepcopy(H[k][0] if isinstance(H[k], list) else H[k]); H[k].setdefault('type', TYPE)
    return H

# ── 페이지 안에서 쓰는 것 ──
# 카드를 화면 가득 붙임. 명령은 window.calls(et.py가 H.callService·callWS에 걸어 둠)에 쌓임
MOUNT = """async([c,S])=>{Object.assign(H.states,S);document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';window.card=v;window.mountErr=null;try{v.setConfig(c)}catch(e){window.mountErr=String(e)}v.hass=H;document.body.append(v)}"""
# 기기를 움직이는 명령만 (기록 남기기와 날씨 예보는 뺌)
CMDS = """()=>calls.map(c=>Array.isArray(c)?{d:c[0],s:c[1],data:c[2]||{}}:{d:c.domain,s:c.service,data:{...c.service_data,...c.target},ws:1}).filter(c=>c.d!=='system_log'&&c.s!=='get_forecasts')"""

def mount(p, c, timeout=120000):
    """카드를 붙이고 다 뜰 때까지 기다림. 뜬 모습을 돌려줌: '3d'(3D가 뜸) | 'msg'(안내 글이 보임) | 'err: ...'(setConfig가 거절)"""
    p.evaluate(MOUNT, [c, states_of(c)])
    if p.evaluate('mountErr'): return 'err: ' + p.evaluate('mountErr')
    p.wait_for_function("card.v?.up || (!card.v && (card.shadowRoot||card).textContent.trim().length>3) || card.bE", timeout=timeout)
    return '3d' if p.evaluate('!!card.v?.up') else 'msg'

def cmds(p): return p.evaluate(CMDS)
def clear(p): p.evaluate('calls.length=0')
def settle(p, js='true', timeout=8000):
    """화면이 두 번 그려지고 조건이 참이 될 때까지 기다림 (정한 시간을 자지 않음)"""
    p.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"); p.wait_for_function(js, timeout=timeout)

def is_opening(c, states):
    """문을 여는 명령인가: 도어락 풀기·열기, 위험한 커버를 여는 쪽으로 움직이기 (docs/devices.md, docs/privacy.md)"""
    e = c['data'].get('entity_id'); e = e[0] if isinstance(e, list) else e
    if not isinstance(e, str): return False
    st = states.get(e) or {}; dc = (st.get('attributes') or {}).get('device_class')
    if e.startswith('lock.'): return c['s'] != 'lock'
    if e.startswith('cover.') and dc in ('garage', 'gate', 'door'):
        if c['s'] in ('close_cover', 'stop_cover', 'close_cover_tilt', 'stop_cover_tilt'): return False
        if c['s'] == 'set_cover_position': return c['data'].get('position', 100) > (st.get('attributes') or {}).get('current_position', 0)
        return True
    return False

class Rec:
    """페이지가 보낸 요청을 모두 적음. 내 컴퓨터(127.0.0.1)와 페이지 안의 것(blob:, data:)이 아닌 것이 바깥 요청"""
    def __init__(s, p): s.u = []; p.on('request', lambda r: s.u.append(r.url)); p.on('websocket', lambda w: s.u.append(w.url))
    def outside(s): return [u for u in s.u if not u.startswith(('http://127.0.0.1', 'blob:', 'data:', 'about:'))]

def page_errors(start=0): return [e for e in ERR[start:] if e.startswith('PAGE')]

# ── 개인정보 시험이 쓰는 것: 표식이 든 집과 HA, 나가는 것을 모두 적는 기록기, 아무 단추나 눌러 보는 손 ──
# 표식. 종류마다 다른 글자라 어디서 새는지 알 수 있음. 모두 꾸민 값
MARK = {'방 이름': 'QZROOMQZ', '기기 이름': 'QZDEVNQZ', '가구 이름': 'QZFURNQZ', '엔티티': 'qzentqz', 'HA가 아는 이름': 'QZFRIENDQZ', '사람 이름': 'QZPERSONQZ', '사람 엔티티': 'qzwhoqz', '위도': '37.4242', '경도': '127.5353',
        '집 이름(주소)': 'QZADDRQZ', 'HA 구역': 'QZAREAQZ', '폰 이름': 'qzphoneqz', '폰 기기 ID': 'abcdef0123456789abcdef0123456789', '카드에 없는 기기': 'qzotherqz', '파일 이름': 'qzfileqz', '사용자 ID': 'qzuseridqz'}

def house_secret():
    """방·기기·가구·센서·대기 화면까지 표식을 넣은 집 (형식은 src/schema.js와 example.yaml을 따름)"""
    R, N, e = MARK['방 이름'], MARK['기기 이름'], MARK['엔티티']
    D = [('light', {}), ('switch', {'confirm': True}), ('climate', {'boiler': True, 'confirm': True}), ('fan', {}), ('vacuum', {}), ('media_player', {}), ('humidifier', {}), ('cover', {}), ('lock', {}), ('camera', {}), ('sensor', {}), ('binary_sensor', {})]
    return {'type': TYPE, 'weather': 'weather.%s_w' % e, 'rooms': [{'id': 'a', 'name': R + ' 하나', 'rects': [[0, 0, 5, 4]], 'temp': 'climate.%s_1' % e}, {'id': 'b', 'name': R + ' 둘', 'rects': [[5, 0, 8, 4]]}],
            'devices': [{'e': '%s.%s_%d' % (d, e, i % 2 + 1), 'r': 'ab'[i % 2], 'n': '%s %s' % (N, d), 'p': [(5.4 + (i // 2) * 0.4) if i % 2 else (0.6 + (i // 2) * 0.7), 0.8 + (i % 3) * 1.1, 1], **x} for i, (d, x) in enumerate(D)],
            'furniture': [{'k': 'sofa', 'x': 2, 'z': 3, 'nm': MARK['가구 이름']}, {'k': 'photo', 'x': 6, 'z': 0.1, 'img': '/local/%s.png' % MARK['파일 이름']}], 'windows': [[1, 3.95, 3, 4.15, 0.9]],
            'info': {'air': {'a': {'t': 'climate.%s_1' % e, 'h': 'sensor.%s_1' % e}}, 'idle': {'dev': MARK['폰 기기 ID'], 'n': 'mobile_app_' + MARK['폰 이름'], 'day': 80, 'night': 10}}, 'season': {'on': True, 'days': ['3/14'], 'plan': 'calendar.%s_c' % e}}

def ha_secret(c):
    """표식이 든 HA: 카드의 기기, 카드에 없는 기기, 사람, 집 좌표와 이름, 사용자. [states, hass에 덮어쓸 것]"""
    F, P, o = MARK['HA가 아는 이름'], MARK['사람 이름'], MARK['카드에 없는 기기']; lat, lon = float(MARK['위도']), float(MARK['경도'])
    S = {v['e']: state_for(v['e'], F + ' ' + v['e'].split('.')[0]) for v in c['devices']}
    S[c['weather']] = E(c['weather'], 'sunny', friendly_name=F + ' 날씨', temperature=3, supported_features=1)
    S[c['season']['plan']] = E(c['season']['plan'], 'on', friendly_name=F + ' 달력', message=P + ' 병원 예약', location=MARK['집 이름(주소)'], description=P) # 일정의 제목과 자리는 어디에도 남지 않아야 함
    S['person.' + MARK['사람 엔티티']] = E('person.' + MARK['사람 엔티티'], 'home', friendly_name=P, latitude=lat, longitude=lon, user_id=MARK['사용자 ID'], source='device_tracker.' + MARK['폰 이름'])
    S['device_tracker.' + MARK['폰 이름']] = E('device_tracker.' + MARK['폰 이름'], 'home', friendly_name=P + ' 폰', latitude=lat, longitude=lon)
    S['zone.home'] = E('zone.home', '1', friendly_name=MARK['집 이름(주소)'], latitude=lat, longitude=lon, radius=100)
    for d in ('light', 'lock', 'camera', 'sensor'): S['%s.%s' % (d, o)] = state_for('%s.%s' % (d, o), F + ' 다른 ' + d)
    H = {'config': {'unit_system': {'temperature': '°C'}, 'latitude': lat, 'longitude': lon, 'location_name': MARK['집 이름(주소)'], 'time_zone': 'Asia/Seoul'}, 'user': {'is_admin': True, 'name': P, 'id': MARK['사용자 ID']},
         'areas': {'z1': {'area_id': 'z1', 'name': MARK['HA 구역'] + ' 1'}, 'z2': {'area_id': 'z2', 'name': MARK['HA 구역'] + ' 2'}}, 'devices': {'d1': {'id': 'd1', 'name': F + ' 장치', 'area_id': 'z1'}, MARK['폰 기기 ID']: {'id': MARK['폰 기기 ID'], 'name': P + ' 폰'}},
         'entities': {k: {'entity_id': k, 'area_id': 'z1' if i % 2 else 'z2', 'device_id': 'd1'} for i, k in enumerate(S)}}
    return S, H

def marks_in(x):
    """글자(또는 아무 값) 안에 든 표식의 종류"""
    s = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, default=str); return [k for k, m in MARK.items() if m in s]

# 페이지가 뜨기 전에 깔아 두는 기록기. 밖으로 나갈 수 있는 길을 모두 감싸 window.SENT에 적음 (다시 읽혀도 다시 깔림)
RECJS = r"""(()=>{const S=window.SENT=[],J=(x)=>{try{return JSON.stringify(x,(k,v)=>v instanceof Blob?'[blob '+v.type+' '+v.size+']':typeof v==='function'?'[fn]':v)}catch(e){return String(x)}},R=(k,d)=>{d=typeof d==='string'?d:J(d);S.push({k,d});try{window.pyrec&&window.pyrec(k,d)}catch(e){}return S.length};
const dv=EventTarget.prototype.dispatchEvent;EventTarget.prototype.dispatchEvent=function(e){if(e instanceof CustomEvent&&(e.bubbles||e.composed))R('event:'+e.type,e.detail);return dv.call(this,e)};
const cu=URL.createObjectURL;URL.createObjectURL=function(b){if(b instanceof Blob&&!/^image\//.test(b.type))b.text().then(t=>R('file:'+b.type,t));else R('blob',b&&b.type);return cu.call(this,b)};
try{const cb=navigator.clipboard||{};const o={writeText:async(t)=>{R('clipboard',t)},write:async(L)=>{for(const i of L)for(const t of i.types)R('clipboard:'+t,await(await i.getType(t)).text())},readText:async()=>''};Object.defineProperty(navigator,'clipboard',{value:o,configurable:true})}catch(e){}
const wo=window.open;window.open=function(u){R('window.open',String(u));return null};
for(const k of ['pushState','replaceState']){const f=history[k];history[k]=function(a,b,u){R('history.'+k,String(u));return f.apply(this,arguments)}}
const pm=window.postMessage;window.postMessage=function(m){R('postMessage',m);return pm.apply(this,arguments)};
if(window.BroadcastChannel){const B=BroadcastChannel.prototype.postMessage;BroadcastChannel.prototype.postMessage=function(m){R('BroadcastChannel',m);return B.apply(this,arguments)}}
if(navigator.sendBeacon){const b=navigator.sendBeacon.bind(navigator);navigator.sendBeacon=function(u,d){R('sendBeacon',[u,String(d)]);return b(u,d)}}
/* HA로 가는 길. et.py가 만든 H를 감쌈. FAILHA가 참이면 HA가 표식이 든 오류로 거절함 */
window.wrapH=(LL)=>{window.LL=LL;const er=()=>Object.assign(new Error('QZERRQZ 실패'),{code:'unknown_error'});
H.callService=async(...a)=>{R('service',a);calls.push(a);if(window.FAILHA&&a[0]!=='system_log')throw er();return{}};
H.callWS=async(q)=>{R('ws',q);if(q.type==='call_service')calls.push(q);if(window.FAILHA)throw er();if(q.type==='lovelace/config')return structuredClone(window.LL);if(q.type==='lovelace/config/save'){window.LL=structuredClone(q.config);return null}if(q.type==='energy/get_prefs')return{energy_sources:[],device_consumption:[]};if(q.type==='call_service')return{response:{}};return q.type.startsWith('history')||q.type.startsWith('recorder')?{}:{value:[]}};
H.callApi=async(...a)=>{R('api',a);return{}};H.fetchWithAuth=async(...a)=>{R('fetchWithAuth',a);return new Response('',{status:404})};H.sendWS=(q)=>{R('sendWS',q)};
H.connection=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:k==='haVersion'?'2026.12.0':k==='connected'?true:(...a)=>{R('connection.'+String(k),a.filter(x=>typeof x!=='function'));return /^subscribe/.test(k)?Promise.resolve(()=>{}):Promise.resolve({})}});
H.auth=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:(R('auth.'+String(k),''),undefined)})}})()"""

# 지금 누를 수 있는 것(보이고, 꺼지지 않았고, 다른 것에 가려지지 않은 단추·칸)을 화면 어디서든 찾음. 그늘 DOM 안까지
SEEJS = r"""(bring)=>{const L=[],deep=(x,y)=>{let e=document.elementFromPoint(x,y);while(e&&e.shadowRoot){const q=e.shadowRoot.elementFromPoint(x,y);if(!q||q===e)break;e=q}return e},
 path=(e)=>{const P=[];for(let n=e;n;n=n.parentNode||n.host)P.push(n);return P},
 walk=(n)=>{for(const e of n.children||[]){const t=e.tagName.toLowerCase();const ds=e.dataset&&e.dataset.s;if(/^(button|input|select|textarea|summary|a)$/.test(t)||/^(button|tab|switch|slider|option|menuitem|checkbox|radio)$/.test(e.getAttribute('role')||'')||ds){const key=ds?'도면|'+ds.split(':')[0]+'|'+Math.min(1,+ds.split(':')[1]||0):[t,e.type||'',e.getAttribute('aria-label')||'',(e.textContent||'').replace(/[\d.:°%]+/g,'#').trim().slice(0,24),e.className&&String(e.className).split(' ')[0],e.name||''].join('|');let b=e.getBoundingClientRect();const out=(q)=>!(q.left+q.width/2>0&&q.top+q.height/2>0&&q.left+q.width/2<innerWidth&&q.top+q.height/2<innerHeight);
   if(bring===key&&b.width>2&&out(b)&&!ds){e.scrollIntoView({block:'center',inline:'center'});b=e.getBoundingClientRect()}const x=b.left+b.width/2,y=b.top+b.height/2;
   if(b.width>2&&b.height>2&&!e.disabled&&e.type!=='file'){if(out(b)){if(!ds)L.push({t,ty:e.type||'',x,y,w:b.width,key,off:1})}else{const h=deep(x,y);if(h&&(path(h).includes(e)||e.contains(h)))L.push({t:ds?'obj':t,ty:ds?'':e.type||'',x,y,w:b.width,key})}}}
  walk(e);if(e.shadowRoot)walk(e.shadowRoot)}};walk(document.body);return L}"""

class Hand:
    """아무 단추나 눌러 보는 손. 아직 안 눌러 본 것을 문서 순서대로 누름 (같은 집·같은 화면이면 늘 같은 순서).
       칸에는 글자를 넣고, 고르는 칸은 다음 것을 고르고, 미는 칸은 밀어 봄. 묻는 창(confirm)은 번갈아 예/아니요"""
    def __init__(s, p, touch, type_text='시험', dialogs=True, esc=True):
        s.p, s.touch, s.seen, s.log, s.n, s.txt, s.prev = p, touch, {}, [], 0, type_text, set()
        s.answer = None  # None: 번갈아 예/아니요, True: 늘 예
        s.esc = esc  # 누를 것이 없을 때 Esc로 창을 닫아 볼지 (편집 화면에서는 Esc가 편집을 닫으므로 끔)
        if dialogs: p.on('dialog', lambda d: (s.log.append('  묻는 창: ' + d.message[:60]), d.accept() if (s.answer or (s.answer is None and s._dn() % 2)) else d.dismiss()))
    def _dn(s): s.n += 1; return s.n
    def press(s, x, y, hold=0):
        p = s.p
        if s.touch and not hold: p.touchscreen.tap(x, y)
        elif s.touch: s.finger(x, y, hold)
        else:
            n0 = 0 if hold else p.evaluate('window.CMD?CMD.length:0'); p.mouse.move(x, y); p.mouse.down(); hold and p.wait_for_timeout(hold); p.mouse.up()
            # 느린 컴퓨터에서는 누름과 뗌 사이가 1.3초를 넘기도 함. 그러면 카드에게는 정말 길게 누른 것이므로, 그때 나간 명령에 적어 둠 (사람의 손가락은 운영체제가 시각을 재므로 이런 일이 없음)
            if not hold:
                ms = p.evaluate('(n)=>{const q=window.__h3d?.held?.();if(q&&q.ms>=1200)for(const c of (window.CMD||[]).slice(n))c.slow=q.ms;return q?q.ms:0}', n0); s.slow = getattr(s, 'slow', 0) + (ms >= 1200)
    def finger(s, x, y, ms, drift=0):
        """손가락으로 ms 동안 누르고 있다 뗌 (drift를 주면 누르다가 그만큼 밀림). 누르는 시간 자체가 시험하는 값이라 그만큼 기다림"""
        if not getattr(s, 'cdp', None): s.cdp = s.p.context.new_cdp_session(s.p)
        pt = lambda a, b: [{'x': a, 'y': b, 'id': 1}]; s.cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pt(x, y)})
        if drift:
            s.p.wait_for_timeout(ms // 3)
            for k in range(1, 5): s.cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': pt(x + drift * k / 4, y + drift * k / 4)})
            s.p.wait_for_timeout(ms * 2 // 3)
        else: s.p.wait_for_timeout(ms)
        s.cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    def step(s, skip=(), hold=0, only=()):
        """한 번 누름(hold를 주면 그만큼 길게). 누를 것이 없으면 False"""
        p = s.p; L = p.evaluate(SEEJS); sfx = '~길게' if hold else ''
        C = [e for e in L if s.seen.get(e['key'] + sfx, 0) < 1 and not any(k in e['key'] for k in skip) and (not hold or e['t'] == 'button') and e['t'] != 'a' and (not only or any(k in e['key'] for k in only))]  # 링크는 누르지 않음 (밖으로 나가는 길이라 따로 적음)
        # 방금 누른 것 때문에 새로 나타난 것을 먼저 (창이 열리면 그 안부터 봄)
        C = [e for e in C if not e.get('off')] or C  # 화면 안의 것부터. 다 눌렀으면 밀어야 보이는 것을 끌어와 누름
        c = next((e for e in C if e['key'] not in s.prev), None) or (C[0] if C else None); s.prev = {e['key'] for e in L}
        if not c: return False
        if c.get('off'):
            s.seen[c['key'] + sfx] = 1; c = next((e for e in p.evaluate(SEEJS, c['key']) if e['key'] == c['key'] and not e.get('off')), None)
            if not c: return True
        # 목록이 미끄러지거나 창이 닫히는 중이면 본 자리와 누를 자리가 달라져 엉뚱한 것을 누름. 두 번 이어서 같은 자리에 있을 때 누름
        for _ in range(40):
            p.evaluate("()=>new Promise(r=>requestAnimationFrame(r))"); m = next((e for e in p.evaluate(SEEJS) if e['key'] == c['key'] and not e.get('off')), None)
            if not m: s.prev = set(); return True
            same = abs(m['x'] - c['x']) + abs(m['y'] - c['y']) < 1; c = m
            if same: break
        s.seen[c['key'] + sfx] = 1; s.log.append(c['key'] + sfx)
        try:
            if hold: s.press(c['x'], c['y'], hold)
            elif c['t'] == 'select': p.mouse.move(c['x'], c['y']); p.evaluate("([x,y])=>{let e=document.elementFromPoint(x,y);while(e&&e.shadowRoot){const q=e.shadowRoot.elementFromPoint(x,y);if(!q||q===e)break;e=q}if(e&&e.tagName==='SELECT'&&e.options.length>1){e.selectedIndex=(e.selectedIndex+1)%e.options.length;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}}", [c['x'], c['y']])
            elif c['t'] in ('input', 'textarea') and c['ty'] in ('text', 'search', 'textarea', 'number', ''): s.press(c['x'], c['y']); p.keyboard.type('3' if c['ty'] == 'number' else s.txt); p.keyboard.press('Tab')
            elif c['ty'] == 'range': s.press(c['x'] + c['w'] * 0.2, c['y'])
            else: s.press(c['x'], c['y'])
        except Exception as e: s.log.append('  누르지 못함: ' + str(e)[:80])
        try: p.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        except Exception as e: s.log.append('  화면이 다시 읽힘: ' + str(e)[:60])
        return True
    def roam(s, n, skip=(), hold=0, only=()):
        k = 0; stuck = 0
        while k < n and stuck < 3:
            if s.step(skip, hold, only): k += 1; stuck = 0
            else:
                stuck += 1; s.prev = set()
                if not s.esc: break
                s.p.keyboard.press('Escape')  # 누를 것이 없으면 열린 창을 닫고 다시 봄
                settle(s.p)  # 닫히거나 겹쳐 바뀌는 동안에는 단추가 가려져 누를 것이 없어 보임. 화면이 멈춘 뒤에 다시 봄
        return k
    def find(s, text):
        """글자가 든, 지금 누를 수 있는 것을 눌러 줌. 없으면 False"""
        c = next((e for e in s.p.evaluate(SEEJS) if text in e['key']), None)
        if c and c.get('off'): c = next((e for e in s.p.evaluate(SEEJS, c['key']) if e['key'] == c['key'] and not e.get('off')), None)
        if c: s.log.append('→ ' + c['key']); s.press(c['x'], c['y']); s.p.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        return bool(c)
    def wait(s, text, timeout=15000):
        """글자가 든 누를 것이 나타날 때까지 기다림 (정한 시간을 자지 않고 화면을 봄). 나타났는지를 돌려줌"""
        import time; t = time.time()
        while time.time() - t < timeout / 1000:
            if any(text in e['key'] for e in s.p.evaluate(SEEJS)): return True
            s.p.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        return False

# ── 명령 시험이 쓰는 것: 명령을 받으면 상태가 바뀌는 가짜 HA. 명령마다 그때의 상태를 함께 적음(window.CMD) ──
SIMJS = r"""()=>{window.CMD=[];const ap=(d,s,q)=>{const ids=[].concat(q.entity_id||[]);CMD.push({d,s,data:q,st:ids.map(e=>H.states[e]?.state??null),t:performance.now()});if(d==='system_log'||d==='notify'||window.DEAF)return;let ch=false;
 for(const e of ids){const o=H.states[e];if(!o)continue;const dm=e.split('.')[0];let st=o.state;
  if(s==='turn_on')st=dm==='climate'?(o.attributes.hvac_modes||[]).find(m=>m!=='off')||'heat':'on';else if(s==='turn_off')st='off';else if(s==='toggle')st=/^(off|closed|locked|docked|idle)$/.test(st)?'on':'off';
  else if(s==='open_cover')st='open';else if(s==='close_cover')st='closed';else if(s==='unlock'||s==='open')st='unlocked';else if(s==='lock')st='locked';else if(s==='set_hvac_mode')st=q.hvac_mode;else if(s==='start')st='cleaning';else if(s==='pause'||s==='stop')st='idle';else if(s==='return_to_base')st='docked';
  if(st!==o.state){H.states={...H.states,[e]:{...o,state:st}};ch=true}}
 if(ch&&window.card)card.hass={...H}};
 H.callService=async(d,s,data={},target)=>{ap(d,s,{...data,...(target||{})});return{}};
 const W=H.callWS;H.callWS=async(q)=>{if(q.type==='call_service'&&q.service!=='get_forecasts'){ap(q.domain,q.service,{...q.service_data,...q.target});return{response:{}}}return q.type==='call_service'?{response:{}}:W(q)}}"""
def sim(p): p.evaluate(SIMJS)
def sent(p):
    """기기를 움직이는 명령만 (기록 남기기와 알림은 뺌)"""
    return [c for c in p.evaluate('CMD') if c['d'] not in ('system_log', 'notify')]

# ── 저장 시험이 쓰는 것 ──
def house_refs():
    """방을 가리키는 것이 모두 든 집: 기기의 방, 가구의 방 표시, 방별 공기 센서(info.air), 함께 켤 것(info.with), 문 알림의 방(info.alert.doors), 대기 화면"""
    R = [{'id': k, 'name': n, 'rects': [[i * 4, 0, i * 4 + 4, 4]]} for i, (k, n) in enumerate((('ra', '가방'), ('rb', '나방'), ('rc', '다방')))]
    D = [{'e': 'light.ref_%s' % r['id'], 'r': r['id'], 'n': r['name'] + ' 등', 'p': [i * 4 + 2, 2]} for i, r in enumerate(R)] + [{'e': 'binary_sensor.ref_%s' % r['id'], 'r': r['id'], 'n': r['name'] + ' 문', 'p': [i * 4 + 1, 1, 1]} for i, r in enumerate(R)]
    return {'type': TYPE, 'weather': 'weather.home', 'rooms': R, 'devices': D, 'furniture': [{'k': 'sofa', 'x': i * 4 + 2, 'z': 3, 'room': r['id']} for i, r in enumerate(R)] + [{'k': 'plant', 'x': 1, 'z': 1}],
            'info': {'air': {r['id']: {'t': 'sensor.ref_t_%s' % r['id'], 'h': 'sensor.ref_h_%s' % r['id']} for r in R}, 'with': {r['id']: ['light.ref_%s' % r['id']] for r in R},
                     'alert': {'doors': [{'e': 'binary_sensor.ref_%s' % r['id'], 'n': r['name'] + ' 문', 'r': r['id'], 'min': 10} for r in R]}, 'idle': {'day': 80, 'night': 10}}}

def dangling(c):
    """설정 안에서 없는 방을 가리키는 것의 목록 (기기, 가구, 공기 센서, 함께 켤 것, 문 알림)"""
    ids = {r.get('id') for r in c.get('rooms', [])}; I = c.get('info') or {}; L = []
    L += ['기기 %s → 방 %s' % (v.get('e'), v.get('r')) for v in c.get('devices', []) if v.get('r') not in ids]
    L += ['가구 %s → 방 %s' % (f.get('k'), f['room']) for f in c.get('furniture', []) if f.get('room') is not None and f['room'] not in ids]
    for k in ('air', 'with'): L += ['info.%s → 방 %s' % (k, r) for r in (I.get(k) or {}) if r not in ids]
    L += ['문 알림 %s → 방 %s' % (q.get('e'), q['r']) for q in ((I.get('alert') or {}).get('doors') or []) if q.get('r') is not None and q['r'] not in ids]
    return L

NORMJS = r"""
import fs from 'node:fs'; import vm from 'node:vm';
vm.runInThisContext(fs.readFileSync(process.argv.at(-1), 'utf8') + ';globalThis.SC=SC');
const In = JSON.parse(fs.readFileSync(0, 'utf8')); process.stdout.write(JSON.stringify(In.map((x) => { try { return SC.norm(x); } catch (e) { return { c: null, er: [String(e)], wa: [] }; } })));
"""
def norm_node(cfgs):
    """설정들을 src/schema.js의 형식 검사에 넣은 결과 [{c, er, wa}] (브라우저 없이 node로)"""
    import subprocess
    r = subprocess.run(['node', '--input-type=module', '-e', NORMJS, ROOT + 'src/schema.js'], input=json.dumps(cfgs), capture_output=True, text=True, timeout=120)
    if r.returncode: raise RuntimeError(r.stderr[:500])
    return json.loads(r.stdout)
