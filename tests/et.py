"""브라우저 시험의 공통 뼈대.

시험은 "몇 ms 기다림"이 아니라 "화면이 멈춤"을 기다립니다. 느린 컴퓨터(그래픽카드 없는 GitHub)는 화면 한 장에
1초가 넘게 걸리기도 해서, 정한 시간은 아무 데서나 모자랍니다.

  settle(p, ms)     화면이 멈출 때까지. ms는 "빠른 컴퓨터에서 이만큼 안에 끝나는 일"의 범위(아래 PROBE의 busy)
  real(p, ms, 까닭)  시간 자체가 입력인 곳만(누르고 있는 시간, 두 번 누르기 사이). 까닭을 꼭 적음
  held(p)           브라우저가 실제로 받은 pointerdown~pointerup 시간. 누른 시간에 달린 판정은 이것으로
  calls(p)          나간 명령. sent(p, n)은 n개가 나갈 때까지, 안 나간 것은 settle 뒤에 calls로 확인
  page(pw, draw=False)  3D 그림을 판정하지 않는 시험은 WebGL 그리기를 건너뜀 (카드 코드는 그대로). 그림을 눈으로 보려면 KEEP=1 DRAW=1
  fixed_time(p, iso)   날짜를 멈춤 (p.clock 대신)
  TMP, LOCAL, FX, art()  시험마다 자기 폴더. /tmp의 같은 이름 파일을 여럿이 쓰지 않음

환경 변수: SLOW=1 느린 컴퓨터 흉내(CPU 6배 느리게 + 화면 한 장을 0.9초 늦게(LAG=ms) + 전환 4배 느리게). 모든 시험이 이 모드에서도 통과해야 함
          H3D_TMP 시험 폴더를 둘 곳, H3D_ART 다른 시험이 만든 집을 둘 곳, KEEP=1 끝나도 폴더를 남김, DIST 시험할 dist
"""
import json,re,threading,os,sys,io,atexit,shutil,subprocess,tempfile
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
import playwright.sync_api._generated as _g
def _ls(v): return [_ls(x) for x in v] if isinstance(v,(list,tuple)) else {k:_ls(x) for k,x in v.items()} if isinstance(v,dict) else v
for _C in (_g.Page,_g.Frame,_g.ElementHandle,_g.JSHandle):
    _e=_C.evaluate; _C.evaluate=(lambda _e:lambda s,x,arg=None:_e(s,x,_ls(arg)))(_e)
_wf=_g.Page.wait_for_function; _g.Page.wait_for_function=lambda s,x,**k:_wf(s,x,**{**k,**({'arg':_ls(k['arg'])} if 'arg' in k else {})})
_gp=_g.BrowserContext.grant_permissions
def _gr(s,P,**k):
    for q in P:
        try: _gp(s,[q],**k)
        except Exception: pass
