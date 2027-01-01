"""두 손가락(벌리기, 비틀기, 함께 끌기), 손가락이 들쭉날쭉할 때, 아이콘을 밀어 조절하기(보인 값과 실제 결과가 같은지), 커튼이 움직이는 동안의 표시"""
from et import *
import math,random
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:600]); c or bad.append(n)
T='2026-12-28T10:00:00Z'
C={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]},{'id':'b','name':'침실','rects':[[5,0,9,4]]}],'furniture':[{'k':'curtain','x':2,'z':0.1,'w':2,'e':'cover.c','sec':4}],
 'devices':[{'e':'light.dim','r':'a','n':'밝기등','p':[1.5,2],'dim':True},{'e':'fan.three','r':'a','n':'선풍기','p':[3.5,2],'steps':3},{'e':'cover.c','r':'b','n':'커튼','p':[7,2]}]}
SET="""([c,T])=>{const s=(e,v,a)=>({entity_id:e,state:v,attributes:{friendly_name:e,...a},last_changed:T,last_updated:T});H.states={...H.states,'light.dim':s('light.dim','on',{supported_color_modes:['brightness'],brightness:128}),'fan.three':s('fan.three','on',{supported_features:49,percentage:33,percentage_step:100/3}),'cover.c':s('cover.c','open',{supported_features:15,current_position:50})};
 document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;window.TO=[];v.addEventListener('hass-notification',e=>TO.push(e.detail.message));
 window.V=()=>{const g=card.v.goal;return {r:g.r,th:g.th,ph:g.ph,x:g.x,z:g.z}};window.CM=()=>calls.filter(c=>!/forecast|system_log/.test(JSON.stringify(c)));window.ST=(e,v,a)=>{const o=H.states[e];H={...H,states:{...H.states,[e]:{...o,state:v??o.state,attributes:{...o.attributes,...a},last_updated:new Date().toISOString()}}};card.hass=H}}"""
