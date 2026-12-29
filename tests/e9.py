# 관리자가 아닌 사람, hass 없음, 큰 집, 저장 뒤 다시 열기, 폰
from et import *
import time,copy
with sync_playwright() as pw:
    b,p=page(pw)
    print('지시서 예시 모든 가구 이름', p.evaluate("""async()=>{const g=await import('./hacsfiles/home-dashboard-3d/home-dashboard-3d-guide.js'),a=await import('./hacsfiles/home-dashboard-3d/home-dashboard-3d-assets.js');const K=new Set(a.ITEMS.map(q=>q[1].split('#')[0]));return [...g.GUIDE.matchAll(/k: ([a-zA-Z0-9]+)/g)].map(m=>m[1]).filter(k=>!K.has(k))}"""))
    rooms=[{'id':f'r{i}','name':f'방{i}','rects':[[ (i%6)*4,(i//6)*4,(i%6)*4+4,(i//6)*4+4]]} for i in range(30)]
    fk=p.evaluate("async()=>(await import('./hacsfiles/home-dashboard-3d/home-dashboard-3d-assets.js')).ITEMS.map(q=>[q[1].split('#')[0],q[3]])")
    fur=[{'k':fk[i%len(fk)][0],**fk[i%len(fk)][1],'x':(i%24)+.5,'z':(i//24)*1.2+.5} for i in range(300)]
    big={'type':'custom:home-dashboard-3d','rooms':rooms,'walls':[],'windows':[],'furniture':fur,'devices':[{'e':'light.living','r':'r1','n':'a','p':[5,1]}]}
    t=time.time(); p.evaluate("c=>{ed.setConfig(c)}",big); B(p,'집 고치기'); p.wait_for_timeout(300); print('큰 집 열기',round(time.time()-t,1)); 
    ms=p.evaluate("()=>{const t=performance.now();for(let i=0;i<10;i++)ed.draw();return (performance.now()-t)/10}"); print('다시 그리기 ms',round(ms,1)); T(p,'가구'); t=time.time(); B(p,'3D로 보기'); p.wait_for_function("(ed.v3?.v||ed.v3)?.upT>0||performance.now()>90000",timeout=90000); print('3D',round(time.time()-t,1)); p.evaluate('ed.shut()')
    p.evaluate("""async()=>{for(const [n,h] of [['hass 늦음',null],['권한 없음',{...H,user:{is_admin:false}}],['areas 없음',{states:H.states,callWS:H.callWS,callService:H.callService,language:'ko',locale:{language:'ko'}}]]){const e=document.createElement('home-dashboard-3d');try{e.setConfig(C0||ed.c);document.body.append(e);if(h)e.hass=h;await new Promise(r=>setTimeout(r,1500));console.log('ok '+n)}catch(x){console.error(n+x)}e.remove()}}""")
    for n,c in [('rooms 없음',{}),('null',None),('rooms 문자','{"rooms":"a"}')]:
        print(n,p.evaluate("c=>{const e=document.createElement('home-dashboard-3d');try{e.setConfig(typeof c=='string'?JSON.parse(c):c);document.body.append(e);e.hass=H;return 'ok'}catch(x){return x.message}}",c))
    p.wait_for_timeout(1500); print('ERR',list(dict.fromkeys(ERR))); b.close()