_g.BrowserContext.grant_permissions=_gr
if os.environ.get('ENGINE')=='webkit': import wk; wk.on() # 같은 시험을 사파리 엔진으로
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';K=os.environ.get('DIST') or ROOT+'dist/'
ME=os.path.splitext(os.path.basename(sys.argv[0] or 'x'))[0] or 'x'
SLOW=bool(os.environ.get('SLOW'));CI=bool(os.environ.get('CI'));F=6 if SLOW else 4 if CI else 1 # 기다리는 한도에 곱하는 수
# 시험마다 자기 폴더: 그림, 내려받은 파일, 올릴 파일(LOCAL은 /local/ 주소로도 읽힘)
FX=ROOT+'tests/fixtures/'
_base=os.environ.get('H3D_TMP')
if _base: os.makedirs(_base,exist_ok=True)
TMP=tempfile.mkdtemp(prefix=f'h3d-{ME}-',dir=_base)+'/';LOCAL=TMP+'local/';os.makedirs(LOCAL)
ART=(os.environ.get('H3D_ART') or TMP+'art').rstrip('/')+'/';os.makedirs(ART,exist_ok=True)
if not os.environ.get('KEEP'): atexit.register(shutil.rmtree,TMP,True)
MAKER=(('tp_','e22'),('made2.json','e5')) # 다른 시험이 쓰는 집을 만드는 시험
def art(n):
    """다른 시험이 만든 집(tp_*.json, made2.json). 없으면 만드는 시험을 지금 돌림. 시험 순서에 기대지 않음"""
    import fcntl
    if os.path.exists(ART+n): return ART+n
    if os.environ.get('H3D_MAKING'): raise FileNotFoundError(ART+n) # 만드는 시험 자신이 못 만든 것
    with open(ART+'.lock','w') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX) # 함께 도는 시험이 같은 집을 두 번 만들지 않게
        if not os.path.exists(ART+n):
            m=next(m for k,m in MAKER if n.startswith(k)); print(f'{n}이 없어 {m}을 먼저 돌립니다',flush=True)
            subprocess.run([sys.executable,ROOT+f'tests/{m}.py'],env={**os.environ,'H3D_ART':ART,'H3D_MAKING':'1','PORT':''},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=900*F)
    return ART+n
src=open(ROOT+'node_modules/@mdi/js/mdi.js').read();allj=open(K+'home-dashboard-3d.js').read()+open(K+'home-dashboard-3d-editor.js').read()
IC={}
for n in set(re.findall(r'mdi:([a-z0-9-]+[a-z0-9])',allj)):
    m=re.search(r'export var mdi'+''.join(w.capitalize() for w in n.split('-'))+r' = "([^"]+)"',src)
    if m: IC['mdi:'+n]=m[1]
    else: print('아이콘 없음',n)