with sync_playwright() as pw:
    b,p=page(pw,393,852,True,draw=False); p.set_default_timeout(40000); p.evaluate(SET,[C,T]); p.wait_for_function("()=>card.v?.up"); settle(p,600); cd=p.context.new_cdp_session(p)
    ev=lambda k,P: cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(P)]})
    def home(): p.evaluate("()=>{card.v.popEnd?.(true);if(card.v.sel)card.v.pick(null);card.v.moved=false;card.v.frame(true);calls.length=0}"); settle(p,500)
    def two(A,Z,n=14):
        ev('touchStart',[A[0]]); ev('touchStart',A)
        for i in range(1,n+1): ev('touchMove',[tuple(a+(z-a)*i/n for a,z in zip(s,e)) for s,e in zip(A,Z)]); frames(p,1)
        r=p.evaluate('V()'); ev('touchEnd',[]); settle(p,500); return r
    # 벌리기와 오므리기: 벌린 만큼 가까워지고, 두 손가락 사이의 바닥은 제자리
    for nm,k in (('벌리면 확대',1.8),('오므리면 축소',.6)):
        home(); v0=p.evaluate('V()'); c=(196,170); d=50; g0=p.evaluate("([x,y])=>card.v.gnd(card.v.goal,x,y)",c); v1=two([(c[0]-d,c[1]),(c[0]+d,c[1])],[(c[0]-d*k,c[1]),(c[0]+d*k,c[1])]); g1=p.evaluate("([x,y])=>card.v.gnd(card.v.goal,x,y)",c)
        ok(f'두 손가락을 {nm}, 손가락 사이의 바닥은 제자리',abs(v0['r']/v1['r']/k-1)<.2 and math.dist(g0,g1)<.25 and abs(v0['th']-v1['th'])<.02,(v0,v1,g0,g1)); ok(f'{nm}: 누른 것이 없음',not p.evaluate('CM().length') and not p.evaluate('!!card.v.pop||!!card.v.sel'))
    home(); v0=p.evaluate('V()'); v1=two([(150,150),(240,150)],[(200,190),(290,190)]); ok('두 손가락을 함께 끌면 돌려 보기(거리는 그대로)',abs(v1['th']-v0['th'])>.1 and abs(v1['ph']-v0['ph'])>.05 and abs(v1['r']/v0['r']-1)<.06,(v0,v1))
    home(); v0=p.evaluate('V()'); a=math.radians(50); c=(196,170); d=55; ev('touchStart',[(c[0]-d,c[1])]); ev('touchStart',[(c[0]-d,c[1]),(c[0]+d,c[1])])
    for i in range(1,16): q=a*i/15; ev('touchMove',[(c[0]-d*math.cos(q),c[1]-d*math.sin(q)),(c[0]+d*math.cos(q),c[1]+d*math.sin(q))]); frames(p,1)
    v1=p.evaluate('V()'); ev('touchEnd',[]); settle(p,500); ok('두 손가락을 비틀면 그만큼 돎(거리는 그대로)',abs(abs(v1['th']-v0['th'])-a)<.25 and abs(v1['r']/v0['r']-1)<.1,(v0,v1))
    # 한 손가락을 먼저 뗀 뒤 남은 손가락이 움직여도 화면이 튀지 않음 (CDP로는 한 손가락만 뗄 수 없어 페이지 안에서 보냄)
    import wk; p.evaluate("(j)=>{(0,eval)(j)}",wk.TOUCH); vt=lambda k,P: p.evaluate("([k,P])=>window.__tch(k,P)",[k,[{'x':x,'y':y} for x,y in P]])
    home(); vt('touchStart',[(150,170)]); vt('touchStart',[(150,170),(240,170)])
    for i in range(1,10): vt('touchMove',[(150-i*4,170),(240+i*4,170)]); frames(p,1)
    vt('touchEnd',[(114,170)]); frames(p,2); ok('손가락 하나를 떼면 하나만 남음',p.evaluate('()=>card.v.P.size')==1,p.evaluate('()=>card.v.P.size')); v0=p.evaluate('V()')
    for i in range(1,8): vt('touchMove',[(114+i*12,170+i*6)]); frames(p,1)
    v1=p.evaluate('V()'); ok('남은 손가락이 움직여도 화면이 튀지 않음',all(abs(v0[k]-v1[k])<.02 for k in v0),(v0,v1)); vt('touchStart',[(198,212),(290,212)])
    for i in range(1,6): vt('touchMove',[(198,212),(290+i*8,212)]); frames(p,1)
    v2=p.evaluate('V()'); vt('touchEnd',[]); settle(p,400); ok('다시 두 손가락이 되면 이어서 확대',v2['r']<v1['r'] and abs(v2['r']/v1['r']-92/132)<.25,(v1,v2)); ok('다 떼면 남은 손가락이 없음',p.evaluate('()=>card.v.P.size')==0)
    # 아무렇게나 닿고, 하나씩 떨어짐
    R=random.Random(11); F=[]
    for n in range(80):
        on=[]
        for _ in range(R.randint(4,16)):
            a=R.random()
            if a<.3 and len(on)<4: on.append((R.randint(20,370),R.randint(50,275))); vt('touchStart',on)
            elif a<.5 and on: on.pop(); vt(R.choice(['touchEnd','touchEnd','touchCancel']),on)
            elif on: on=[(min(385,max(5,x+R.randint(-60,60))),min(275,max(5,y+R.randint(-60,60)))) for x,y in on]; vt('touchMove',on)
            if R.random()<.5: frames(p,1)
        vt('touchEnd',[]); s=p.evaluate("()=>{const v=card.v,g=v.goal;return {nan:['x','z','r','th','ph','ox','oy'].filter(k=>g[k]!=null&&!Number.isFinite(g[k])),r:g.r,ph:g.ph}}")
        if s['nan'] or not 4<=s['r']<=60 or not .04<=s['ph']<=1.3: F.append((n,s))
    settle(p,800); ok('손가락이 하나씩 떨어져도 보는 자리가 정상이고 남은 손가락이 없음',not F and p.evaluate('()=>card.v.P.size')==0,(F[:3],p.evaluate('()=>card.v.P.size')))
    # 아이콘 위에 한 손가락, 집 위에 한 손가락
    home(); q=p.evaluate("()=>{const r=card.v.mk.find(m=>m.v?.e==='light.dim')?.el.getBoundingClientRect()||card.v.ov.firstElementChild.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}"); v0=p.evaluate('V()'); v1=two([tuple(q),(q[0]+70,q[1]+20)],[(q[0]-40,q[1]),(q[0]+120,q[1]+20)]); ok('아이콘 위에서 벌려도 확대되고 눌리지 않음',v1['r']<v0['r']*.9 and not p.evaluate('CM().length') and not p.evaluate('!!card.v.pop'),(v0,v1,p.evaluate('CM()')))
    # 들쭉날쭉: 손가락 1~4개가 아무렇게나 닿고 떨어짐
    R=random.Random(7); F=[]
    for n in range(60):
        k=R.randint(1,4); P=[(R.randint(20,370),R.randint(60,270)) for _ in range(k)]; on=[]
        for q in P: on.append(q); ev('touchStart',on)
        for _ in range(R.randint(1,5)): on=[(min(385,max(5,x+R.randint(-45,45))),min(275,max(5,y+R.randint(-45,45)))) for x,y in on]; ev('touchMove',on)
        frames(p,1); ev('touchCancel' if R.random()<.25 else 'touchEnd',[]); s=p.evaluate("()=>{const v=card.v,g=v.goal;return {nan:['x','z','r','th','ph','ox','oy'].filter(k=>g[k]!=null&&!Number.isFinite(g[k])),r:g.r,ph:g.ph}}")
        if s['nan'] or not 4<=s['r']<=60 or not .04<=s['ph']<=1.3: F.append((n,s))
        if k>1 and p.evaluate('CM().length'): F.append((n,'두 손가락 이상인데 명령',p.evaluate('CM()'))); p.evaluate('calls.length=0')
        if k==1: p.evaluate("()=>{calls.length=0;card.v.popEnd?.(true)}")
    settle(p,800); ok('손가락이 들쭉날쭉해도 보는 자리가 정상',not F,F[:4]); ok('손을 다 떼면 남은 손가락이 없음',p.evaluate("()=>card.v.P.size")==0)
    home(); p.evaluate("()=>card.v.setLv(1)"); settle(p,400); y=p.evaluate("()=>card.v.hd.getBoundingClientRect().top+14"); ev('touchStart',[(150,y)])
    for i in range(1,7): ev('touchMove',[(150,y+i*12)])
    ev('touchEnd',[]); settle(p,500); ok('그 뒤에도 카드 끌기가 됨',p.evaluate('card.v.lv')==0)
    # 아이콘을 밀어 조절: 말풍선에 보인 값이 실제 결과가 됨. 선풍기는 HA처럼 올림으로 단을 정함
    p.evaluate("()=>card.v.pick('a')"); settle(p,800)
    for e,dy,want in (('light.dim',-60,None),('fan.three',-58,'2단'),('fan.three',-115,'3단')):
        p.evaluate("()=>{ST('fan.three','on',{percentage:33});calls.length=0;card.v.pend={};card.v.lvP={}}"); settle(p,300); q=p.evaluate("(e)=>{const r=card.v.mk.find(m=>m.v?.e===e).el.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",e); ev('touchStart',[q])
        for i in range(1,13): ev('touchMove',[(q[0],q[1]+dy*i/12)]); frames(p,1)
        t=p.evaluate("()=>card.v.S.querySelector('.vb')?.textContent"); ev('touchEnd',[]); settle(p,300); L=p.evaluate('CM()'); x=json.dumps(L); m=re.search(r'"(?:percentage|brightness_pct)": ?([\d.]+)',x)
        if e=='light.dim': ok('조명 아이콘을 밀면 말풍선의 밝기로 한 번 보냄',len(L)==1 and m and t==m[1]+'%',(t,x))
        else: n=math.ceil(float(m[1])*3/100-1e-9) if m else None; ok(f'선풍기 아이콘을 밀어 {want}에 맞추면 HA에서도 {want}',len(L)==1 and f'{n}단'==want,(t,x,n))
    # 커튼: 보낸 뒤 실제 위치가 오기 전까지 움직이는 모습
    p.evaluate("()=>card.v.pick('b')"); settle(p,500); p.evaluate("()=>{ST('cover.c','open',{current_position:0});ST('cover.c','closed');TO.length=0;calls.length=0;card.v.more('cover.c')}"); settle(p,1500); at=lambda:p.evaluate("()=>card.v.cvAt('cover.c')")
    p.evaluate("()=>[...card.v.S.querySelectorAll('.pp button')].find(b=>/열기/.test(b.textContent)).click()"); S=[]
    for _ in range(9): real(p,300,'커튼이 움직이는 시간'); S.append(round(at(),1)); TX=p.evaluate("()=>[card.v.S.querySelector('.pp .ps b').textContent,card.v.look(card.v.pop.v).t,card.v.st('cover.c').state]")
    ok('여는 동안 열린 정도가 이어서 늘어남',S==sorted(S) and S[-1]>S[0]+15 and S[0]<40,S); tx=p.evaluate("()=>card.v.S.querySelector('.pp .ps b').textContent"); ok('팝업에 여는 중이라고 나옴','여는 중' in TX[0],(tx,TX))
    p.evaluate("()=>[...card.v.S.querySelectorAll('.pp button')].find(b=>/멈춤/.test(b.textContent)).click()"); real(p,200,'멈춤'); a1=at(); real(p,900,'멈춘 뒤'); a2=at(); ok('멈추면 그 자리에 섬',abs(a1-a2)<1.5,(a1,a2)); p.evaluate("()=>ST('cover.c','open',{current_position:47})"); settle(p,300); ok('실제 위치가 오면 그 값',at()==47,at()); real(p,1400,'방금 온 위치와 함께 바뀐 상태는 새 움직임으로 보지 않음')
    p.evaluate("()=>ST('cover.c','closing')"); real(p,1500,'바깥에서 닫기 시작'); x=at(); p.evaluate("()=>ST('cover.c','closing')"); ok('바깥(리모컨)에서 움직여도 따라 움직임',x<47,x); p.evaluate("()=>ST('cover.c','unavailable')"); settle(p,300); ok('움직이다 끊기면 움직이는 표시를 그침',not p.evaluate("()=>!!card.v.cvMv('cover.c')")); ok('엉뚱한 알림이 없음',not p.evaluate('TO'),p.evaluate('TO'))
    ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
