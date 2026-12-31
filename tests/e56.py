"""7차 감사: 일이 겹치는 순간(누르는 중 다른 조명이 살아남, 켜는 중 길게 누름, 다시 이어질 때의 기록 요청, 떠난 화면에서 온 답, 높이가 다른 두 카드, 사진을 올리는 중 닫기),
   HA의 시간대, 말없이 바뀌는 설정, 편집 화면의 맞물린 세모·방 자리·경첩·백업"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:900]); c or bad.append(n)
T_='custom:home-dashboard-3d'; BASE={'type':T_,'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}]}
MK="""([c,S,k])=>{for(const s of S)H.states[s.entity_id]=s;H.states={...H.states};k||window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig(structuredClone(c));v.hass={...H};document.body.append(v);return 1}"""
SET="(L)=>{const v=cw.v,s={...v.h.states};for(const q of L)s[q.entity_id]=q;v.hass={...v.h,states:s}}"
st=lambda e,s,**a:{'entity_id':e,'state':s,'attributes':a,'last_changed':'2026-01-01T00:00:00+00:00'}
DIM=dict(supported_color_modes=['brightness'],color_mode='brightness',brightness=128)
with sync_playwright() as pw:
    b,p=page(pw,1100,800,draw=False); mk=lambda c,S=[],k=0:(p.evaluate(MK,[c,S,k]),p.wait_for_function("cw.v?.up"),settle(p,300))
    # 1. 한 조명을 밀고 있는 동안 다른 조명이 살아남: 밀던 것은 그대로, 살아난 칸만 바뀜
    L={**BASE,'devices':[{'e':'light.a','r':'a','n':'가','p':[1,1]},{'e':'light.b','r':'a','n':'나','p':[2,1]}]}; mk(L,[st('light.a','on',**DIM),st('light.b','unavailable')]); p.evaluate("cw.v.pick('a')"); settle(p,600)
    TILE="(n)=>[...cw.v.bd.querySelectorAll('.cl')].find(x=>x.querySelector('b').textContent===n)"
    q=p.evaluate("()=>{const r=("+TILE+")('가').getBoundingClientRect();window.T0=("+TILE+")('가');window.N0=cw.v.ctls.length;window.T1=("+TILE+")('나');return [r.x,r.y,r.width,r.height]}")
    p.evaluate("calls.length=0"); y=q[1]+q[3]/2; p.mouse.move(q[0]+q[2]*.5,y); p.mouse.down(); p.mouse.move(q[0]+q[2]*.6,y,steps=3); p.mouse.move(q[0]+q[2]*.8,y,steps=3); p.evaluate(SET,[st('light.b','on',**DIM)]); settle(p,200); r=p.evaluate("()=>[T0.isConnected,("+TILE+")('가')===T0,("+TILE+")('나')!==T1,("+TILE+")('나').classList.contains('sp'),!!T0.sl,cw.v.ctls.length===N0]"); p.mouse.up(); settle(p,300)
    ok('밀고 있는 조명의 칸은 그대로이고 살아난 조명의 칸만 새로 만듦',r==[True]*6,r); r=calls(p); ok('밀던 밝기가 그대로 나감',len(r)==1 and 'light.a' in r[0] and 'brightness_pct' in r[0],r)
    # 2. 켜는 명령을 보내고 답을 기다리는 동안의 길게 누르기: 고리가 보여 주는 방향과 실제로 나갈 명령이 같음
    c={**BASE,'devices':[{'e':'switch.s','r':'a','n':'콘센트','p':[1,1],'confirm':True}]}; mk(c,[st('switch.s','off')]); r=p.evaluate("()=>{const v=cw.v,d=v.devs[0],g=v.guard(d),f=()=>{const q=g();return q&&q.on};const L=[f()];v.call('switch','turn_on',{},'switch.s');L.push(f());calls.length=0;v.act(d,true);L.push(calls.map(c=>c[1]||c.service));return L}")
    ok('켜지는 중에 길게 누르면 끄기로 보이고 끄기가 나감',r[0]==True and r[1]==False and r[2]==['turn_off'],r)
    # 3. 다시 이어지는 순간의 기록 요청: 옛 요청의 실패와 답은 버림
    D={**BASE,'devices':[],'info':{'jobs':[{'k':'plug','e':'switch.p','n':'세탁기','w':'sensor.w','est':60}],'alert':{'doors':[{'e':'binary_sensor.d','n':'현관','min':5}]}}}; mk(D,[st('switch.p','on'),st('sensor.w','0',unit_of_measurement='W'),st('binary_sensor.d','on')]); settle(p,1500)
    r=p.evaluate("""async()=>{const v=cw.v,W=[],B=[],o=v.bad;v.bad=(...a)=>B.push(a[0]);const n=Date.now()/1000;v.h={...v.h,callWS:()=>new Promise((a,b)=>W.push([a,b]))};const p1=v.past(),p2=v.past();W[0][1](new Error('x'));await p1;const t=v.paT;W[1][0]({'sensor.w':[{s:'500',lu:n-600}]});await p2;const a=Object.keys(v.wl['sensor.w']||{}).length;
      const p3=v.past(),p4=v.past();W[3][0]({'sensor.w':[{s:'500',lu:n-300}]});await p4;const s=JSON.stringify(v.wl);W[2][0]({'sensor.w':[]});await p3;const same=s===JSON.stringify(v.wl);
      const p5=v.past();v.teardown();v.wl={x:1};W[4][0]({'sensor.w':[{s:'500',lu:n}]});await p5;const left=JSON.stringify(v.wl);v.bad=o;return [B.length,a>0,same,left]}"""); ok('앞서 보낸 기록 요청의 실패와 늦은 답, 치운 화면에 온 답은 버림',r==[0,True,True,'{"x":1}'],r)
    # 단위를 모르는 동안에는 읽지 않고, 센서가 살아나면 다시 물음
    mk(D,[st('sensor.w','unavailable')]); settle(p,1500); r=p.evaluate("async()=>{const v=cw.v;let n=0;v.h={...v.h,callWS:async()=>{n++;return {'sensor.w':[{s:'1.5',lu:Date.now()/1000-600}]}}};await v.past();const a=Object.keys(v.wl['sensor.w']).length,s={...v.h.states,'sensor.w':{...v.h.states['sensor.w'],state:'1.5',attributes:{unit_of_measurement:'kW'}}};n=0;v.hass={...v.h,states:s};await new Promise(r=>setTimeout(r,50));return [a,n,!!v.wl['sensor.w'].start]}"); ok('전력 센서가 끊겨 단위를 모르면 미뤘다가, 살아나면 다시 읽음',r==[0,1,True],r)
    # 문이 그사이 닫혔다 다시 열렸으면 기록의 옛 시각을 쓰지 않음
    r=p.evaluate("async()=>{const v=cw.v;let g;v.h={...v.h,callWS:()=>new Promise(a=>g=a)};v.dO={};const q=v.past(),o=v.h.states['binary_sensor.d'];v.h={...v.h,states:{...v.h.states,'binary_sensor.d':{...o,last_changed:new Date().toISOString()}}};g({'binary_sensor.d':[{s:'on',lc:Date.now()/1000-9000}]});await q;return Date.now()-(v.dO['binary_sensor.d']??Date.now())}"); ok('묻는 사이 다시 열린 문에 옛 시각을 넣지 않음',r<60000,r)
    # 4. 치운 화면의 예약은 하나도 돌지 않고, 다시 띄우면 다시 걸림
    r=p.evaluate("async()=>{const v=cw.v;let n=0,m=0;v.late(()=>n++,30);v.every(()=>n++,30);v.teardown();await new Promise(r=>setTimeout(r,150));v.late(()=>m++,10);await new Promise(r=>setTimeout(r,60));return [n,m,v.cdT,v.cvI,v.csT,v.cmI,v.snT]}"); ok('치운 화면의 예약은 돌지 않고 새로 건 것은 돎',r==[0,1,0,0,0,0,0],r)
    # 5. 높이가 다른 두 카드를 함께 만들기
    p.evaluate("()=>{cw.remove();delete window.cw}"); F=[{'k':'pillar','x':1,'z':1},{'k':'fan','x':3,'z':2}]; W={'walls':[[0,-.1,5,0]]}
    p.evaluate(MK,[{**BASE,**W,'height':2.3,'furniture':F},[],1]); p.evaluate("window.c1=cw"); p.evaluate(MK,[{**BASE,**W,'height':3.4,'furniture':F},[],1]); p.wait_for_function("c1.v?.up&&cw.v?.up"); r=p.evaluate("()=>[c1,cw].map(c=>[Math.round(Math.max(...c.v.bx.map(q=>q[4]))*10)/10,Math.round(Math.max(...c.v.sc.children.flatMap(o=>{o.geometry?.computeBoundingBox();const b=o.geometry?.boundingBox;return b&&!o.userData.dyn&&Number.isFinite(b.max.y)?[b.max.y+o.position.y]:[]}))*10)/10])"); p.evaluate("()=>c1.remove()")
    ok('함께 만들어도 저마다 자기 천장 높이',r[0][0]==2.3 and r[1][0]==3.4 and r[0][1]<2.7 and r[1][1]>=3.4,r)
    # 6. 날짜와 시각은 HA의 시간대로 (보는 기기의 시간대와 상관없음)
    TZ="(z)=>{const v=cw.v;v.hass={...v.h,config:{...v.h.config,time_zone:z}};v.h.states['sensor.bk']={entity_id:'sensor.bk',state:'2026-06-10T10:30:00+00:00',attributes:{}};return v.sysRow({k:'bk',e:'sensor.bk',n:'백업'}).s}"
    mk({**BASE,'info':{'sys':[{'t':'HA','r':[{'k':'bk','e':'sensor.bk','n':'백업'}]}]}},[st('sensor.bk','2026-06-10T10:30:00+00:00')]); r=[p.evaluate(TZ,z) for z in ('Pacific/Kiritimati','Pacific/Pago_Pago','Asia/Seoul')]; ok('시각을 HA의 시간대로 보여 줌',r==['6월 11일 00:30','6월 9일 23:30','6월 10일 19:30'],r)
    # 7. 재질과 보관 그림의 열쇠: 결과를 바꾸는 값이 다르면 따로
    r=p.evaluate("()=>{const v=cw.v,m=(o)=>v.mat('a','#aabbcc',o);return [m({r:.5})===m({r:.5}),m({r:.5,a:.4})!==m({r:.5}),m({r:.5,side:2})!==m({r:.5}),m({r:.5,cut:.5})!==m({r:.5})]}"); ok('투명도·양면·잘라 내기가 다른 재질은 따로 만듦',all(r),r)
    S0=p.evaluate("cw.v.sig()"); mk({**BASE,'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4.5]]}]}); S1=p.evaluate("cw.v.sig()"); mk({**BASE}); ok('집 모양이 바뀌면 보관해 둔 그림을 쓰지 않음',S0!=S1,(S0,S1))
    # 8. 화면을 떠남: 팝업과 밀던 표시가 남지 않음, 떨어져 있는 동안 온 상태는 받아만 두었다가 돌아오면 그림
    mk({**BASE,'devices':[{'e':'light.a','r':'a','n':'가','p':[1,1]}]},[st('light.a','on',**DIM)]); r=p.evaluate("async()=>{const v=cw.v,d=v.devs[0];v.more('light.a',d);const a=!!v.pop,P=cw.parentNode;P.removeChild(cw);const b=!!v.pop;let n=0;const o=v.sync;v.sync=function(...x){n++;return o.apply(this,x)};v.hass={...v.h,states:{...v.h.states,'light.a':{...v.h.states['light.a'],state:'off'}}};const m=n;P.append(cw);return [a,b,m,n>0,v.st('light.a').state]}"); ok('떠나면 팝업을 닫고, 돌아오면 그사이의 상태를 그림',r==[True,False,0,True,'off'],r)
    mk({**BASE,'devices':[{'e':'light.a','r':'a','n':'가','p':[1,1]}]},[st('light.a','on',**DIM)]); r=p.evaluate("()=>{const v=cw.v,d=v.devs[0],el=document.createElement('button');el.setPointerCapture=()=>{};v.S.append(el);v.swipe({pointerId:1,clientX:50,clientY:50},{v:d,el},50);const a=v.S.querySelectorAll('.vb').length;const P=cw.parentNode;P.removeChild(cw);P.append(cw);const b=v.S.querySelectorAll('.vb').length;el.remove();return [a,b,v.swX]}"); ok('밀던 중에 화면을 떠나도 밝기 표시가 남지 않음',r==[1,0,None],r)
    # 9. 하나씩: 상태가 글자인 기기, 화씨를 쓰는 집의 온도 한계, 방향을 안 쓴 문, 다시 가르는 카메라
    r=p.evaluate("()=>{const v=cw.v;v.h={...v.h,config:{...v.h.config,unit_system:{temperature:'°F'}},states:{...v.h.states,'climate.f':{entity_id:'climate.f',state:'heat',attributes:{temperature:70,hvac_modes:['off','heat'],supported_features:1}}}};v.devs.push({e:'climate.f',d:'climate',r:'a',n:'난방',p:[1,1]});v.more('climate.f',v.devs.at(-1));const i=v.pop.el.querySelector('input[type=range]');const o=i?[+i.min,+i.max]:v.pop.el.innerText;v.popEnd();return o}"); ok('화씨를 쓰는 집에서 한계를 안 알려 주는 난방',isinstance(r,str) and '70' in r or r==[45,86],r)
    ERR.clear(); mk({**BASE,'furniture':[{'k':'leaf','x':2,'z':0,'o':[1.6,-.05,2.4,.05]}]}); r=p.evaluate("()=>{let n=0;cw.v.sc.traverse(o=>{if([...o.matrixWorld.elements,...o.position.toArray()].some(x=>!Number.isFinite(x)))n++});return n}"); ok('경첩 방향을 안 쓴 문도 제대로 그려짐',r==0 and not [e for e in ERR if 'PAGE' in e or 'NaN' in e],(r,ERR[:2]))
    cam={**BASE,'devices':[{'e':'camera.c','r':'a','n':'문 앞','p':[1,1]}]}; p.evaluate("()=>{H.entities={...H.entities,'camera.c':{entity_id:'camera.c',device_id:'d1'},'sensor.cb':{entity_id:'sensor.cb',device_id:'d1'}}}"); mk(cam,[st('camera.c','idle')]); a=p.evaluate("cw.v.camM.get('camera.c').mode"); p.evaluate(SET,[st('sensor.cb','80',device_class='battery')]); r=[a,p.evaluate("cw.v.camM.get('camera.c').mode")]; ok('배터리 센서의 상태가 늦게 와도 배터리 카메라로 가름',r==['home','event'],r)
    # 실제 화면 밝기: 아침에 올리는 명령이 안 먹혀 낮은 채로 다시 대기 화면에 들어가도, 원래 밝기를 잃지 않음. 그사이 직접 바꾼 밝기는 새 원래 밝기
    r=p.evaluate("()=>{const v=cw.v,L=[];const o=[v.brDev,v.brNow,v.brP,v.brSend];for(const by of [5,40]){let P=null,now=80;Object.assign(v,{brDev:()=>({n:'x',b:'y',night:5}),brNow:()=>now,brP:(x)=>{if(x===undefined)return P;P=x&&JSON.parse(JSON.stringify(x));return true},brSend:()=>{}});const el=document.createElement('i'),s={el,nt:true};v.brDim(s);now=5;s.nt=false;v.brDim(s);now=by;const s2={el,nt:true};v.brDim(s2);L.push(s2.b0)}[v.brDev,v.brNow,v.brP,v.brSend]=o;return L}"); ok('밝기를 되돌리지 못한 채 다시 어두워져도 원래 밝기를 기억함',r==[80,40],r)
    # 상태가 글자인 기기: 쉬는 것을 "작동 중"이라고 하지 않음
    r=p.evaluate("()=>{const v=cw.v,L=[];v.devs.push({e:'sensor.txt',d:'sensor',r:'a',n:'냉장고',p:[1,1],txt:[['냉장','sensor.t1']]});for(const s of ['idle','standby','running']){v.h={...v.h,states:{...v.h.states,'sensor.txt':{entity_id:'sensor.txt',state:s,attributes:{}},'sensor.t1':{entity_id:'sensor.t1',state:'3',attributes:{}}}};v.more('sensor.txt',v.devs.at(-1));L.push(v.pop.stat()[0]);v.popEnd()}return L}"); ok('쉬는 기기를 작동 중이라고 하지 않음','작동 중' not in r[:2] and r[2]=='작동 중',r)
    p.evaluate("()=>cw.remove()")
    # 10. 말없이 바뀌는 설정이 없음: 달라진 것은 모두 알림
    V="(c)=>{const r=ed.vet(c);return {er:r.er,wa:r.wa.filter(t=>!t.startsWith('HA에 없는')),c:r.c}}"
    def w(x,**k): return p.evaluate(V,{**BASE,**x})
    for n,x,s in (('따옴표로 쓴 큰 숫자',{'height':'9'},'height'),('등 자리 가운데 틀린 것',{'devices':[{'e':'light.a','r':'a','pts':[[1,1],['x',2]]}]},'pts'),('기기 높이가 글자',{'devices':[{'e':'light.a','r':'a','p':[1,1,'높이']}]},'p에'),('여러 센서 가운데 틀린 것',{'devices':[{'e':'light.a','r':'a','any':{'a':'light.b','b':'틀림'}}]},'any'),('방 네모의 바닥 높이',{'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4,None,7]]}]},'rects'),('점검에서 뺄 한글 이름',{'info':{'check':{'skip':['한글','abc']}}},'skip'),('가구의 잔 속성',{'furniture':[{'k':'sofa','x':1,'z':1,'qq':99}]},'qq')):
        r=w(x); ok(f'알림: {n}',len(r['wa'])==1 and s in r['wa'][0],(r['er'],r['wa']))
    r=w({'windows':[[1,-.1,3,.1,None,[.5]]]}); ok('높이를 null로 쓴 창은 안 쓴 창과 같음',r['c']['windows'][0][4]==.06 and not r['wa'],r); r=w({'info':{'air':{'a':{'co':'sensor.x'}}},'devices':[{'e':'light.a','r':'a','p':['1.5',2]}]}); ok('뜻이 그대로인 것(옛 이름, 따옴표 숫자)은 알리지 않음',r['wa']==[] and r['er']==[],r)
    # 11. 편집 화면
    OP="async(c)=>{ed.dg&&ed.shut();out.length=0;ed.c=null;ed.setConfig(structuredClone(c));ed.hass=H;await ed.open();await __h3d.wait(200)}"
    A={**BASE,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4,None,0,{'se':[1.5,1.5]}]]},{'id':'b','name':'창고','rects':[[2.5,2.5,4,4,None,0,{'nw':[1.5,1.5]}]]}]}
    p.evaluate(OP,A); r=p.evaluate("()=>{const d=ed.d,q=d.rooms[0].rects[0];ed.edit(()=>{const O=d.rooms.map(k=>structuredClone(k.rects));q[2]=4.5;ed.sized({t:'room',i:0,n:0},O)},true);return ed.d.rooms.map(k=>k.rects[0].slice(0,4))}"); ok('모서리를 자른 방의 변을 옮기면 맞물린 세모 방도 따라감',r==[[0,0,4.5,4],[3,2.5,4.5,4]],r)
    Fc={**BASE,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4],[4,0,6,2]],'focus':[[0,0,4,4],[4,0,6,2]]},{'id':'b','name':'방','rects':[[0,4,4,7]],'focus':[[0,4,2,6]]}]}
    p.evaluate(OP,Fc); r=p.evaluate("()=>{window.confirm=()=>true;ed.pick({t:'room',i:0,n:1});ed.del();return ed.d.rooms.map(k=>[k.rects.length,k.focus])}"); ok('방의 네모를 지우면 화면을 맞추는 자리도 함께, 따로 적은 자리는 그대로',r==[[1,[[0,0,4,4]]],[1,[[0,4,2,6]]]],r)
    # 사진을 올리는 중의 완료와 취소
    PH={**BASE,'furniture':[{'k':'photo','x':2,'z':.1,'y':1.4}]}
    UPL="()=>{window.UPQ=[];window.NOTE=[];window.N1=0;ed.hs={...H,fetchWithAuth:(u,o)=>new Promise((a,b)=>{UPQ.push([a,b,o]);o.signal?.addEventListener('abort',()=>b(new Error('끊음')))})};addEventListener('hass-notification',e=>NOTE.push(e.detail.message));ed.pick({t:'fur',i:0})}"
    PNG=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\xcf\xc0\xf0\x1f\x00\x05\x00\x01\xff\x89\x99=\x1d\x00\x00\x00\x00IEND\xaeB`\x82'
    def up(): p.evaluate(OP,PH); p.evaluate(UPL); settle(p,300); p.locator('input[type=file][accept="image/*"]').first.set_input_files({'name':'a.png','mimeType':'image/png','buffer':PNG}); p.wait_for_function("UPQ.length>0")
    up(); p.evaluate("ed.done()"); a=p.evaluate("[!!ed.dg,out.length]"); p.evaluate("UPQ[0][0]({ok:true,json:async()=>({id:'abc123'})})"); p.wait_for_function("!ed.dg"); r=p.evaluate("out.at(-1)?.furniture[0].img"); ok('사진을 올리는 중에 완료를 누르면 다 올린 뒤 사진과 함께 저장함',a==[True,0] and r=='/api/image/serve/abc123/original',(a,r))
    up(); p.evaluate("ed.done()"); p.evaluate("UPQ[0][0]({ok:false,status:500})"); settle(p,300); r=p.evaluate("[!!ed.dg,out.length,ed.shadowRoot.textContent.includes('(500)')]"); ok('올리기에 실패하면 닫지 않고 까닭을 보임',r==[True,0,True],r)
    n=p.evaluate("UPQ.length"); p.locator('input[type=file][accept="image/*"]').first.set_input_files({'name':'a.png','mimeType':'image/png','buffer':PNG}); p.wait_for_function("(n)=>UPQ.length>n",arg=n); r=p.evaluate("()=>{const s=UPQ.at(-1)[2].signal;window.confirm=()=>true;NOTE.length=0;ed.quit();return [s.aborted,!!ed.dg]}"); settle(p,300); r.append(p.evaluate("NOTE.length")); ok('같은 사진을 다시 고를 수 있고, 취소하면 올리기를 끊고 뒤늦은 알림이 없음',r==[True,False,0],r)
    # 백업은 적힌 그대로, AI의 답은 안 적힌 대기 화면을 지금 것으로
    I={**BASE,'info':{'idle':{'dev':'0'*32,'n':'mobile_app_x','b':'sensor.b','day':80,'night':5}}}; AP="async([c,bk])=>{ed.dg&&ed.shut();out.length=0;window.confirm=()=>true;ed.hass=H;const t=JSON.stringify(c);ed.small();const D=ed.shadowRoot.querySelector('details.ai');D.open=true;const a=D.querySelector('textarea');a.value=t;ed.bk=bk?a.value:null;D.querySelector('button.ap').click();await __h3d.wait(500);return ed.c.info?.idle?.day??null}"
    p.evaluate(OP,I); p.evaluate("ed.shut()"); r=[p.evaluate(AP,[BASE,False]),p.evaluate(AP,[BASE,True])]; ok('AI의 답에는 지금 대기 화면을 남기고, 백업은 적힌 그대로',r==[80,None],r)
    # 상태가 아직 없는 순간에 정보 탭을 바꿔도 가족 카드를 잃지 않음
    p.evaluate("()=>{window.HS=H.states;const s={...H.states};for(const k in s)if(/^person/.test(k))delete s[k];H.states=s}"); p.evaluate(OP,BASE); p.evaluate("()=>{ed.tab='info';ed.all()}"); settle(p,200); r=p.evaluate("()=>{const c=[...ed.shadowRoot.querySelectorAll('.ifc input[type=checkbox]')][0];c.click();return ed.d.info?.tab||null}"); p.evaluate("()=>{H.states=HS}"); ok('가족의 상태가 아직 없을 때 정보 탭을 바꿔도 가족 카드가 남음',r and 'ppl' in r,r)
    p.evaluate("ed.dg&&ed.shut()"); ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3])
    b.close()
print('실패',bad) if bad else print('모두 통과'); sys.exit(bool(bad))