E=lambda e,s,**a:{'entity_id':e,'state':s,'attributes':a,'last_changed':'2026-12-28T10:00:00Z','last_updated':'2026-12-28T10:00:00Z'}
S=[E('light.living','off',friendly_name='거실 메인등',supported_color_modes=['onoff']),E('light.stand','on',friendly_name='스탠드',supported_color_modes=['color_temp'],color_mode='color_temp',brightness=180,color_temp_kelvin=3000,min_color_temp_kelvin=2200,max_color_temp_kelvin=6000),E('light.bed','on',friendly_name='침실등',supported_color_modes=['onoff']),E('climate.living','heat',friendly_name='거실 보일러',hvac_modes=['off','heat'],current_temperature=22,temperature=23,min_temp=5,max_temp=35),E('climate.ac','off',friendly_name='에어컨',hvac_modes=['off','cool','dry'],current_temperature=23,temperature=24),E('fan.ceil','off',friendly_name='실링팬'),E('vacuum.rob','docked',friendly_name='드리미'),E('media_player.tv','off',friendly_name='TV <1>'),E('switch.fridge','on',friendly_name='냉장고 플러그'),E('sensor.hum','41',friendly_name='거실 습도',device_class='humidity',unit_of_measurement='%'),E('weather.home','sunny',friendly_name='집',temperature=3),E('sun.sun','above_horizon',elevation=30,azimuth=200)]
HASS={'states':{x['entity_id']:x for x in S},'entities':{'light.living':{'entity_id':'light.living','area_id':'a1'}},'devices':{},'areas':{'a1':{'name':'거실'}},'themes':{'darkMode':True},'user':{'is_admin':True},'language':'ko','locale':{'language':'ko'},'config':{'unit_system':{'temperature':'°C'}}}
HTML='''<!doctype html><meta charset=utf8><meta name=viewport content="width=device-width"><style>body{margin:0;background:#111;color:#eee;font-family:sans-serif}</style><div id=r style="padding:16px;max-width:560px"></div><script type=module>
const IC=%s;customElements.define('ha-icon',class extends HTMLElement{static observedAttributes=['icon'];connectedCallback(){this.attributeChangedCallback()}attributeChangedCallback(){this.style.cssText='display:inline-flex;width:24px;height:24px;flex:none';this.innerHTML='<svg viewBox="0 0 24 24" width=24 height=24 fill=currentColor><path d="'+(IC[this.getAttribute('icon')]||'')+'"/></svg>'}});
window.calls=[];window.home3dNoSplit=%s;window.H=%s;H.callService=async(...a)=>{calls.push(a)};H.callWS=async(q)=>{if(q.type=='call_service')calls.push(q);return q.type.startsWith('history')||q.type.startsWith('recorder')?{}:{value:[]}};
await import('/hacsfiles/home-dashboard-3d/home-dashboard-3d.js');window.C0=%s;const D=customElements.get('home-dashboard-3d');window.ed=await D.getConfigElement();window.out=[];ed.addEventListener('config-changed',e=>out.push(e.detail.config));ed.hass=H;ed.setConfig(C0||{type:'custom:home-dashboard-3d',...D.getStubConfig(H)});document.getElementById('r').append(ed);window.up=1;</script>'''
C0=os.environ.get('C0');C0=json.load(open(C0)) if C0 else None
class Q(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        p=s.path.split('?')[0];n=p.split('/')[-1]
        if p=='/': b=(HTML%(json.dumps(IC),json.dumps(not os.environ.get('SPLIT')),json.dumps(HASS),json.dumps(C0))).encode();t='text/html'
        elif n=='home3d-three.min.js': b=open(K+'home3d-three.min.js','rb').read();t='text/javascript'
        elif n.endswith('.js') and os.path.exists(K+n): b=open(K+n,'rb').read();t='text/javascript'
        elif p.startswith('/local/') and '..' not in p and os.path.exists(LOCAL+unquote(n)): b=open(LOCAL+unquote(n),'rb').read();t='model/gltf-binary'
        else:
            if not re.match(r'^/(favicon|api/|local/|hacsfiles/icons|x$)',p): MISS.append(p)
            s.send_response(404);s.end_headers();return
        s.send_response(200);s.send_header('Content-Type',t+';charset=utf-8');s.end_headers();s.wfile.write(b)
# 포트는 비어 있는 것을 운영체제가 줌. 정해 둔 번호는 함께 도는 다른 시험과 부딪힘 (PORT를 주면 그 번호)
srv=ThreadingHTTPServer(('127.0.0.1',int(os.environ.get('PORT') or 0)),Q);PORT=srv.server_port;threading.Thread(target=srv.serve_forever,daemon=True).start()
ERR=[];MISS=[] # MISS: 카드가 찾았는데 없던 파일. 끝날 때 실패로 알림(조용히 넘어가면 그림이나 모델이 빠진 것을 모름)
atexit.register(lambda:MISS and print('실패 없는 파일을 찾음',sorted(set(MISS))[:8],flush=True))

# 페이지에 넣는 관찰 도구. 카드 코드는 건드리지 않고, 브라우저가 주는 것(타이머, 화면 그리기 요청, 전환, 받기, 누르기)만 지켜봄
PROBE=r'''(()=>{if(window.__h3d)return;
const N={st:window.setTimeout.bind(window),ct:window.clearTimeout.bind(window),ci:window.clearInterval.bind(window),raf:window.requestAnimationFrame.bind(window),caf:window.cancelAnimationFrame.bind(window),now:performance.now.bind(performance),fetch:window.fetch&&window.fetch.bind(window)};
const Q=window.__h3d={N,tm:new Map(),rf:new Map(),net:0,mut:0,ev:[],hosts:new Set(),cur:0,lag:0,nodraw:false};
/* 타이머: v는 "빠른 컴퓨터라면 지금부터 몇 ms 뒤에 울리는가". 타이머 안에서 건 타이머는 부모의 v에 더함 */
window.setTimeout=function(f,d,...a){if(typeof f!=='function')return N.st(f,d,...a);d=Math.max(0,+d||0);const v=Q.cur+d;let id;id=N.st(()=>{Q.tm.delete(id);const c=Q.cur;Q.cur=v;try{f(...a)}finally{Q.cur=c}},d);Q.tm.set(id,{v,d,t:N.now()});return id};
window.clearTimeout=function(id){Q.tm.delete(id);return N.ct(id)};window.clearInterval=function(id){Q.tm.delete(id);return N.ci(id)};
/* 화면 그리기 요청. lag는 느린 컴퓨터 흉내: 요청한 그림이 그만큼 늦게 그려짐 */
window.requestAnimationFrame=function(f){const o={};const id=N.raf((t)=>{if(Q.lag)o.t=N.st(()=>{Q.rf.delete(id);f(N.now())},Q.lag);else{Q.rf.delete(id);f(t)}});Q.rf.set(id,o);return id};
window.cancelAnimationFrame=function(id){const o=Q.rf.get(id);if(o){Q.rf.delete(id);if(o.t)N.ct(o.t)}return N.caf(id)};
if(N.fetch)window.fetch=function(...a){Q.net++;let p;try{p=N.fetch(...a)}catch(e){Q.net--;throw e}const done=()=>{Q.net--};p.then(done,done);return p};
/* 화면이 바뀌는지: 문서와 모든 shadow root */
const mo=new MutationObserver((L)=>{Q.mut+=L.length});const see=(n)=>mo.observe(n,{subtree:true,childList:true,attributes:true,characterData:true});see(document);
const as=Element.prototype.attachShadow;Element.prototype.attachShadow=function(o){const r=as.call(this,o);Q.hosts.add(this);see(r);return r};
/* 브라우저가 실제로 받은 누르기. 시험이 정한 시간이 아니라 이 시각으로 판정 */
for(const n of ['pointerdown','pointerup','pointercancel','click','contextmenu'])window.addEventListener(n,(e)=>{const t=e.composedPath()[0];Q.ev.push({n,ts:e.timeStamp,x:e.clientX,y:e.clientY,id:e.pointerId,pt:e.pointerType,cl:String(t&&t.className&&t.className.baseVal!==undefined?t.className.baseVal:(t&&t.className)||''),tag:(t&&t.tagName)||''});if(Q.ev.length>400)Q.ev.splice(0,200)},true);
/* 3D 그림이 필요 없는 시험: 그리라는 명령만 건너뜀. 장면을 만드는 코드는 그대로 돎 */
for(const C of [window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const k of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced','drawRangeElements']){const g=C.prototype[k];if(g)C.prototype[k]=function(...a){if(!Q.nodraw)return g.apply(this,a)}}
/* 카드(3D 화면)들: shadow root를 가진 것과 그 안의 v 중 카메라가 있는 것 */
Q.views=()=>{const V=new Set();for(const h of Q.hosts){if(!h.isConnected)continue;for(const o of [h,h.v])if(o&&typeof o==='object'&&'goal' in o&&'need' in o)V.add(o)}return [...V]};
Q.anims=()=>{const A=new Set(document.getAnimations());for(const h of Q.hosts)if(h.isConnected&&h.shadowRoot)for(const a of h.shadowRoot.getAnimations())A.add(a);return [...A].filter((a)=>{if(a.playState!=='running'&&!a.pending)return false;const t=a.effect&&a.effect.getComputedTiming();return !t||Number.isFinite(t.endTime)})};
/* 아직 할 일이 남았으면 그 까닭. ms: 이만큼 안에 울릴 타이머까지 기다림, s: 기다리기 시작한 때 */
Q.busy=(ms,s)=>{const n=N.now();for(const o of Q.tm.values())if(o.v<=ms||o.t+o.d<=s+ms)return '타이머 '+o.d+'ms';
  const V=Q.views();for(const v of V){if(v.sdg)return '목록 카드가 움직임';if(v.need&&v.W&&v.isConnected&&!document.hidden)return '3D를 다시 그려야 함'}
  const idle=new Set(V.filter((v)=>v.idle&&!v.need).map((v)=>v.raf));for(const id of Q.rf.keys())if(!idle.has(id))return '그리기 요청'; /* 팬이 도는 것처럼 끝없이 도는 그림은 기다리지 않음 */
  if(Q.net>0)return '받는 중';const A=Q.anims();if(A.length)return '전환 '+(A[0].transitionProperty||A[0].animationName||'');return ''};
/* 멈출 때까지: 할 일이 없고 화면이 안 바뀐 채로 화면 두 장이 지나감. floor는 적어도 흘러야 하는 실제 시간 */
Q.settle=(ms,floor,max)=>new Promise((res)=>{const s=N.now();let m=Q.mut,calm=0,why='';const step=()=>{const t=N.now();why=Q.busy(ms,s)||(Q.mut!==m?'화면이 바뀜':'')||(t-s<floor?'시간':'');m=Q.mut;if(!why){if(++calm>=2)return res({ok:true,ms:Math.round(t-s)})}else calm=0;if(t-s>max)return res({ok:false,why,ms:Math.round(t-s)});next()};
  const next=()=>{let f=0;const g=()=>{if(f)return;f=1;step()};N.raf(g);N.st(g,250)};next()});
/* 페이지 안의 자바스크립트에서 쓰는 settle: await __h3d.wait(ms). 예전의 await new Promise(r=>setTimeout(r,ms)) 자리. F는 느린 컴퓨터에서 한도에 곱하는 수 */
Q.F=1;Q.stuck=[];Q.wait=(ms)=>Q.settle(ms,ms,(20000+ms*4)*Q.F).then((r)=>{if(!r.ok)Q.stuck.push(r.why+' '+r.ms+'ms');return r});
/* 마지막으로 누른 시간(ms): 브라우저가 받은 pointerdown과 그 뒤 pointerup의 시각 차이 */
Q.held=()=>{let u=-1;for(let i=Q.ev.length-1;i>=0;i--){const e=Q.ev[i];if(u<0&&(e.n==='pointerup'||e.n==='pointercancel'))u=i;else if(u>=0&&e.n==='pointerdown')return {ms:Q.ev[u].ts-e.ts,up:Q.ev[u].n,cl:e.cl,tag:e.tag,x:e.x,y:e.y}}return null};
})()'''
LAG=int(os.environ.get('LAG') or (900 if SLOW else 0)) # SLOW: 화면 한 장이 이만큼(ms) 늦게 그려짐. 그래픽카드 없는 컴퓨터는 한 장에 1초가 걸리기도 함
def _cfg(draw): return PROBE+f";__h3d.lag={LAG};__h3d.F={F};__h3d.nodraw={'false' if draw else 'true'};"
_keep=[]
def watch(p,draw=True):
    """페이지에 관찰 도구를 넣고, SLOW이면 느린 컴퓨터로 만듦. page()를 안 쓰고 직접 만든 페이지에도 부르세요"""
    p.add_init_script(_cfg(draw))
    if F>1: # 느린 컴퓨터에서는 기다리는 한도만 늘림. 판정은 그대로
        t0=p.set_default_timeout;p.set_default_timeout=lambda ms:t0(ms*F);t0(30000*F);w0=p.wait_for_function
        p.wait_for_function=lambda *a,**k:w0(*a,**({**k,'timeout':k['timeout']*F} if k.get('timeout') else k))
    if SLOW:
        cd=p.context.new_cdp_session(p);_keep.append(cd);cd.send('Emulation.setCPUThrottlingRate',{'rate':6});cd.send('Animation.enable');cd.send('Animation.setPlaybackRate',{'playbackRate':0.25})
    return p
def page(pw,w=1280,h=800,touch=False,draw=True):
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);x=b.new_context(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch);p=x.new_page()
    p.on('console',lambda m:ERR.append(m.text[:300]) if m.type in('error','warning') and 'GPU stall' not in m.text and '404' not in m.text else None);p.on('pageerror',lambda e:ERR.append('PAGE '+(str(getattr(e,'stack','') or '') or f"{getattr(e,'name','')} {getattr(e,'message',e)}")[:700]))
    watch(p,draw or bool(os.environ.get('DRAW')));p.goto(f'http://127.0.0.1:{PORT}/');p.wait_for_function('window.up',timeout=20000);return b,p
