"""큰 집(방 30, 가구 300), 권한이 없거나 hass가 늦게 오는 사람, 틀린 설정, 안내서에 적힌 가구 이름"""
from et import *
import time
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,draw=False); p.set_default_timeout(20000)
    # 안내서의 {k: 이름}이 카드가 그릴 줄 아는 가구인지. 가구가 아닌 k(정보 탭의 일·줄)는 뺌
    r=p.evaluate("""async()=>{const g=await import('./hacsfiles/home-dashboard-3d/home-dashboard-3d-guide.js'),a=await import('./hacsfiles/home-dashboard-3d/home-dashboard-3d-assets.js'),t=await (await fetch('/hacsfiles/home-dashboard-3d/home-dashboard-3d-editor.js')).text(),K=new Set([...a.ITEMS.map(q=>q[1].split('#')[0]),...t.match(/const EK = new Set\\('([^']+)'/)[1].split(' '),...t.match(/const DECO = '([^']+)'/)[1].split(' ')/* 계절 장식 */]),L=[...(g.GUIDE+g.EXAMPLE).matchAll(/\\{k: ([a-zA-Z0-9]+)/g)].map(m=>m[1]);return [L.length,L.filter(k=>!K.has(k)&&!/^(plug|lg|vac|pct|ver|upd|bk|up|on|season|btn)$/.test(k))]}"""); ok('안내서와 예시의 가구 이름은 모두 카드가 아는 것',r[0]>200 and not r[1],r)
    rooms=[{'id':f'r{i}','name':f'방{i}','rects':[[ (i%6)*4,(i//6)*4,(i%6)*4+4,(i//6)*4+4]]} for i in range(30)]
    fk=p.evaluate("async()=>(await import('./hacsfiles/home-dashboard-3d/home-dashboard-3d-assets.js')).ITEMS.map(q=>[q[1].split('#')[0],q[3]])")
    fur=[{'k':fk[i%len(fk)][0],**fk[i%len(fk)][1],'x':(i%24)+.5,'z':(i//24)*1.2+.5} for i in range(300)]
    big={'type':'custom:home-dashboard-3d','rooms':rooms,'walls':[],'windows':[],'furniture':fur,'devices':[{'e':'light.living','r':'r1','n':'a','p':[5,1]}]}
    t=time.time(); p.evaluate("c=>{ed.setConfig(c)}",big); B(p,'집 고치기'); p.wait_for_function("ed.mp.querySelector('svg')?.childNodes.length>5"); r=p.evaluate('[ed.d.rooms.length,ed.d.furniture.length]'); ok('큰 집도 편집 화면이 바로 열림 (10초 안)',r==[30,300] and time.time()-t<10,(r,time.time()-t))
    ms=p.evaluate("()=>{const t=performance.now();for(let i=0;i<10;i++)ed.draw();return (performance.now()-t)/10}"); ok('큰 집도 끌 때 끊기지 않게 다시 그림 (100ms 안)',ms<100,ms); T(p,'가구'); B(p,'3D로 보기'); r=1
    try: p.wait_for_function("ed.v3?.v?.up",timeout=90000)
    except Exception as e: r=0
    ok('큰 집도 3D로 뜨고 가구가 빠지지 않음',r and p.evaluate('ed.v3.v.c.furniture.length')==300); p.evaluate('ed.shut()')
    c=json.load(open(FX+'made.json'))
    for n,h in (('hass가 늦게 옴','null'),('관리자가 아닌 사람','{...H,user:{is_admin:false}}'),('구역·기기 목록이 없는 HA',"{states:H.states,callWS:H.callWS,callService:H.callService,language:'ko',locale:{language:'ko'}}")):
        r=p.evaluate("""async([c,n,h])=>{const L=eval('('+h+')'),e=document.createElement('home-dashboard-3d');document.body.innerHTML='<div id=q style="width:1100px;height:700px"></div>';e.setConfig({...c,face:170+n.length});if(L)e.hass=L;q.append(e);await __h3d.wait(L?0:900);const early=!!e.v?.S?.textContent;if(!L)e.hass=H;const t=performance.now();while(!e.v?.up&&performance.now()-t<40000*__h3d.F)await __h3d.wait(200);e.v.goTab('info');await __h3d.wait(500);return [!!e.v.up,e.v.devs.length,!!e.v.S.querySelector('[data-fx]')]}""",[c,n,h]); ok(n+': 카드가 뜨고 기기가 다 나옴',r[0] and r[1]==9,r)
        if '관리자' in n: ok('관리자가 아니면 집 고치기 단추가 없음',r[2] is False,r)
    for n,c in [('rooms 없음',{}),('rooms가 글자',{'rooms':'a'}),('rooms가 null',{'rooms':None})]:
        r=p.evaluate("c=>{const e=document.createElement('home-dashboard-3d');try{e.setConfig(c);return ''}catch(x){return x.message}}",c); ok(n+': 까닭을 알려 주는 오류','rooms' in r and '필요' in r,r)
    r=p.evaluate("()=>{const e=document.createElement('home-dashboard-3d');try{e.setConfig({rooms:[]});e.hass=H;document.body.append(e);return e.textContent}catch(x){return x.message}}"); ok('방이 하나도 없으면 무엇을 할지 알려 줌','그린 집이 없습니다' in r and '편집' in r,r); b.close()
E_=[e for e in ERR if 'parallel' not in e]; ok('콘솔 오류 없음',not E_,E_[:4])
print('실패',bad); sys.exit(bool(bad))
