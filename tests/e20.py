import re
from e18 import *
import sys
FAIL=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,x if not c or x else ''); c or FAIL.append(n)
MOUNT="""async(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';v.setConfig({...c,type:'custom:home-dashboard-3d'});v.hass=H;document.body.append(v);window.card=v}"""
UP=lambda p:p.wait_for_function("card.v?.up",timeout=120000)
AUTO="""(names)=>{const o=ed.hs;ed.hs={...o,areas:Object.fromEntries(names.map((n,i)=>['z'+i,{name:n}]))};try{return ed.arMake(ed.arList())}finally{ed.hs=o}}"""
with sync_playwright() as pw:
    b,p=page(pw,1280,800); p.set_default_timeout(20000); p.evaluate("ed.setConfig({type:'custom:home-dashboard-3d',rooms:[],devices:[]})"); p.wait_for_timeout(600)
    p.get_by_role('button',name='자동으로 만들기').click(); p.get_by_text('다른 구조 더 보기').click(); p.get_by_text('방 이름만 보고').click(); p.get_by_role('button',name=re.compile('집 만들기')).click(); p.wait_for_function('out.length>0'); c=p.evaluate('out.at(-1)')
    print('── 1. 처음 쓰는 사람')
    for n,L in {'영어 이름':['Living Room','Kitchen','Bedroom','Bathroom','Entrance','Office'],'방 하나':['내 방'],'욕실만':['화장실'],'이상한 이름':['__proto__','constructor','"><img src=x onerror=window.pwn=1>','','   '],'같은 종류':['거실','2층 거실','가족실','주방','보조주방'],'25개':[f'방{i}' for i in range(25)]}.items():
        r=p.evaluate(AUTO,L); v=p.evaluate("c=>ed.vet(structuredClone(c)).er",r); ok(n,len(r['rooms'])>=len(L) and not v,(len(r['rooms']),len(r['walls']),v))
    p.evaluate("""()=>{window.saved=null;window.fail=1;document.body.innerHTML='';const W=H.callWS;H.callWS=async(q)=>{if(q.type==='lovelace/config')return {strategy:{type:'custom:home-dashboard-3d'}};if(q.type==='lovelace/config/save'){if(fail)throw new Error('시험 오류');saved=q.config;return}return W(q)};const v=document.createElement('home-dashboard-3d');v.setConfig({type:'custom:home-dashboard-3d',rooms:[],start:true});v.hass=H;document.body.append(v);window.st=v}""")
    p.wait_for_function("st.bE?.shadowRoot?.textContent.includes('자동으로')"); p.get_by_role('button',name='자동으로 만들기').click(); p.get_by_text('다른 구조 더 보기').click(); p.get_by_text('방 이름만 보고').click(); p.get_by_role('button',name=re.compile('집 만들기')).click(); p.wait_for_timeout(1500)
    ok('저장 실패 때 이유가 보임','시험 오류' in p.evaluate("st.textContent"),p.evaluate("st.bg?.lastChild?.textContent")); ok('저장 실패 뒤 다시 저장할 길',p.evaluate("st.bE.shadowRoot.textContent").count('집 고치기')>0)
    p.evaluate("()=>{fail=0;window.loc=0}"); B(p,'집 고치기'); p.wait_for_timeout(700); p.evaluate("()=>{const f=st.bE.done.bind(st.bE);f()}"); 
    try: p.wait_for_function("window.saved",timeout=4000); ok('다시 저장됨',True)
    except Exception as e: ok('다시 저장됨',p.evaluate("typeof saved")=='undefined',str(e)[:80])
    b.close()
    print('── 2. 기존 사용자')
    import yaml
    b,p=page(pw,1280,800); p.set_default_timeout(20000)
    for n,o in {'예시 집':yaml.safe_load(open(ROOT+'example.yaml')),'1.1 설정':json.load(open('/tmp/made.json')),'다른 집':json.load(open('/tmp/made.json'))}.items():
        o['type']='custom:home-dashboard-3d'; r=p.evaluate("""async c=>{ed.setConfig({type:'x',rooms:[]});ed.setConfig(structuredClone(c));await ed.open();await new Promise(r=>setTimeout(r,700));const a=ed.out(),k=['rooms','walls','windows','devices','furniture'].filter(k=>JSON.stringify(a[k]||[])!==JSON.stringify(c[k]||[]));ed.shut();return k}""",o); ok(n+' 열었다 저장해도 그대로',not r,r)
    old=yaml.safe_load(open(ROOT+'example.yaml')); old['devices']+=[{'e':'binary_sensor.d4','r':'bath','n':'욕실 문','p':[6.1,2.3,1]}]; old['furniture'][1]['e']='binary_sensor.d4'; old['info']['mart']=[{'e':'sensor.m1','n':'이마트'}]
    p.evaluate(MOUNT,old); UP(p); ok('문 센서가 두 번 나오지 않음',p.evaluate("card.v.devs.filter(v=>v.e==='binary_sensor.d4').length")==1); ok('넣어 둔 마트 카드 유지',p.evaluate("card.v.mart()?.L.length")==1); b.close()
    print('── 3. 장난·공격')
    b,p=page(pw,1280,800); p.set_default_timeout(20000); X='"><img src=x onerror=window.pwn=1>'
    bad=json.loads(json.dumps(c)); bad.update(touch=X,check='yes'); bad['windows'][0]=bad['windows'][0][:4]+[.9,[.5],None,{'e':X}]; bad['windows'][1]=bad['windows'][1][:4]+[.9,[.5],None,{'e':{'a':1}}]; bad['windows'][2]=bad['windows'][2][:4]+[.9,[.5],None,{'e':'lock.d1'}]; bad['devices']+=[{'e':'lock.d1','r':'room1','n':X,'p':[4,1,1]},{'e':'camera.none','r':'room1','n':X,'p':[4,1,1]}]
    p.evaluate(MOUNT,bad); UP(p); p.wait_for_timeout(500)
    for e in ('lock.d1','camera.none','binary_sensor.d4'): p.evaluate("n=>{const v=card.v,d=v.devs.find(x=>x.e===n);d&&v.more(d.e,d)}",e); p.wait_for_timeout(200); p.evaluate("card.v.popEnd()")
    ok('나쁜 설정 직접 넣어도 3D가 뜨고 스크립트 실행 안 됨',p.evaluate('window.pwn')is None); r=p.evaluate("c=>{const x=structuredClone(c),v=ed.vet(x);return [v.er,x.touch,x.check,x.windows[1][7]]}",bad); ok('붙여 넣기 검사가 걸러 냄',r[1] is None and r[2] is None,r)
    p.evaluate(MOUNT,c); UP(p); f="n=>{const v=card.v,d=v.devs.find(x=>x.e===n);v.more(d.e,d)}"; BT="t=>[...card.v.shadowRoot.querySelectorAll('.pp button')].find(b=>b.textContent.includes(t))"
    p.evaluate(f,'lock.d1'); p.wait_for_timeout(300); p.evaluate('calls.length=0'); L0=len([x for x in p.evaluate('calls')]); q=p.evaluate(f"()=>{{const r=({BT})('열기').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}}"); p.mouse.dblclick(*q); p.wait_for_timeout(200); ok('도어락: 빠르게 두 번 누른 실수로는 안 열림',not [x for x in p.evaluate('calls') if x[0]=='lock'],p.evaluate('calls'))
    p.evaluate("card.v.popEnd()"); p.evaluate("()=>{calls.length=0;const v=card.v;v.rp={t:Date.now()};v.call('lock','unlock',{},'lock.d1')}"); ok('되돌려보기 중에는 안 열림',not [x for x in p.evaluate('calls') if x[0]=='lock']); p.evaluate("card.v.rp=null")
    p.evaluate("()=>{document.body.innerHTML='<div id=r></div>';document.getElementById('r').append(ed);ed.hass=H;ed.setConfig({type:'x',rooms:[]})}"); p.evaluate("c=>ed.setConfig(c)",c); B(p,'집 고치기'); p.wait_for_timeout(500); B(p,'3D로 보기'); p.wait_for_function('ed.v3?.v?.up',timeout=120000); p.evaluate("calls.length=0;ed.v3.v.call('lock','unlock',{},'lock.d1')"); ok('편집 미리보기에서 안 열림',not p.evaluate('calls.length')); b.close()
    print('── 4. 고장 상황')
    b,p=page(pw,1280,800); p.set_default_timeout(20000); p.evaluate(MOUNT,c); UP(p); p.evaluate("()=>{window.S=(e,s,a)=>{const q={...H.states};s==null?delete q[e]:q[e]={...q[e],state:s,attributes:{...q[e].attributes,...a}};H={...H,states:q};card.hass=H}}")
    T0=lambda:p.evaluate("card.v.shadowRoot.querySelector('.cv0')?.textContent")
    p.evaluate("()=>{window.loadCardHelpers=async()=>{throw 1}}"); p.evaluate("S('camera.c1','unavailable')"); p.evaluate(f,'camera.c1'); p.wait_for_timeout(300); ok('카메라 끊김 안내','끊겨' in T0(),T0()); p.evaluate("S('camera.c1','idle')"); p.wait_for_timeout(600); ok('카메라 돌아오면 다시 시도','끊겨' not in T0(),T0()); p.evaluate('card.v.popEnd()')
    p.evaluate("S('lock.d1','jammed')"); p.evaluate(f,'lock.d1'); p.wait_for_timeout(200); ok('도어락 걸림 표시','걸림' in p.evaluate("card.v.shadowRoot.querySelector('.pp').textContent")); p.evaluate("S('lock.d1','unavailable')"); p.wait_for_timeout(200); ok('끊긴 도어락은 못 누름',p.evaluate(f"({BT})('열기').disabled")); p.evaluate("S('lock.d1','unknown')"); p.wait_for_timeout(100); t=p.evaluate("card.v.shadowRoot.querySelector('.pp').textContent"); ok('상태를 모르면 잠겼다고 하지 않음','알 수 없음' in t,t[:60]); p.evaluate('card.v.popEnd()')
    p.evaluate("S('lock.d1','locked',{code_format:'^\\\\d+$'})"); p.evaluate("calls.length=0;window.mi=0;card.addEventListener('hass-more-info',()=>mi++)"); p.evaluate(f,'lock.d1'); p.wait_for_timeout(200); p.evaluate(f"({BT})('열기').click()"); p.wait_for_timeout(50); ok('비밀번호가 필요하면 HA 창을 엶',p.evaluate('mi')==1 and not p.evaluate("calls.filter(c=>c[0]!=='system_log').length")); p.evaluate('card.v.popEnd()')
    p.evaluate("S('binary_sensor.w1',null);S('lock.d1',null)"); p.wait_for_timeout(300); ok('HA에서 지운 기기도 화면 안 깨짐',p.evaluate("!!card.v.up")); print('   오류 기록',[e for e in ERR if 'PAGE' in e][:3]); b.close()
    print('── 5. 폰과 큰 집')
    for mode in (None,'3d'):
        b,p=page(pw,390,780,True); p.set_default_timeout(20000); p.evaluate(MOUNT,{**c,**({'touch':mode} if mode else {})}); UP(p); p.wait_for_timeout(1200); k=p.context.new_cdp_session(p); tp=lambda t,L:k.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':n} for n,(x,y) in enumerate(L)]})
        G=lambda:p.evaluate("(({x,z,th,ph,r})=>[x,z,th,ph,r].map(v=>+v.toFixed(3)))(card.v.goal)")
        def go(A,D,n=10):
            g=G(); tp('touchStart',A); 
            for i in range(1,n+1): tp('touchMove',[(a[0]+d[0]*i,a[1]+d[1]*i) for a,d in zip(A,D)]); p.wait_for_timeout(25)
            tp('touchEnd',[]); p.wait_for_timeout(150); h=G(); return {'이동':abs(h[0]-g[0])+abs(h[1]-g[1])>.05,'돌림':abs(h[2]-g[2])+abs(h[3]-g[3])>.05,'확대':abs(h[4]-g[4])>.5}
        p.evaluate("card.v.goal.r=12;card.v.dirty()"); p.wait_for_timeout(600); y=150; r1=go([(150,y)],[(7,4)]); r2=go([(120,y),(220,y)],[(7,0),(7,0)]); r3=go([(150,y),(200,y)],[(-6,0),(6,0)]); n='3D 앱처럼' if mode else '지도처럼'
        ok(n+' 한 손가락',r1['돌림']==bool(mode) and r1['이동']!=bool(mode),r1); ok(n+' 두 손가락',r2['이동']==bool(mode) and r2['돌림']!=bool(mode),r2); ok(n+' 벌리기',r3['확대'] and not r3['돌림'],r3)
        if mode: p.screenshot(path='/tmp/v5.png')
        b.close()
        b,p=page(pw,390,780,True); p.set_default_timeout(20000); p.evaluate("c=>ed.setConfig(c)",{**c,**({'touch':mode} if mode else {})}); B(p,'집 고치기'); p.wait_for_timeout(800); T(p,'문·창문'); B(p,'입체'); p.wait_for_timeout(200); hint=p.evaluate('ed.hE.textContent'); k=p.context.new_cdp_session(p); M="(()=>{const a=ed.pt({clientX:0,clientY:300}),b=ed.pt({clientX:100,clientY:300});return +Math.atan2(b[1]-a[1],b[0]-a[0]).toFixed(2)})()"; a0=p.evaluate(M); tp('touchStart',[(40,170)]); [tp('touchMove',[(40+n2*10,170)]) for n2 in range(1,9)]; tp('touchEnd',[]); a1=p.evaluate(M); tp('touchStart',[(120,200),(220,200)]); [tp('touchMove',[(120+n2*10,200),(220+n2*10,200)]) for n2 in range(1,9)]; tp('touchEnd',[]); a2=p.evaluate(M); ok(n+' 입체 보기도 같음',((a0!=a1) and (a1==a2)) if mode else ((a0==a1) and (a1!=a2)),(a0,a1,a2,hint)); 
        T(p,'화면'); p.wait_for_timeout(300); B(p,'조작'); p.wait_for_timeout(200); p.screenshot(path='/tmp/v6.png'); v=p.get_by_label('터치 조작 (폰, 태블릿)').input_value(); ok(n+' 설정 화면 표시',v==(mode or '')); b.close()
    b,p=page(pw,1280,800); p.set_default_timeout(30000)
    big=p.evaluate("""()=>{const A={},E={},S={...ed.hs.states};for(let i=0;i<18;i++){A['r'+i]={name:['거실','주방','현관','욕실','화장실','드레스룸','베란다'][i]||'방 '+i};for(let k=0;k<20;k++){const D=['light','light','light','climate','cover','fan','media_player','binary_sensor','light','humidifier'][k%10],e=D+'.b'+i+'_'+k;S[e]={entity_id:e,state:'off',attributes:{friendly_name:'기기 '+k,...(D==='binary_sensor'?{device_class:k<10?'door':'window'}:{})},last_changed:'2026-12-28T10:00:00Z'};E[e]={entity_id:e,area_id:'r'+i}}}H={...H,areas:A,entities:E,states:S};ed.hass=H;const t=performance.now(),c=ed.arMake(ed.arList().map(x=>({...x,on:true})));return {c,ms:performance.now()-t}}"""); ok('방 18개 기기 360개 집 만들기 1초 안',big['ms']<1000,f"{big['ms']:.0f}ms 기기 {len(big['c']['devices'])}개"); 
    import time; t=time.time(); p.evaluate(MOUNT,big['c']); UP(p); print('   큰 집 3D 여는 데',round(time.time()-t,1),'초 (그래픽 카드 없는 시험 환경)'); p.wait_for_timeout(1500); p.screenshot(path='/tmp/v7.png'); print('   오류',[e for e in ERR if 'parallel' not in e][:4]); b.close()
print('실패',FAIL)