STUCK=[]
def fixed_time(p,iso):
    """Date.now()와 new Date()를 한 시각에 멈춤(타이머와 performance.now는 그대로 흐름). Playwright의 p.clock은 타이머를 제 것으로 바꿔
    settle이 카드의 타이머를 못 보고 clock 자신의 타이머만 보게 되므로 쓰지 않음"""
    js="(()=>{if(Date.__fx)return;const D=Date,T=D.parse(%s);class F extends D{constructor(...a){if(a.length)super(...a);else super(T)}static now(){return T}};F.__fx=1;window.Date=F})()"%json.dumps(iso)
    p.add_init_script(js);p.evaluate(js)
def settle(p,ms=0,floor=None,max_ms=None):
    """화면이 멈출 때까지 기다림: ms 안에 울릴 타이머가 다 울리고, 전환·애니메이션과 그리기 요청, 받기가 끝나고, 목록 카드가 멈추고,
    화면 두 장 동안 아무것도 안 바뀜. 예전의 wait_for_timeout(ms)보다 짧아지지 않음(floor=ms). 느린 컴퓨터에서는 필요한 만큼 더 기다림.
    끝내 안 멈추면 까닭을 적고 넘어감(판정은 뒤의 확인 항목이 함)"""
    fl=ms if floor is None else floor;mx=max_ms or (20000+ms*4)*(F if F>1 else 1)
    for _ in range(3):
        try: r=p.evaluate("([s,ms,fl,mx])=>{if(!window.__h3d)(0,eval)(s);return __h3d.settle(ms,fl,mx).then((r)=>{r.js=__h3d.stuck.splice(0);return r})}",[PROBE,ms,fl,mx]);break
        except Exception as e: # 기다리는 사이 페이지가 새로 열림
            if 'context was destroyed' not in str(e) and 'navigation' not in str(e): raise
            p.wait_for_load_state();r={'ok':True}
    for w in r.pop('js',None) or []: STUCK.append(w);print(f"   (페이지 안의 wait가 안 멈춤: {w})",flush=True)
    if not r.get('ok'): STUCK.append(r.get('why'));print(f"   (안 멈춤: {r.get('why')}, {r.get('ms')}ms 기다림)",flush=True)
    return r
