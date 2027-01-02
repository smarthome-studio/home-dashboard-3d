"""보안 지키기: 새 코드가 바깥으로 연결하거나 기록을 모으면 실패"""
from e18 import *
import re,hashlib
FAIL=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,x if not c else ''); c or FAIL.append(n)
D=K; src={f:open(D+f).read() for f in sorted(os.listdir(D)) if f.startswith('home-dashboard-3d') and f.endswith('.js')} # 이름을 적어 두지 않고 배포하는 파일을 모두 봄. 새 파일이 빠지지 않게
ok('배포 파일을 모두 봄',len(src)>=6 and 'home-dashboard-3d-season.js' in src,list(src))
ALLOW={'http://www.w3.org','https://github.com','https://land.naver.com','https://www.eais.go.kr'}
MAIN={k:v for k,v in src.items() if 'glb' not in k and 'guide' not in k}
for f,t in src.items():
    ok(f+' 모르는 주소 없음',set(re.findall(r'(?:https?|wss?)://[\w.-]+',t))<=ALLOW,set(re.findall(r'(?:https?|wss?)://[\w.-]+',t))-ALLOW)
    t2=t.replace("set_user_data', key, value: null",''); B=re.findall(r'sendBeacon|XMLHttpRequest|WebSocket|EventSource|RTCPeerConnection|\beval\(|new Function|importScripts|document\.write|document\.cookie|serviceWorker|geolocation|getUserMedia|set_user_data|hassTokens|access_token|srcdoc|deviceMemory|getBattery',t2); ok(f+' 위험한 기능 없음',not B,B)
