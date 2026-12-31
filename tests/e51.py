"""2차 감사와 의견(1.6.2): 짧게 눌러 바로 켜고 끄기 옵션, 끌 때 확인하는 조명의 팝업, 떠났다 돌아온 뒤의 3D·손가락·목록 카드,
만드는 사이 잃은 그래픽, 값이 없는 것을 정상·0·꺼짐이라고 하지 않기"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:800]); c or bad.append(n)
T_='custom:home-dashboard-3d'; R=[{'id':'a','name':'거실','rects':[[0,0,5,4]]}]
st=lambda e,s,**a:{'entity_id':e,'state':s,'attributes':{'friendly_name':'이름 '+e.split('.')[1],**a},'last_changed':'2026-12-28T10:00:00Z','last_updated':'2026-12-28T10:00:00Z'}
MK="""([c,S])=>{for(const s of S)H.states[s.entity_id]=s;H.states={...H.states};window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig(structuredClone(c));window.SENT=[];const h={...H,callService:(d,s,x)=>{if(d!=='system_log')SENT.push([d,s,x]);return Promise.resolve()}};window.HW=h;v.hass=h;document.body.append(v)}"""
SET="(s)=>{HW={...HW,states:{...HW.states,[s.entity_id]:s}};cw.hass=HW}"
dv=lambda e,n='기기',**k:{'e':e,'r':'a','n':n,'p':[1,1],**k}
with sync_playwright() as pw:
    b,p=page(pw,1100,800,draw=False)
    def card(devs,S,up=True,**k):
        p.evaluate(MK,[{'type':T_,'rooms':k.pop('rooms',R),'devices':devs,**k},S])
        if up: p.wait_for_function("cw.v?.up&&cw.v.devs"); settle(p,100)
    sent=lambda:p.evaluate("SENT.map(x=>x[0]+'.'+x[1])")
    # 방의 목록에서 기기 칸을 누름. hold면 1.6초
    def tile(n,hold=0):
        p.evaluate("()=>{cw.v.popEnd(true);cw.v.pend={};SENT.length=0;cw.v.pick('a')}"); settle(p,700)
        h=p.evaluate_handle("(n)=>[...cw.v.bd.querySelectorAll('.cl .tp')].find(b=>b.querySelector('b').textContent===n)",n).as_element(); q=h.bounding_box(); p.mouse.move(q['x']+q['width']*.6,q['y']+q['height']/2); p.mouse.down()
        if hold: p.wait_for_function("(t)=>performance.now()-t>1700",arg=p.evaluate("performance.now()"))
        p.mouse.up(); settle(p,150); r=[sent(),p.evaluate("!!cw.v.pop")]; p.evaluate("cw.v.popEnd(true)"); settle(p,100); return r
    DV=[dv('switch.f','팬선'),dv('switch.pc','컴퓨터',confirm=True),dv('cover.c','커튼'),dv('cover.g','차고'),dv('lock.d','현관'),dv('light.k','조명',confirm=True)]
    ST=[st('switch.f','on'),st('switch.pc','on'),st('cover.c','closed',supported_features=3),st('cover.g','closed',supported_features=3,device_class='garage'),st('lock.d','locked'),st('light.k','on')]
    card(DV,ST); r={n:[tile(n),tile(n,1)] for n in ('팬선','컴퓨터','커튼')}; ok('기본은 누르면 팝업, 길게 누르면 켜고 끔',r=={'팬선':[[[],True],[['switch.turn_off'],False]],'컴퓨터':[[[],True],[['switch.turn_off'],False]],'커튼':[[[],True],[['cover.open_cover'],False]]},r)
    r=[tile('조명'),tile('조명',1)]; ok('끌 때 확인하는 조명은 누르면 팝업, 길게 누르면 꺼짐',r==[[[],True],[['light.turn_off'],False]],r)
    card(DV,ST,tap='toggle'); r={n:[tile(n),tile(n,1)] for n in ('팬선','커튼')}; ok('옵션을 켜면 누르면 바로 켜고 끄고, 길게 누르면 팝업',r=={'팬선':[[['switch.turn_off'],False],[[],True]],'커튼':[[['cover.open_cover'],False],[[],True]]},r)
    r=[tile('컴퓨터'),tile('컴퓨터',1)]; ok('옵션을 켜도 끌 때 확인하는 기기는 길게 눌러야 꺼짐',r==[[[],True],[['switch.turn_off'],False]],r)
    r=[tile('차고'),tile('차고',1),tile('현관'),tile('현관',1)]; ok('옵션을 켜도 차고문과 도어락은 팝업에서만',r==[[[],True]]*4,r)
    p.evaluate(SET,st('switch.pc','off')); settle(p,100); r=tile('컴퓨터'); ok('꺼진 것을 켜는 것은 바로',r==[['switch.turn_on'],False],r)
    p.evaluate(SET,st('switch.f','unavailable')); settle(p,100); r=tile('팬선'); ok('끊긴 기기는 옵션을 켜도 보내지 않음',r==[[],True],r)
    r=p.evaluate("(c)=>{const o={...c,tap:'zzz'};const a=SC0(o);return a}".replace('SC0(o)',"(()=>{const v=document.createElement('home-dashboard-3d');v.setConfig(o);return v.v?.c?.tap??v.c?.tap??null})()"),{'type':T_,'rooms':R}); ok('모르는 값은 기본으로',r is None,r)
    # 시작한 뒤 끊긴 청소기: 남아 있던 "취소"
    card([dv('vacuum.v','청소기')],[st('vacuum.v','docked',supported_features=8220)]); p.evaluate("cw.v.more('vacuum.v')"); settle(p,150); p.evaluate("()=>[...cw.v.pop.el.querySelectorAll('button')].find(b=>/청소 시작/.test(b.textContent)&&b.offsetWidth).click()"); settle(p,200); a=sent(); p.evaluate(SET,st('vacuum.v','unavailable')); settle(p,100); q=p.evaluate("()=>{const b=[...cw.v.pop.el.querySelectorAll('button')].find(b=>b.textContent==='취소');b?.click();return !!b}"); settle(p,100); ok('끊긴 기기에는 남아 있던 취소 단추로도 명령이 안 나감',a==['vacuum.start'] and q and sent()==a,(a,q,sent()))
    # 편집 화면의 옵션
    p.evaluate("async(c)=>{ed.dg&&ed.shut();ed.setConfig(c);ed.sp3=false;await ed.open();ed.tab='view';ed.sv2='ctl';ed.pick(null);await __h3d.wait(150)}",{'type':T_,'rooms':R}); r=p.evaluate("()=>{const s=[...ed.sd.querySelectorAll('.f,label')].find(x=>/기기를 눌렀을 때/.test(x.textContent))?.querySelector('select');if(!s)return ed.sd.textContent.slice(0,300);const a=s.value;s.value='toggle';s.dispatchEvent(new Event('change'));return [a,ed.out().tap]}"); ok('편집 화면의 조작에서 고를 수 있고 처음은 기본',r==['','toggle'],r); p.evaluate("ed.shut()")
    p.evaluate("async(c)=>{ed.setConfig(c);await ed.open();ed.tab='view';ed.sv2='ctl';ed.pick(null);await __h3d.wait(150)}",{'type':T_,'rooms':R,'tap':'toggle','devices':[dv('switch.f','팬선',confirm=True),dv('switch.f','팬선 옆',confirm=True),dv('switch.pc','컴퓨터',confirm=True),dv('cover.g','차고',confirm=True),dv('light.k','조명')]}); CK="()=>[...ed.sd.querySelectorAll('label')].filter(l=>l.querySelector('input[type=checkbox]')&&/거실/.test(l.textContent)).map(l=>[l.textContent.trim(),l.querySelector('input').checked])"
    a=p.evaluate(CK); p.evaluate("()=>[...ed.sd.querySelectorAll('label')].find(l=>/팬선/.test(l.textContent)).querySelector('input').click()"); settle(p,100); r=p.evaluate(CK); o=p.evaluate("ed.out().devices.map(v=>!!v.confirm)"); ok('옵션을 고르면 길게 눌러야 하는 기기를 보여 주고 바로 풀 수 있음',a==[['거실 팬선',True],['거실 컴퓨터',True]] and r==[['거실 팬선',False],['거실 컴퓨터',True]] and o==[False,False,True,True,False],(a,r,o)); p.evaluate("ed.shut()")
    r=p.evaluate("(c)=>{ed.setConfig(c);return [ed.asks({...c,tap:'toggle'},{top:[]}),ed.asks(c,{top:[]})]}",{'type':T_,'rooms':R}); ok('AI가 옵션을 켜면 적용 전에 물음','바로 켜지고 꺼집니다' in r[0] and r[1]=='',r)
    # 같은 기기 두 자리
    card([dv('switch.pc','하나',confirm=True),dv('switch.pc','둘')],[st('switch.pc','on')],check=True); r=tile('둘',1); ok('같은 기기의 다른 자리에서도 길게 눌러 끔',r==[['switch.turn_off'],False],r); p.evaluate("cw.v.ckStart()"); settle(p,200); r=p.evaluate("()=>{const v=cw.v,o=[];for(let i=0;i<v.ck.L.length;i++){v.ckGo(i);o.push(v.ck.b?.textContent)}return o}"); ok('하나씩 확인의 단추도 두 자리가 같음',set(r)=={'길게 눌러 끄기'},r)
    # 끊긴 차고문, 늦게 문이 된 센서
    card([dv('cover.g','차고'),dv('binary_sensor.x','센서')],[st('cover.g','unavailable',device_class='garage'),st('binary_sensor.x','off',device_class='motion')],check=True); r=p.evaluate("cw.v.ckList().map(v=>v.n)"); ok('끊긴 차고문도 하나씩 확인에 나옴',r==['차고'],r)
    p.evaluate("cw.v.pick('a')"); settle(p,150); p.evaluate(SET,st('binary_sensor.x','on',device_class='door')); settle(p,150); r=p.evaluate("[...cw.v.bd.querySelectorAll('.gc h3')].map(h=>h.textContent)"); ok('방을 연 동안 문이 된 센서의 열림을 셈',any('1개 열림' in x for x in r),r)
    # 홈: 모두 끊김
    card([dv('light.a','등'),dv('switch.f','팬선')],[st('light.a','unavailable'),st('switch.f','unknown')],info={}); settle(p,200); r=p.evaluate("cw.v.bd.textContent"); ok('모두 끊긴 집의 홈에 알 수 없는 개수를 보임','2개 알 수 없음' in r and '켜져 있는 기기가 없습니다' not in r,r[:300])
    # 정보 탭
    S0=[st('sensor.v','1.0'),st('sensor.vt','unavailable'),st('sensor.p','50',unit_of_measurement='%'),st('sensor.z','unavailable'),st('update.a','unavailable'),st('update.b','unknown')]
    card([dv('light.a','등')],[st('light.a','off')]+S0,info={'sys':[{'id':'ha','t':'HA','r':[{'n':'버전','e':'sensor.v','k':'ver','to':'sensor.vt'},{'n':'업데이트','k':'upd'},{'n':'값','e':'sensor.z'}]},{'id':'n','t':'NAS','r':[{'n':'디스크','e':'sensor.p','k':'pct','s':'sensor.none'}]}]})
    p.evaluate("()=>{for(const k of Object.keys(HW.states))if(k.startsWith('update.')&&!/\\.[ab]$/.test(k))delete HW.states[k]}"); p.evaluate("cw.v.goTab?cw.v.goTab('info'):0"); settle(p,300); r=p.evaluate("cw.v.S.textContent"); ok('비교하지 못한 버전과 끊긴 업데이트를 최신이나 정상이라고 하지 않음','모두 정상입니다' not in r and '모두 최신입니다' not in r and '3개는 알 수 없습니다' in r,p.evaluate("[...cw.v.S.querySelectorAll('.gc')].map(e=>e.textContent).join('|')")); ok('상태 센서가 없는 디스크를 정상이라고 하지 않음','1개 알 수 없음' in r,r[-400:])
    r=p.evaluate("()=>{const v=cw.v;v.c.info={...v.c.info,check:{parts:[{n:'필터',e:'sensor.z'}]},jobs:[{n:'세탁기',e:'sensor.z',k:'lg',done:['end']},{n:'건조기',e:'sensor.v',k:'plug',w:'sensor.z',est:60}]};v.bt=[];v.btS=v.h.entities;v.btT=Date.now();v.checks();return [v.ckU,v.c.info.jobs.map(j=>v.job(j).un)]}"); ok('값이 없는 부품과 끊긴 가전을 따로 셈',r==[1,[True,True]],r)
    r=p.evaluate("async()=>{const v=cw.v;v.h={...v.h,callWS:async q=>q.type==='energy/get_prefs'?{energy_sources:[],device_consumption:[{stat_consumption:'sensor.e1'},{stat_consumption:'sensor.e2'}]}:{'sensor.e1':[{change:null}],'sensor.e2':[{change:null},{change:1}]}};v.elT=0;v.c.info={...v.c.info,elec:{}};await v.elLoad();return v.el.D}"); ok('값이 없는 통계를 0kWh라고 하지 않음',r=={'sensor.e1':None,'sensor.e2':1},r)
    card([dv('switch.f','팬선')],[st('switch.f','on'),st('sensor.w','500',unit_of_measurement='W'),st('sensor.w1','100',unit_of_measurement='W'),st('sensor.w2','unavailable')],info={'elec':{'now':'sensor.w','devs':[{'n':'하나','e':'sensor.w1'},{'n':'둘','e':'sensor.w2'}]}}); p.evaluate("cw.v.goTab('info')"); settle(p,400); r=p.evaluate("cw.v.S.textContent"); ok('그 밖의 전력에 값이 없는 기기가 섞였다고 알림','값이 없는 1개' in r,r[-500:])
    # 되돌려보기
    r=p.evaluate("""async()=>{const v=cw.v;v.h={...v.h,callWS:async q=>q.type==='history/history_during_period'?{'switch.f':[{s:'unavailable',a:{},lu:Date.now()/1000-9e4}]}:{}};await v.rpOpen(0);const r=v.rp?.no;v.rpClose();return r}"""); ok('끊긴 기록만 있는 날은 기록이 없다고 함',r is True,r)
    # 손가락: 떼는 신호가 화면에 오지 않음
    card([dv('light.a','등')],[st('light.a','on')],info={}); PD="(id)=>{const c=cw.v.cv,o=c.setPointerCapture;c.setPointerCapture=()=>{};c.dispatchEvent(new PointerEvent('pointerdown',{pointerId:id,clientX:300,clientY:300,bubbles:true,composed:true,pointerType:'touch'}));c.setPointerCapture=o;return cw.v.P.size}"
    n=p.evaluate(PD,71); p.evaluate("document.body.dispatchEvent(new PointerEvent('pointerup',{pointerId:71,bubbles:true}))"); settle(p,50); r=p.evaluate("cw.v.P.size"); ok('다른 곳에서 뗀 손가락이 남지 않음',[n,r]==[1,0],(n,r))
    p.evaluate(PD,72); p.evaluate("()=>{cw.v.S.classList.contains('nar');cw.v.sdg=false;const c=cw;c.remove();document.body.append(c)}"); settle(p,300); r=p.evaluate("cw.v.P.size"); ok('누른 채 다른 화면에 갔다 와도 손가락이 남지 않음',r==0,r)
    # 옆으로 밀다가 떠난 밝기 막대
    card([dv('light.d','등',dim=True)],[st('light.d','on',brightness=128,supported_color_modes=['brightness'],color_mode='brightness')]); p.evaluate("cw.v.pick('a')"); settle(p,700); h=p.evaluate_handle("cw.v.bd.querySelector('.cl.sp .tp')").as_element(); q=h.bounding_box(); p.mouse.move(q['x']+q['width']*.4,q['y']+20); p.mouse.down(); p.mouse.move(q['x']+q['width']*.4+60,q['y']+20,steps=4); a=p.evaluate("!!cw.v.bd.querySelector('.cl.sp').sl"); p.evaluate("()=>{window.SV=cw.v.bd.querySelector('.cl.sp');const c=cw;c.remove();document.body.append(c)}"); r=p.evaluate("!!SV.sl"); p.mouse.up(); settle(p,100); ok('밝기를 밀다가 화면을 떠나도 막대가 굳지 않고 명령도 안 나감',a and not r and sent()==[],(a,r,sent()))
    # 시트: 6px을 넘기 전에 다시 만들어짐
    p.set_viewport_size({'width':420,'height':800}); card([dv('light.a','등')],[st('light.a','on')]); settle(p,300); r=p.evaluate("""async()=>{const v=cw.v,h=v.hd,q=h.getBoundingClientRect(),E=(t,n,y)=>t.dispatchEvent(new PointerEvent(n,{pointerId:81,clientX:200,clientY:y,bubbles:true,composed:true,button:0,pointerType:'touch'}));const y=q.top+10;E(h,'pointerdown',y);v.teardown();v.start();v.hass=HW;E(window,'pointermove',y-60);const r=v.sdg;E(window,'pointerup',y-60);return r}"""); ok('시트를 누른 채 다시 만들어져도 옛 손가락이 새 화면을 멈추지 않음',r is False,r); p.wait_for_function("cw.v.up"); settle(p,300)
    p.evaluate("()=>{cw.v.sdg=true;const c=cw;c.remove();document.body.append(c)}"); settle(p,300); ok('시트를 끌다가 떠났다 와도 3D가 멈춰 있지 않음',p.evaluate("cw.v.sdg")==False); p.set_viewport_size({'width':1100,'height':800})
    # 숨은 탭에서 돌아옴
    card([dv('light.a','등')],[st('light.a','on')]); r=p.evaluate("()=>{const v=cw.v;let n=0;const o=v.dirty;v.dirty=function(){n++;return o.call(this)};document.dispatchEvent(new Event('visibilitychange'));v.dirty=o;return n}"); ok('숨은 탭에서 돌아오면 바로 이어 그림',r>=1,r)
    # 만드는 사이 그래픽을 잃음
    p.evaluate("()=>{const o=HTMLCanvasElement.prototype.getContext;window.GC=o;window.LOST=1;HTMLCanvasElement.prototype.getContext=function(...a){const g=o.apply(this,a);if(g&&/webgl/.test(a[0])&&!g.__p){g.__p=1;const f=g.isContextLost.bind(g);g.isContextLost=()=>!!window.LOST||f()}return g}}")
    card([dv('light.a','등')],[st('light.a','on')],up=False,rooms=[{**R[0],'name':'새 방'}]); p.wait_for_function("cw.v?.rtU>0",timeout=60000); r=p.evaluate("[cw.v.up,cw.v.S.classList.contains('up'),cw.v.ld.textContent,!!cw.v.R0,cw.v.clN||0]"); ok('만드는 사이 그래픽을 잃으면 도면을 남기고 다시 시도함 (빈 3D를 한 번도 보이지 않음)',r[0]==False and r[1]==False and '만들지 못해' in r[2] and r[3]==False and r[4]==0,r); settle(p,200); ok('그동안 도면이 보임',p.evaluate("cw.v.pv.width")>100,p.evaluate("cw.v.pv.width"))
    p.evaluate("()=>{LOST=0;window.C=cw;cw.remove();clearTimeout(C.v.rtT);C.v.rtU=Date.now()-1;document.body.append(C)}"); p.wait_for_function("cw.v.up",timeout=60000); ok('다시 시도할 때 다른 화면에 있었으면 돌아와서 3D를 만듦',True)
    r=p.evaluate("async()=>{const v=cw.v;v.clT=Date.now()-3e5;v.clN=5;LOST=1;v.reGl(1);await __h3d.wait(60);const w=v.rtU-Date.now(),r=[v.up,v.pv.width>100||!!v.need,v.ld.textContent,w>28e4&&w<31e4];LOST=0;return r}"); ok('자꾸 잃으면 도면으로 두고 처음 잃은 때부터 10분 뒤에 다시',r[0]==False and r[1] and '쉬고' in r[2] and r[3],r)
    # 아주 긴 집
    p.evaluate("()=>{LOST=0;HTMLCanvasElement.prototype.getContext=GC}"); card([dv('light.a','등')],[st('light.a','on')],rooms=[{'id':'a','name':'복도','rects':[[0,0,1,2.9]]}]); r=p.evaluate("[cw.v.ao.A.width,cw.v.ao.A.height]"); ok('바닥 그늘의 그림이 4096을 넘지 않음',max(r)<=4096,r)
    # 가려진 동안과 정보 탭
    r=p.evaluate("()=>{const v=cw.v;let n=0;v.up=false;v.hz=true;v.raf=0;const o=v.tick0;v.tick0=()=>n++;v.tick(1);v.tick0=o;v.up=true;v.hz=false;v.dirty();return n}"); ok('가려진 동안에는 도면을 그리지 않음',r==0,r)
    # 길게 누르다 만 뒤의 키보드
    card([dv('switch.f','팬선')],[st('switch.f','on')]); p.evaluate("cw.v.pick('a')"); settle(p,700); h=p.evaluate_handle("cw.v.bd.querySelector('.cl .tp')").as_element(); q=h.bounding_box(); p.mouse.move(q['x']+40,q['y']+20); p.mouse.down(); p.wait_for_function("(t)=>performance.now()-t>600",arg=p.evaluate("performance.now()")); p.mouse.move(q['x']+40,q['y']-200); p.mouse.up(); settle(p,200); p.evaluate("cw.v.popEnd(true)"); h.focus(); p.keyboard.press('Enter'); settle(p,200); ok('누르다 만 뒤에도 키보드 첫 누르기가 먹음',p.evaluate("!!cw.v.pop"))
    for tp in (None,'toggle'):
        card([dv('switch.f','팬선')],[st('switch.f','on')],**({'tap':tp} if tp else {})); p.evaluate("cw.v.pick('a')"); settle(p,700); p.evaluate_handle("cw.v.bd.querySelector('.cl .tp')").as_element().focus(); p.keyboard.press('Shift+Enter'); settle(p,200); r=[p.evaluate('!!cw.v.pop'),sent()]; ok(f'키보드로도 팝업을 엶 ({tp})',r==[True,[]],r)
    ok('오류 없음',not [e for e in ERR if 'PAGE' in e],[e for e in ERR if 'PAGE' in e][:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