def real(p,ms,why):
    """실제 시간이 흘러야 하는 곳만. why에 까닭을 적음 (예: '누르고 있는 시간', '두 번 누르기로 보이지 않게')"""
    assert why;p.wait_for_timeout(ms)
def held(p):
    """방금 누른 것을 브라우저가 실제로 몇 ms 누른 것으로 받았는지 ({ms,up,cl,tag,x,y}). 느린 컴퓨터에서는 시험이 정한 것보다 길어짐"""
    return p.evaluate("()=>window.__h3d?__h3d.held():null")
CALLS="()=>calls.map(c=>JSON.stringify(c)).filter(c=>!/forecast|system_log/.test(c))"
def calls(p): return p.evaluate(CALLS)
def sent(p,n=1,timeout=10000):
    """명령이 n개 나갈 때까지 기다리고 그 목록을 돌려줌. 안 나가는 것을 볼 때는 settle 뒤에 calls(p)"""
    p.wait_for_function("(n)=>("+CALLS+")().length>=n",arg=n,timeout=timeout);return calls(p)
def text(p,t,timeout=10000):
    """글이 화면(shadow root 안까지)에 나타날 때까지"""
    p.wait_for_function("(t)=>{const f=(n)=>{if((n.textContent||'').includes(t))return true;for(const e of n.querySelectorAll('*'))if(e.shadowRoot&&f(e.shadowRoot))return true;return false};return f(document.body)}",arg=t,timeout=timeout)
