"""오류 이력의 원인들로 미루어 '아직 안 나왔지만 나올 만한 것'을 미리 확인: 기기가 끊겼다 돌아옴, 기기 위에서 시작한 두 손가락 확대, 폭이 바뀐 뒤 누르기,
이름의 특수문자, 빈 숫자 칸, 돌린 가구의 크기 점, HA가 끊겼다 이어짐, 고치는 중에 밖에서 온 설정"""
from et import *
import time
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:700]); c or bad.append(n)
def st(e,s,**a): return {'entity_id':e,'state':s,'attributes':a,'last_changed':'2026-12-28T10:00:00Z','last_updated':'2026-12-28T10:00:00Z'}
R=[{'id':'a','name':'거실','rects':[[0,0,5,4]]},{'id':'b','name':'방','rects':[[5,0,9,4]]}]
SS=[st('light.l1','on',friendly_name='등1',supported_color_modes=['color_temp'],color_mode='color_temp',brightness=200,color_temp_kelvin=3000),st('light.l2','off',friendly_name='등2',supported_color_modes=['onoff']),st('climate.c','heat',friendly_name='보일러',temperature=22,current_temperature=20,hvac_modes=['off','heat']),st('fan.f','on',friendly_name='팬',percentage=50),st('cover.c','open',friendly_name='커튼',current_position=60),st('media_player.t','playing',friendly_name='TV'),st('vacuum.v','docked',friendly_name='청소기'),st('sensor.t','23.5',friendly_name='온도',device_class='temperature'),st('sensor.h','44',friendly_name='습도',device_class='humidity')]
DV=[{'e':s['entity_id'],'r':'a' if i%2 else 'b','n':s['attributes']['friendly_name'],'p':[1+i%4 if i%2 else 6+i%3,1+i*.3]} for i,s in enumerate(SS[:7])]
C={'type':'custom:home-dashboard-3d','rooms':R,'plan':{'auto':True},'devices':DV,'furniture':[{'k':'sofa','x':2,'z':2},{'k':'floorlamp','x':3,'z':1,'e':'light.l2'}],'info':{'air':{'a':{'t':'sensor.t','h':'sensor.h'}}}}
MK="""([c,S])=>{for(const s of S)H.states[s.entity_id]=s;window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig(structuredClone(c));v.hass=H;document.body.append(v)}"""
SET="(S)=>{for(const s of S)H.states[s.entity_id]=s;window.H={...H,states:{...H.states}};cw.hass=H}"
PE=lambda:[e for e in ERR if 'PAGE' in e]
with sync_playwright() as pw:
    b,p=page(pw,1200,800); p.evaluate(MK,[C,SS]); p.wait_for_function("cw.v?.up"); settle(p,600)
    # 1) 모든 기기가 끊기거나 모르는 상태가 됐다가 돌아옴. 탭마다 NaN·undefined가 글로 나오거나 오류가 나면 안 되고, 돌아오면 처음과 같아야 함
    TXT="()=>cw.v.S.querySelector('.pn').innerText"
    def tour():
        o=[]
        for i in range(p.evaluate("cw.v.segB.length")): p.evaluate("(i)=>cw.v.segB[i].click()",i); settle(p,300); o.append(p.evaluate(TXT))
        p.evaluate("cw.v.segB[0].click()"); settle(p,300); return o
    A=tour()
    for bs in ('unavailable','unknown'):
        ERR.clear(); p.evaluate(SET,[{**s,'state':bs,'attributes':{'friendly_name':s['attributes']['friendly_name']}} for s in SS]); settle(p,500); T0=tour(); t=' '.join(T0)
        ok(f'모든 기기가 {bs}여도 오류나 NaN이 없음',not PE() and not re.search('NaN|undefined|null|Infinity',t),(PE()[:2],re.findall('.{20}(?:NaN|undefined|null|Infinity).{10}',t)[:3]))
        n=p.evaluate("()=>new Promise(r=>{const x=cw.v.R,q=x.render;let n=0;x.render=(...a)=>{n++;return q.apply(x,a)};cw.v.dirty();setTimeout(()=>{x.render=q;r(n)},1500)})"); ok(f'{bs}여도 3D는 계속 그려짐',n>0,n)
        p.evaluate(SET,SS); settle(p,600); B2=tour(); ok(f'{bs}에서 돌아오면 처음과 같은 글',A==B2,[(x[:120],y[:120]) for x,y in zip(A,B2) if x!=y][:2])
    # 2) 카드의 폭이 바뀐 뒤(HA 옆 메뉴를 접음) 기기 표시를 누르면 그 기기만
    for w in (1000,820,1200):
        p.evaluate("(w)=>{cw.style.width=w+'px'}",w); p.wait_for_function("(w)=>cw.v.W===w",arg=w); settle(p,900); p.evaluate("()=>{cw.v.pick('b');cw.v.popEnd?.()}"); settle(p,1200); p.evaluate("calls.length=0")
        q=p.evaluate("()=>{const m=cw.v.mk.find(m=>m.v?.e==='light.l2')||cw.v.mk.find(m=>m.v&&m.v.e.startsWith('light'));const r=m?.el.getBoundingClientRect();return r?[m.v.e,r.x+r.width/2,r.y+Math.min(r.height/2,16)]:null}")
        if q: p.mouse.click(q[1],q[2]); settle(p,500); L=p.evaluate("()=>calls.filter(c=>!/forecast|system_log/.test(JSON.stringify(c))).map(c=>JSON.stringify(c))"); P=p.evaluate("cw.v.pop?.v?.e||null"); ok(f'폭 {w}: 누른 기기만 반응',(P==q[0]) or (len(L)==1 and q[0] in L[0]),(q,P,L)); p.keyboard.press('Escape')
        else: ok(f'폭 {w}: 기기 표시가 있음',False,p.evaluate("cw.v.mk.map(m=>m.v?.e||m.k||'?').slice(0,9)"))
    # 3) HA가 끊겼다 이어짐: 끊긴 동안 바뀐 상태가 이어지자마자 보임
    p.evaluate("()=>{window.H={...H,connected:false};cw.hass=H}"); settle(p,300); p.evaluate("(s)=>{window.H={...H,connected:true,states:{...H.states,[s.entity_id]:s}};cw.hass=H}",{**SS[1],'state':'on'}); settle(p,500)
    ok('HA가 다시 이어지면 바뀐 상태가 보임',p.evaluate("()=>{const v=cw.v;return v.st('light.l2').state==='on'&&/켜짐/.test(v.S.querySelector('.pn').innerText)}"),p.evaluate(TXT)[:300]); ok('카드 시험 중 화면 오류 없음',not PE(),PE()[:2]); b.close()
    # 4) 폰: 기기 표시 위에서 시작한 두 손가락 확대가 기기를 켜거나 팝업을 열거나 페이지를 움직이지 않음
    b,p=page(pw,390,844,True); p.evaluate(MK,[C,SS]); p.wait_for_function("cw.v?.up"); p.evaluate("cw.v.pick('b')"); settle(p,1200); cd=p.context.new_cdp_session(p); n=0
    for e,x,y in p.evaluate("()=>cw.v.mk.filter(m=>m.v&&m.el.offsetWidth).map(m=>{const r=m.el.getBoundingClientRect();return [m.v.e,r.x+r.width/2,r.y+Math.min(r.height/2,14)]}).filter(q=>q[1]>70&&q[1]<320&&q[2]>90&&q[2]<380).slice(0,4)"):
        p.evaluate("()=>{calls.length=0;window.SY=scrollY;window.r0=cw.v.goal.r}"); T=lambda k,P: cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':a,'y':c2,'id':i} for i,(a,c2) in enumerate(P)]})
        T('touchStart',[(x,y)]); T('touchStart',[(x,y),(x+50,y+30)])
        for i in range(1,9): T('touchMove',[(x-i*4,y-i*2),(x+50+i*6,y+30+i*5)])
        T('touchEnd',[(x-32,y-16)]); T('touchEnd',[]); settle(p,700); n+=1
        r=p.evaluate("()=>[calls.filter(c=>!/forecast|system_log/.test(JSON.stringify(c))).length,!!cw.v.pop,scrollY-SY,r0-cw.v.goal.r]"); ok(f'{e} 위에서 두 손가락으로 벌리면 확대만 됨',r[:3]==[0,False,0] and r[3]>0,r); p.evaluate("()=>{cw.v.popEnd()}")
    ok('두 손가락 시험을 한 번은 함',n>0,n); b.close()
    # 5) 편집: 이름의 특수문자가 저장하고 다시 열어도 그대로
    b,p=page(pw,1280,900,draw=False); OPEN="(c)=>{ed.setConfig(c);ed.sp3=false;return ed.open()}"; p.evaluate(OPEN,C); p.wait_for_function("ed.sv&&ed.d&&ed.W")
    NM='안방 "메인" <1> & \'큰\' `방`'; p.evaluate("()=>{ed.tab='room';ed.pick({t:'room',i:0,n:0})}"); I="()=>[...ed.sd.querySelectorAll('input')].find(i=>i.type==='text'||!i.getAttribute('type'))"
    h=p.evaluate_handle(I).as_element(); h.fill(NM); h.press('Tab'); settle(p,300); c=p.evaluate("ed.out()"); p.evaluate("ed.shut()"); p.evaluate(OPEN,c); p.wait_for_function("ed.sv&&ed.d"); p.evaluate("()=>{ed.tab='room';ed.pick({t:'room',i:0,n:0})}"); r=[p.evaluate("ed.d.rooms[0].name"),p.evaluate_handle(I).as_element().input_value(),p.evaluate("(c)=>ed.vet(c).c.rooms[0].name",c)]; ok('특수문자가 든 방 이름이 저장하고 다시 열어도 그대로',r==[NM]*3,r)
    # 5-2) 모든 탭의 글자·숫자 칸에 키보드로 한 자씩 침. 값을 바로 넣는 시험(fill)은 키가 막혀도 통과하므로 여기서만은 진짜 키를 씀
    SH="()=>[...ed.dg.querySelectorAll('input,textarea')].filter(i=>/^(text|number|search|url|textarea)$/.test(i.type)&&!i.disabled&&!i.readOnly&&i.checkVisibility())"; NT=0; w=[]
    p.evaluate("ed.shut()"); p.evaluate(OPEN,C); p.wait_for_function("ed.sv&&ed.d")
    for tab,pk in (('room',{'t':'room','i':0,'n':0}),('fur',{'t':'fur','i':0}),('fur',None),('dev',{'t':'dev','i':0}),('dev',None),('open',None),('view',None)):
        p.evaluate("([t,k])=>{ed.tab=t;ed.pick(k)}",[tab,pk]); settle(p,200)
        for i in range(p.evaluate(f"({SH})().length")):
            q=p.evaluate_handle(f"(i)=>({SH})()[i]",i).as_element(); 
            if not q: break
            v0=q.input_value(); nu=q.get_attribute('type')=='number'; q.scroll_into_view_if_needed(); q.click(click_count=3); p.keyboard.press('Control+a'); p.keyboard.press('Backspace'); e0=q.input_value(); p.keyboard.type('12' if nu else 'ab 1'); v=q.input_value(); NT+=1
            if e0!='' or v!=('12' if nu else 'ab 1'): w.append((tab,q.evaluate("i=>i.labels?.[0]?.textContent||i.placeholder||i.type"),e0,v))
            q.evaluate("(i,v)=>{i.value=v}",v0)
    ok(f'모든 탭의 글자·숫자 칸 {NT}개에 키보드로 지우고 쓸 수 있음',NT>=12 and not w,(NT,w[:6]))
    p.evaluate("ed.shut()"); p.evaluate(OPEN,C); p.wait_for_function("ed.sv&&ed.d"); p.evaluate("()=>{ed.tab='room';ed.pick({t:'room',i:0,n:0})}"); settle(p,200)
    for how in ('Enter','Tab','다른 곳 누름'):
        h=p.evaluate_handle(I).as_element(); h.click(click_count=3); p.keyboard.press('Control+a'); p.keyboard.type('room '+str(len(how))); B=h.bounding_box(); p.mouse.click(B['x']+5,B['y']-14) if how[0]=='다' else p.keyboard.press(how); settle(p,200); r=p.evaluate("ed.d.rooms[0].name"); ok(f'이름을 치고 {how}: 들어감',r=='room '+str(len(how)),r)
    # 6) 가구의 숫자 칸을 비우거나 '-'만 적어도 가구가 그대로이고, 다시 적으면 들어감
    p.evaluate("()=>{ed.tab='fur';ed.pick({t:'fur',i:0})}"); settle(p,200); N=p.evaluate("ed.sd.querySelectorAll('input[type=number]').length"); L=[]
    for i in range(N):
        for v in ('','-','.'):
            a=p.evaluate("JSON.stringify(ed.d.furniture[0])"); p.evaluate("([i,v])=>{const q=ed.sd.querySelectorAll('input[type=number]')[i];if(!q)return;q.value=v;q.dispatchEvent(new Event('input',{bubbles:true}));q.dispatchEvent(new Event('change',{bubbles:true}))}",[i,v]); z=p.evaluate("JSON.stringify(ed.d.furniture[0])")
            if 'null' in z or z!=a: L.append((i,v,a[:90],z[:90]))
    ok(f'빈 숫자 칸 {N}개가 가구를 망가뜨리지 않음',N>=3 and not L,L[:3])
    # 7) 돌린 가구: 크기 점을 바깥으로 끌면 커지고 안으로 끌면 작아짐. 반대쪽 끝은 제자리
    for k in ('sofa','deskl','lowtv'):
        for r0 in (0,45,90,180,270):
            c={**C,'devices':[],'furniture':[{'k':k,'x':2.5,'z':2,'r':r0}]}; p.evaluate("ed.shut()"); p.evaluate(OPEN,c); p.wait_for_function("ed.sv&&ed.d"); p.evaluate("()=>{ed.tab='fur';ed.pick({t:'fur',i:0})}"); settle(p,150)
            H0=p.evaluate("()=>{const f=ed.d.furniture[0],c=[(f.x-ed.v.x)*ed.v.s,(f.z-ed.v.z)*ed.v.s],m=ed.mp.getBoundingClientRect();return [...ed.sv.querySelectorAll('[data-h]')].filter(h=>h.dataset.h!=='rot').map(h=>{const r=h.getBoundingClientRect();return [h.dataset.h,r.x+r.width/2,r.y+r.height/2,m.left+c[0],m.top+c[1]]})}"); w=[]
            BX="()=>{const g=ed.sv.querySelector('g[transform*=rotate] rect');return [+g.getAttribute('width'),+g.getAttribute('height')]}"
            for nm,x,y,cx,cy in H0[:8]:
                d=((x-cx)**2+(y-cy)**2)**.5 or 1; ux,uy=(x-cx)/d,(y-cy)/d
                for sg in (1,-1):
                    a=p.evaluate(BX); p.mouse.move(x,y); p.mouse.down(); p.mouse.move(x+ux*sg*8,y+uy*sg*8,steps=2); p.mouse.move(x+ux*sg*22,y+uy*sg*22,steps=3); z=p.evaluate(BX); p.mouse.up(); u=p.evaluate("ed.und.length"); u and p.evaluate("ed.undo(ed.und,ed.red)"); settle(p,60)
                    if (z[0]*z[1]-a[0]*a[1])*sg<=0: w.append((nm,sg,a,z))
            ok(f'{k} {r0}도: 크기 점 {len(H0)}개가 끄는 쪽으로 커지고 작아짐',len(H0)>0 and not w,(len(H0),w[:3]))
    # 8) 고치는 중에 HA가 저장된 설정을 다시 보내도 고치던 것이 남음 (다른 화면에서 저장했을 때)
    p.evaluate("ed.shut()"); p.evaluate(OPEN,C); p.wait_for_function("ed.sv&&ed.d"); r=p.evaluate("(c)=>{ed.edit(d=>{d.rooms[0].name='고치던 이름'});const o=structuredClone(c);o.rooms[0].name='밖에서 온 이름';ed.setConfig(o);const a=[ed.d.rooms[0].name,!!ed.dg?.open];return [...a,ed.out().rooms[0].name,ed.c.rooms[0].name]}",C); ok('고치는 중에 밖에서 온 설정이 덮지 않음',r==['고치던 이름',True,'고치던 이름','거실'],r)
    # 9) 형식표에 없는 속성은 어느 깊이에 있어도 빠지고, 빠졌다고 알려 줌
    BAD={**C,'zz0':1,'rooms':[{**R[0],'zz1':{'a':1}},R[1]],'devices':[{**DV[0],'zz2':'x'}],'furniture':[{'k':'sofa','x':2,'z':2,'zz3':[1]}],'plan':{'auto':True,'zz4':1},'info':{'zz5':1,'air':{'a':{'t':'sensor.t','zz6':1}}},'theme':{'preset':'gray','zz7':1}}
    p.evaluate("ed.shut()"); t=p.evaluate("(c)=>{const r=ed.vet(c);return [JSON.stringify(r.c),JSON.stringify({...r,c:0})]}",BAD); FZ={3}; L=[f'zz{i}' for i in range(8) if i not in FZ and f'"zz{i}":' in t[0]]; ok('표에 없는 속성이 모두 빠짐 (가구는 종류마다 달라 값만 검사함)',not L and '"sofa"' in t[0],(L,t[0][:300])); L=[f'zz{i}' for i in range(8) if i not in FZ and f'zz{i}' not in t[1]]; ok('빠진 속성을 모두 알려 줌',not L,(L,t[1][-600:]))
    # 10) 방이 어떤 길로 사라졌든 저장할 때 그 방의 기기와 센서도 정리됨 (지우기 단추를 거치지 않은 경우)
    p.evaluate(OPEN,C); p.wait_for_function("ed.sv&&ed.d"); r=p.evaluate("()=>{ed.d.rooms.splice(0,1);const c=ed.out();return [c.rooms.map(r=>r.id),c.devices.filter(v=>v.r==='a').length,c.devices.filter(v=>v.r==='b').length,!!c.info?.air?.a]}"); ok('사라진 방의 기기와 센서가 저장에 남지 않음',r==[['b'],0,sum(v['r']=='b' for v in DV),False],r)
    ok('편집 시험 중 화면 오류 없음',not PE(),PE()[:2]); b.close()
print('실패',bad); sys.exit(bool(bad))
