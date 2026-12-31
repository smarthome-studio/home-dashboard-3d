"""4차 감사(1.6.2 뒤): 움직이는 문의 반대 조작, 한쪽만 되는 기기, 상태를 모를 때의 말, 늦게 실패한 되돌려보기, 올리는 중 지운 사진 액자"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:800]); c or bad.append(n)
T_='custom:home-dashboard-3d'; BASE={'type':T_,'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}]}
st=lambda e,s,**a:{'entity_id':e,'state':s,'attributes':{'friendly_name':'이름 '+e.split('.')[1],**a},'last_changed':'2026-12-28T10:00:00Z','last_updated':'2026-12-28T10:00:00Z'}
MK="""([c,S])=>{for(const s of S)H.states[s.entity_id]=s;H.states={...H.states};window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig(structuredClone(c));window.SENT=[];const h={...H,callService:(d,s,x)=>{if(d!=='system_log')SENT.push([s,x]);return Promise.resolve()}};v.hass=h;document.body.append(v)}"""
OPEN="async(c)=>{ed.dg&&ed.shut();ed.setConfig(c);ed.sp3=false;await ed.open();await __h3d.wait(100)}"
dv=lambda e,n='기기',**k:{'e':e,'r':'a','n':n,'p':[1,1],**k}
with sync_playwright() as pw:
    b,p=page(pw,1100,800,draw=False)
    def card(devs,S,**k): p.evaluate(MK,[{**BASE,'devices':devs,**k},S]); p.wait_for_function("cw.v?.up&&cw.v.devs"); settle(p,100)
    def pop(e): p.evaluate("e=>cw.v.more(e)",e); settle(p,150)
    BT="()=>Object.fromEntries([...cw.v.pop.el.querySelectorAll('button')].filter(b=>b.offsetWidth).map(b=>[b.textContent.trim(),b.disabled]))"
    # 움직이는 중에는 위치를 몰라도, 0이나 100이어도 반대로 돌릴 수 있음. 멈춘 것은 예전처럼 끝에서 잠김
    r=[]
    for s,k in (('closing',{}),('closing',{'current_position':100}),('opening',{'current_position':0}),('open',{'current_position':100}),('closed',{'current_position':0})):
        card([dv('cover.b','블라인드')],[st('cover.b',s,supported_features=15,**k)]); pop('cover.b'); q=p.evaluate(BT); r.append([q.get('열기'),q.get('닫기')])
    ok('닫히는 중에는 열기, 열리는 중에는 닫기를 누를 수 있음',r==[[False,False]]*3+[[True,False],[False,True]],r)
    # 기울기 위치만 되는 블라인드
    card([dv('cover.b','블라인드')],[st('cover.b','open',supported_features=128,current_tilt_position=40)]); pop('cover.b')
    r=p.evaluate("()=>{const i=cw.v.pop.el.querySelector('input[type=range]');if(!i?.offsetWidth)return null;const v=+i.value;i.value=70;i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}));return v}"); settle(p,600); r=[r,p.evaluate("SENT")]; ok('기울기 위치만 되는 블라인드도 막대로 조절함',r==[40,[['set_cover_tilt_position',{'entity_id':'cover.b','tilt_position':70}]]],r)
    # 짧게 누르기: 기기가 못 하는 명령은 보내지 않고 팝업을 엶
    r=[]
    for e,s,F in (('cover.b','closed',4),('cover.b','closed',2),('cover.b','open',1),('cover.b','closed',1),('cover.b','open',2)):
        card([dv(e)],[st(e,s,supported_features=F)],tap='toggle'); a=p.evaluate("()=>{const v=cw.v,a=v.pop;v.popEnd(true);v.tap(v.devs[0]);return [!!a,!!v.pop]}"); settle(p,150); r.append([p.evaluate("SENT.map(q=>q[0])"),a[1]])
    ok('한쪽만 되는 커튼은 되는 쪽만 바로 움직이고, 안 되는 쪽은 팝업',r==[[[],True]]*3+[[['open_cover'],False],[['close_cover'],False]],r)
    r=[]
    for s,F in (('on',256),('off',128)):
        card([dv('media_player.t')],[st('media_player.t',s,supported_features=F)],tap='toggle'); p.evaluate("()=>{cw.v.tap(cw.v.devs[0]);cw.v.tap(cw.v.devs[0])}"); settle(p,150); r.append(p.evaluate("SENT.map(q=>q[0])"))
    ok('한쪽만 되는 TV를 응답 전에 또 눌러도 안 되는 명령은 안 나감',r==[['turn_off'],['turn_on']],r)
    # 상태를 모르는 청소기
    card([dv('vacuum.r')],[st('vacuum.r','unknown',supported_features=8212)]); pop('vacuum.r'); r=p.evaluate(BT); ok('상태를 모르는 청소기도 멈추고 충전대로 보낼 수 있음',r.get('잠시 멈춤') is False and r.get('충전대로 보내기') is False,r)
    # 모르는 것을 꺼졌다거나 작동 중이라고 하지 않음
    card([dv('switch.s','매트',any={'왼쪽':'sensor.l','오른쪽':'sensor.r'})],[st('switch.s','off'),st('sensor.l','unknown'),st('sensor.r','0')]); r=[p.evaluate("cw.v.look(cw.v.devs[0]).t")]; pop('switch.s'); r+=[p.evaluate("cw.v.pop.el.innerText")]; ok('일부를 모르는 기기는 알 수 없음, 그 줄은 정보 없음',r[0]=='알 수 없음' and '정보 없음' in r[1] and '알 수 없음' in r[1],r)
    r=[]
    for s in ('off','unknown','5'): card([dv('sensor.f','냉장고',txt=[['냉장','sensor.c']])],[st('sensor.f',s),st('sensor.c','3')]); pop('sensor.f'); r.append([w for w in ('꺼짐','알 수 없음','작동 중') if w in p.evaluate("cw.v.pop.el.innerText")])
    ok('값을 보여 주는 기기의 머리글이 실제 상태와 같음',r==[['꺼짐'],['알 수 없음'],['작동 중']],r)
    card([dv('climate.x_boilreo','보일러',boiler=True)],[st('climate.x_boilreo','unknown',hvac_modes=['off','heat'],current_temperature=20,temperature=22,min_temp=5,max_temp=35)]); p.evaluate("cw.v.pick?.('a')??0"); r=p.evaluate("()=>{const v=cw.v,x=v.ctl(v.devs[0]);const o=x.el??x;document.body.append(o);v.sync();return o.innerText+'|'+v.look(v.devs[0]).t}"); ok('상태를 모르는 보일러를 꺼짐이라고 하지 않음','꺼짐' not in r and '알 수 없음' in r,r)
    # 앞서 연 되돌려보기가 늦게 실패해도 새로 연 것은 그대로
    card([dv('light.living','등')],[]); r=p.evaluate("""async()=>{const v=cw.v,T=[];v.toast=(m)=>T.push(m);let no;v.h={...v.h,callWS:()=>new Promise((_,r)=>{no=r})};const a=v.rpOpen(0),n1=no;v.rpClose();v.h={...v.h,callWS:async()=>({})};await v.rpOpen(0);const R=v.rp;n1(new Error('x'));await a;const o=[!!R&&v.rp===R,T.length];v.rpClose();v.h={...v.h,callWS:()=>new Promise((_,r)=>{no=r})};const c=v.rpOpen(0);no(new Error('y'));await c;return [...o,!v.rp,T.length]}"""); ok('앞의 되돌려보기가 늦게 실패해도 새로 연 화면은 닫히지 않고, 지금 것이 실패하면 알림',r==[True,0,True,1],r)
    p.evaluate("cw.remove()")
    # 사진을 올리는 사이 액자를 지우면 까닭을 알려 줌
    p.evaluate(OPEN,{**BASE,'furniture':[{'k':'photo','x':1,'z':1}]}); r=p.evaluate("""async()=>{const W=[];addEventListener('hass-notification',e=>W.push(e.detail.message));ed.tab='fur';ed.pick({t:'fur',i:0});let go;ed.hs={...ed.hs,fetchWithAuth:()=>new Promise(r=>{go=()=>r(new Response(JSON.stringify({id:'abc'}),{status:200}))})};ed.pick({t:'fur',i:0});const c=document.createElement('canvas');c.width=c.height=8;const B=await new Promise(r=>c.toBlob(r)),i=[...ed.sd.querySelectorAll('input[type=file]')].find(x=>x.accept==='image/*'),D=new DataTransfer();D.items.add(new File([B],'a.png',{type:'image/png'}));i.files=D.files;i.dispatchEvent(new Event('change'));for(let k=0;k<99&&!go;k++)await new Promise(r=>setTimeout(r,20));ed.edit(()=>{ed.d.furniture.splice(0,1)});go();for(let k=0;k<99&&!W.length;k++)await new Promise(r=>setTimeout(r,20));return [W,ed.d.furniture.length]}"""); ok('사진을 올리는 사이 액자를 지우면 다시 고르라고 알림',len(r[0])==1 and '다시 골라' in r[0][0] and r[1]==0,r)
    b.close()
print('실패',bad); sys.exit(1 if bad else 0)