def card_up(p,name='card',timeout=60000):
    """카드가 3D까지 다 뜨고 첫 화면이 멈춤"""
    p.wait_for_function(f"window.{name}&&{name}.v&&{name}.v.up",timeout=timeout);return settle(p)
def redrawn(p,fn,timeout=10000):
    """편집 화면: fn(동작)을 하고, 편집 화면이 다시 그려져 멈출 때까지"""
    n=p.evaluate("()=>window.__h3d?__h3d.mut:0");fn();p.wait_for_function("(n)=>!window.__h3d||__h3d.mut!==n",arg=n,timeout=timeout);return settle(p)
def frames(p,n=2):
    """카드가 화면을 n장 그릴 때까지 (누르고 있는 도중처럼 settle을 못 쓰는 곳). 시간이 아니라 장 수로 기다림"""
    p.evaluate("(n)=>new Promise(r=>{const f=()=>n--?requestAnimationFrame(f):r();f()})",n)
def touch(p,x,y,until=None,ms=0,move=None,linger=0,timeout=10000):
    """손가락으로 (x,y)를 누름. until(JS 식)이 참이 될 때까지, 또는 ms 동안 누르고 있다가 뗌. move=(dx,dy)면 누른 뒤 그만큼 밂.
    누르기 전에 화면이 멈춘 것을 확인하므로 움직이는 것을 누르지 않음. ms로 누를 때는 누른 때와 뗀 때의 시각을 브라우저에 직접 알려 주어
    컴퓨터가 느려도 브라우저가 받는 누른 시간이 정확히 ms임. 돌려주는 값: held()에 got(until이 참이 됐는지), wall(실제로 흐른 ms)을 더한 것.
    wall이 ms보다 훨씬 길면 그 사이 카드의 타이머가 먼저 울렸을 수 있으니, 짧게 누르기 시험은 wall을 보고 다시 누름"""
    import time
    settle(p);cd=p.context.new_cdp_session(p);t0=time.time()
    e=lambda k,P,at=None:cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':a,'y':b} for a,b in P],**({'timestamp':t0+at/1000} if at is not None and not until else {})})
    e('touchStart',[(x,y)],0);got=True
    if move: real(p,40,'누른 뒤 밀기까지 손가락이 머무는 시간');e('touchMove',[(x+move[0],y+move[1])],40)
    if until:
        try: p.wait_for_function(until,timeout=timeout)
        except Exception: got=False
        if linger: real(p,linger,'사람이 화면이 바뀐 것을 보고 손을 떼기까지')
    elif ms: real(p,ms,'누르고 있는 시간')
    wall=(time.time()-t0)*1000;e('touchEnd',[],max(ms,40 if move else 0));cd.detach();r=held(p) or {};r['got']=got;r['wall']=round(wall);settle(p);return r
def xy(p,x,z): return p.evaluate("([x,z])=>{const r=ed.mp.getBoundingClientRect();return [r.left+(x-ed.v.x)*ed.v.s,r.top+(z-ed.v.z)*ed.v.s]}",[x,z])
def drag(p,a,b):
    A=xy(p,*a);B=xy(p,*b);p.mouse.move(*A);p.mouse.down();p.mouse.move((A[0]+B[0])/2,(A[1]+B[1])/2);p.mouse.move(*B);p.mouse.up()
def tap(p,x,z): p.mouse.click(*xy(p,x,z))
def B(p,t,**k): p.get_by_role('button',name=t,exact=True,**k).first.click()
def T(p,t):
    q={'도면':'방','정보':'화면','색':'화면'}.get(t,t)
    if t=='색': p.evaluate("ed.sv2='look'")
    if t=='가구' and not os.environ.get('NEW'): p.evaluate("ed.fm=true")
    p.get_by_role('tab').filter(has_text=q).click()
    if t=='정보': p.get_by_role('button',name='정보 탭',exact=True).click()
D=lambda p:p.evaluate('ed.d')
