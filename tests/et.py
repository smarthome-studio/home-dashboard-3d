import json,re,threading,os,sys,io
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';K=os.environ.get('DIST') or ROOT+'dist/';PORT=int(os.environ.get('PORT','8971'))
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
        elif p.startswith('/local/') and '..' not in p and os.path.exists('/tmp/local/'+n): b=open('/tmp/local/'+n,'rb').read();t='model/gltf-binary'
        else: s.send_response(404);s.end_headers();return
        s.send_response(200);s.send_header('Content-Type',t+';charset=utf-8');s.end_headers();s.wfile.write(b)
srv=ThreadingHTTPServer(('127.0.0.1',PORT),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
ERR=[]
def page(pw,w=1280,h=800,touch=False):
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);x=b.new_context(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch);p=x.new_page()
    p.on('console',lambda m:ERR.append(m.text[:300]) if m.type in('error','warning') and 'GPU stall' not in m.text and '404' not in m.text else None);p.on('pageerror',lambda e:ERR.append('PAGE '+str(getattr(e,'stack',e))[:700]))
    
    if os.environ.get('CI'): t0=p.set_default_timeout; p.set_default_timeout=lambda ms: t0(ms*4) # GitHub의 컴퓨터는 그래픽이 느림
    p.goto(f'http://127.0.0.1:{PORT}/');p.wait_for_function('window.up',timeout=20000);return b,p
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