m=src['home-dashboard-3d.js']; ok('HA 로그는 문제와 속도만',src['home-dashboard-3d.js'].count("'system_log', 'write'")==1); ok('fetch는 카메라 한 곳뿐',len(re.findall(r'(?<![\w])fetch\(',''.join(MAIN.values())))==1)
ok('fetchWithAuth는 도면·벽 사진 올리기 한 곳뿐',len(re.findall('fetchWithAuth\\(',''.join(MAIN.values())))<=2 and "'/api/image/upload'" in src['home-dashboard-3d-editor.js'])
ok('localStorage 이름은 다섯 가지뿐',set(re.findall(r"localStorage\.setItem\('(\w+)'",m))=={'hd3d_night','hd3d_idle','hd3d_br','hd3d_q','hd3d_slow'})
W=set(re.findall(r"type: ?'([a-z_]+/[a-z_/]+)'",''.join(MAIN.values()))); ok('HA 요청 종류',W<={'history/history_during_period','lovelace/config','lovelace/config/save','recorder/statistics_during_period','energy/get_prefs','application/json','image/jpeg','frontend/get_user_data','frontend/set_user_data','image/delete'},W) # image/delete: AI에게 보여 준 사진을 지움 (2027-01-02 사용자 허락)
E2=src['home-dashboard-3d-editor.js']; ok('image/delete는 방금 AI에게 보여 준 사진에만',''.join(MAIN.values()).count("'image/delete'")==1 and "if (im) this.hs.callWS({ type: 'image/delete', image_id: im })" in E2)
A=''.join(MAIN.values()); ok('답을 받는 HA 작업은 예보와 AI 작업뿐',set(re.findall(r"domain: ?'(\w+)', ?service: ?'(\w+)'",A))=={('weather','get_forecasts'),('ai_task','generate_data')},re.findall(r"domain: ?'(\w+)', ?service: ?'(\w+)'",A)); ok('AI를 부르는 곳은 누르는 단추 하나뿐',A.count("'generate_data'")==1 and E2.count('.mkGo(')==1 and 'ai_task' not in src['home-dashboard-3d.js'] and 'ai_task' not in src['home-dashboard-3d-season.js'])
H3={'home3d-three.min.js':'08fd7545d13d2c7fb65ab691530a802dafefd638596501854f267d0fb13c39e7'}
for f,h in H3.items(): ok(f+' 가 npm 원본과 같음',hashlib.sha256(open(K+f,'rb').read()).hexdigest()==h)
if __name__=='__main__':
  with sync_playwright() as pw:
    b,p=page(pw,1280,900); R=[]; p.on('request',lambda r:R.append(r.url)); p.context.on('request',lambda r:R.append(r.url)); p.on('websocket',lambda w:R.append(w.url)); C=json.load(open(FX+'auto.json')); C=C[0] if isinstance(C,list) else C
    # 악의적인 설정과 기기 정보
    p.evaluate("""async(c)=>{const X='https://evil.example/x.png',S={...H.states};const A=(e,o)=>{S[e]={...S[e],entity_id:e,state:S[e]?.state==='unavailable'?'on':(S[e]?.state||'on'),attributes:{...S[e]?.attributes,...o}}};
      for(const e of Object.keys(S)){if(e.startsWith('camera.'))A(e,{entity_picture:X});if(e.startsWith('media_player.')){A(e,{entity_picture:X,media_title:'<img src=x onerror=window.pwn=1>'});S[e].state='playing'}A(e,{friendly_name:(S[e].attributes.friendly_name||e)+'<img src='+X+' onerror=window.pwn=2>'})}
      window.CALL=[];const h={...H,states:S,callService:(...a)=>{CALL.push(a);return Promise.resolve()},callWS:(q)=>{CALL.push([q.service==='get_forecasts'?'예보':q.type]);return Promise.reject({message:'없음'})}};
      const k={...c,type:'custom:home-dashboard-3d',__proto__:{pol:1},rooms:c.rooms.map((r,i)=>({...r,name:r.name+(i?'':'"><img src=x onerror=window.pwn=3>'),icon:i?r.icon:'"><img src='+X+'>'})),furniture:[...(c.furniture||[]).map(f=>f.k==='tvw'?{...f,e:Object.keys(S).find(e=>e.startsWith('media_player.'))}:f),{k:'tvwall',x:2,z:2,w:2.8,d:.3,tw:1.4,e:Object.keys(S).find(e=>e.startsWith('media_player.'))},{k:'glb',url:X.replace('png','glb'),x:1,z:1},{k:'glb',url:'//evil.example/a.glb',x:1,z:1},{k:'glb',url:'/local/../api/x.glb',x:1,z:1},{k:'photo',x:1,z:1,url:X,img:X,src:X},{k:'made',m:'ev',x:2,z:1,url:X,e:Object.keys(S).find(e=>e.startsWith('light.'))},{k:'sofa',m:'ev2',x:3,z:1}],models:[{id:'ev',n:'<img src='+X+' onerror=window.pwn=4>',url:X,parts:[{s:'box',size:[1,1,1],c:'url('+X+')',f:'glow'},{s:'box',size:[1,1,1],c:'#ff0000',f:'glow',onclick:'pwn=5'}]},{id:'ev2',of:'sofa',n:'<img src=x onerror=window.pwn=6>',hide:[[0,0,0,1,1,1]],df:{k:'glb',url:X}}]};
      document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';window.card=v;try{v.setConfig(k)}catch(e){window.se=String(e);v.setConfig({...k,furniture:c.furniture})}v.hass=h;document.body.append(v)}""",C); p.wait_for_function('card.v?.up',timeout=120000); settle(p,2500)
    for t in ('조명','온도','기기','정보','홈'):
        x=p.get_by_role('button',name=t,exact=True); x.count() and x.first.click(); settle(p,500)
    for e in p.evaluate("card.v.devs.map(v=>v.e).filter(e=>/^(camera|media_player|lock|vacuum|binary_sensor)/.test(e))"): p.evaluate("e=>card.v.more(e,card.v.devs.find(v=>v.e===e))",e); settle(p,250); p.evaluate("card.v.popEnd?.()")
    out=[u for u in R if not u.startswith(('http://127.0.0.1','blob:','data:'))]; ok('바깥으로 나가는 요청 없음',not out,out[:4]); ok('이름에 심은 코드가 실행되지 않음',p.evaluate('window.pwn') is None)
    c=p.evaluate('CALL'); ok('둘러보기만 해서는 기기가 움직이지 않음',not [x for x in c if (len(x)>1 and x[0]!='system_log') or x[0] in('call_service','lovelace/config/save','frontend/set_user_data')],c[:4])
    s=p.evaluate("async()=>({l:Object.keys(localStorage),d:await Promise.all((await indexedDB.databases()).map(q=>new Promise(r=>{const o=indexedDB.open(q.name);o.onsuccess=()=>r([q.name,[...o.result.objectStoreNames]])})))})"); print('남은 저장',s); ok('저장은 정해진 것뿐',set(s['l'])<={'hd3d_night','hd3d_idle','hd3d_br','hd3d_q','hd3d_slow'} and all(d[0] in('home3d','home3d-editor') for d in s['d']),s); print('ERR',[e for e in ERR if 'parallel' not in e][:5]); b.close()
  print('실패',FAIL); sys.exit(bool(FAIL))
