"""안전장치를 한 겹씩: 도어락·차고문은 단추와 명령 관문이 겹쳐서 막으므로, 화면에서 눌러 보는 시험(inv_command)은 한 겹이 부서져도 통과한다.
그래서 겹마다 직접 불러 확인한다. 기대값은 docs/devices.md, docs/privacy.md, AGENTS.md의 약속에서 적었고 구현에서 가져오지 않았다"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:700]); c or bad.append(n)
def st(e,s,**a): return {'entity_id':e,'state':s,'attributes':a,'last_changed':'2026-12-28T10:00:00Z','last_updated':'2026-12-28T10:00:00Z'}
SS=[st('lock.k','locked',friendly_name='도어락'),st('cover.garage','open',friendly_name='차고문',device_class='garage',current_position=50),st('cover.cur','closed',friendly_name='커튼',device_class='curtain',current_position=0),st('switch.ice','on',friendly_name='냉장고'),st('climate.b','heat',friendly_name='보일러',temperature=22,current_temperature=20,hvac_modes=['off','heat']),st('switch.p','on',friendly_name='스위치'),st('light.l','off',friendly_name='등',supported_color_modes=['onoff']),st('vacuum.v','docked',friendly_name='청소기')]
CF={'switch.ice','climate.b'}
C={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,6,5]]}],'devices':[{'e':s['entity_id'],'r':'a','n':s['attributes']['friendly_name'],'p':[.6+i*.6,1+i%3],**({'confirm':True} if s['entity_id'] in CF else {})} for i,s in enumerate(SS)]}
MK="""([c,S])=>{for(const s of S)H.states[s.entity_id]=s;window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig(structuredClone(c));v.hass=H;document.body.append(v)}"""
SET="(s)=>{window.H={...H,states:{...H.states,[s.entity_id]:s}};cw.hass=H}"
CL="()=>calls.map(c=>JSON.stringify(c)).filter(c=>!/forecast|system_log|subscribe|history|recorder|lovelace|registry/.test(c))"
# (종류, 명령, 값, 기기, 길게 눌러야 하는가)
T=[('lock','unlock',{},'lock.k',1),('lock','open',{},'lock.k',1),('lock','lock',{},'lock.k',0),
   ('cover','open_cover',{},'cover.garage',1),('cover','toggle',{},'cover.garage',1),('cover','set_cover_position',{'position':80},'cover.garage',1),('cover','set_cover_position',{'position':20},'cover.garage',0),('cover','close_cover',{},'cover.garage',0),('cover','stop_cover',{},'cover.garage',0),('cover','open_cover',{},'cover.cur',0),
   ('switch','turn_off',{},'switch.ice',1),('switch','toggle',{},'switch.ice',1),('switch','turn_on',{},'switch.ice',0),('climate','set_hvac_mode',{'hvac_mode':'off'},'climate.b',1),('climate','set_hvac_mode',{'hvac_mode':'heat'},'climate.b',0),('climate','set_temperature',{'temperature':23},'climate.b',0),('switch','turn_off',{},'switch.p',0)]
with sync_playwright() as pw:
    b,p=page(pw,1200,800); p.evaluate(MK,[C,SS]); p.wait_for_function("cw.v?.up"); p.evaluate("cw.v.pick('a')"); settle(p,800)
    N=lambda: len(p.evaluate(CL))
    def call(q,held): p.evaluate("calls.length=0"); p.evaluate("([d,s,a,id,h])=>{cw.v.call(d,s,a,id,h)}",[*q[:4],held]); return p.evaluate(CL)
    # 1) 명령 관문: 짧게 누른 것이면 위험한 것은 막고 안전한 것은 보냄. 끝까지 누르고 있었으면 보냄
    for q in T:
        a=call(q,False); z=call(q,True); nm=f'{q[3]} {q[1]} {q[2] or ""}'.strip(); ok(f'{nm}: 짧게는 '+('막힘' if q[4] else '나감')+', 길게는 나감',len(a)==(0 if q[4] else 1) and len(z)==1,(a,z))
    # 2) 되돌려보기와 끊긴 동안에는 길게 눌러도 관문에서 막힘
    for nm,on,off in (('되돌려보기','()=>{cw.v.rp={}}','()=>{cw.v.rp=null}'),('HA와 끊김',"()=>{cw.v.h={...cw.v.h,connected:false,connection:{}}}","()=>{cw.hass={...H}}")):
        p.evaluate("calls.length=0"); r=p.evaluate("""([on,off,T])=>{const f=eval(on),g=eval(off);f();try{for(const q of T)cw.v.call(q[0],q[1],q[2],q[3],true)}finally{g()}return calls.map(c=>JSON.stringify(c)).filter(c=>!/system_log/.test(c))}""",[on,off,[list(q) for q in T]]); ok(f'{nm}: 모든 명령이 관문에서 막힘',r==[],r[:3])
    # 3) 길게 눌러 바로 켜고 끄는 길(guard): 끊기거나 위험한 기기에는 없음
    G="(e)=>typeof cw.v.guard(cw.v.devs.find(v=>v.e===e))()"; ok('보통 스위치는 길게 누르기가 있고 도어락·차고문은 없음',[p.evaluate(G,e) for e in ('switch.p','lock.k','cover.garage')]==['function','undefined','undefined'])
    p.evaluate(SET,{**SS[5],'state':'unavailable'}); r=p.evaluate(G,'switch.p'); ok('연결이 끊긴 스위치는 길게 눌러도 명령이 없음',r=='undefined',r)
    p.evaluate(SET,SS[5]); settle(p,300)
    # 4) 청소기: 쉬면 시작, 청소 중이면 멈춤
    for s,w in (('docked','start'),('idle','start'),('cleaning','pause')):
        p.evaluate(SET,{**SS[7],'state':s}); p.evaluate("()=>{calls.length=0;cw.v.pend={};cw.v.act(cw.v.devs.find(v=>v.e==='vacuum.v'),true)}"); r=p.evaluate(CL); ok(f'청소기 {s}: {w}',len(r)==1 and f'"{w}"' in r[0],r)
    p.evaluate(SET,SS[7]); settle(p,300)
    # 5) 도어락의 보이는 모습: 잠김은 모름과 같은 '꺼진' 모습, 열림만 켜진 모습
    LK="()=>{const v=cw.v,o=[...v.S.querySelectorAll('button,.mk')].filter(b=>/도어락/.test(b.getAttribute('aria-label')||b.textContent)&&b.offsetWidth).map(b=>[...b.classList].filter(c=>c==='on'||c==='act').join()+b.getAttribute('aria-pressed'));return JSON.stringify(o)}"; r={}
    for s in ('locked','unknown','unlocked'): p.evaluate(SET,{**SS[0],'state':s}); settle(p,400); r[s]=p.evaluate(LK)
    ok('잠긴 도어락이 열린 모습으로 보이지 않음',r['locked']!=r['unlocked'] and r['locked']==r['unknown'],r); p.evaluate(SET,SS[0]); settle(p,300)
    # 6) 길게 눌러 팝업이 뜬 뒤 손을 떼면 그 뗌으로 기기가 켜지지 않음 (뗀 자리에 단추가 그대로 있는 경우까지)
    q=p.evaluate("()=>{const m=cw.v.mk.find(m=>m.v?.e==='light.l'),r=m.el.getBoundingClientRect();calls.length=0;window.LB=m.el;return [r.x+r.width/2,r.y+Math.min(r.height/2,14)]}")
    p.mouse.move(*q); p.mouse.down(); p.wait_for_function("!!cw.v.pop",timeout=8000); p.evaluate("()=>{const f=(n)=>LB.dispatchEvent(new PointerEvent(n,{bubbles:true,composed:true,pointerType:'touch',clientX:%f,clientY:%f}));f('pointerup');LB.dispatchEvent(new MouseEvent('click',{bubbles:true,composed:true,clientX:%f,clientY:%f}))}"%(*q,*q)); p.mouse.up(); settle(p,300); ok('길게 눌러 팝업이 뜬 뒤 떼도 켜지지 않음',N()==0,p.evaluate(CL)); p.evaluate("cw.v.popEnd()"); settle(p,300)
    # 7) 명령을 보냈는데 기기가 대답하지 않으면 기다림을 보이고, 끝내 없으면 알려 줌
    p.evaluate("()=>{window.TT=[];cw.v.pend={};document.addEventListener('hass-notification',e=>TT.push(e.detail.message));cw.v.act(cw.v.devs.find(v=>v.e==='light.l'))}"); ok('명령 뒤 응답을 기다리는 표시',p.evaluate("cw.v.pend['light.l']?.to")=='on')
    try: p.wait_for_function("TT.some(t=>/응답이 없습니다/.test(t))",timeout=30000); r=True
    except Exception: r=False
    ok('끝내 응답이 없으면 알려 줌',r,p.evaluate('TT')); ok('기다림이 풀림',not p.evaluate("cw.v.pend['light.l']"))
    # 8) HA 로그: 보통 카드는 쓰고, 편집 화면의 미리보기는 쓰지 않음
    LG="()=>calls.filter(c=>/system_log/.test(JSON.stringify(c))).length"; p.evaluate("()=>{calls.length=0;cw.v.log('warning','시험 하나')}"); a=p.evaluate(LG); p.evaluate("()=>{calls.length=0;const o=cw.v.c;cw.v.c={...o,preview:true};cw.v.log('warning','시험 둘');cw.v.c=o}"); z=p.evaluate(LG); ok('로그는 카드만 쓰고 미리보기는 쓰지 않음',(a,z)==(1,0),(a,z))
    ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:2]); b.close()
print('실패',bad); sys.exit(bool(bad))
