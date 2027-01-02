"""목록 카드(폰)와 3D가 함께 움직임, 눈과 비의 넓이: 끄는 동안 움직이는 것은 계속·집은 안 그림, 놓으면 바로 출발, 맨 위로 올려도 집은 그대로, 확대해 둔 화면 유지, 어느 거리에서도 눈이 화면 끝까지·같은 빽빽함, 집 위에는 안 내림"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:600]); c or bad.append(n)
C={'type':'custom:home-dashboard-3d','weather':'weather.home','rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]},{'id':'b','name':'침실','rects':[[5,0,9,4]]}],'furniture':[{'k':'fan','x':2.5,'z':2,'e':'fan.a','room':'a'}]}
MK="""([c,w,fan])=>{const at={friendly_name:'x',temperature:3,last:1},T='2026-12-28T10:00:00Z',s=(e,v,a={})=>({entity_id:e,state:v,attributes:{...at,...a},last_changed:T,last_updated:T});H.states={...H.states,'weather.home':s('weather.home',w),'fan.a':s('fan.a',fan,{percentage:50})};window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig(structuredClone(c));v.hass=H;document.body.append(v)}"""
# 장마다: 집까지 그린 횟수(보통 층), 움직이는 것만 그린 횟수, 날씨 시계, 팬 각도, 보는 자리
SPY="""()=>{const v=cw.v,R=v.R,r0=R.render;window.N={full:0,lite:0};R.render=function(s,c){if(s===v.sc&&!s.overrideMaterial)c.layers.mask&1?N.full++:N.lite++;return r0.call(this,s,c)};window.SEE=()=>({full:N.full,lite:N.lite,t:v.fxT,fan:(v.fans||[]).map(f=>f.H.rotation[f.ax||'y'])[0]||0,V:['x','z','r','th','ph','ox','oy'].map(k=>+(v.view[k]||0).toFixed(2)),G:['x','z','r','th','ph','ox','oy'].map(k=>+(v.goal[k]||0).toFixed(2)),sdg:v.sdg,lv:v.lv})}"""
with sync_playwright() as pw:
    b,p=page(pw,393,852,True,draw=False); cd=p.context.new_cdp_session(p)
    def house(w,fan='off'):
        p.evaluate(MK,[C,w,fan]); p.wait_for_function("()=>cw.v?.up",timeout=60000); settle(p,1000); p.evaluate(SPY)
    touch=lambda k,P:cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':x,'y':y} for x,y in P]})
    def drag(to):
        """손가락으로 끌다가 멈춰 있는 동안(mid)과 놓은 직후 아직 카드가 움직이는 동안(go)을 봄"""
        q=p.evaluate("()=>{const h=cw.v.hd.getBoundingClientRect();return [h.x+60,h.y+20,cw.v.shs,cw.v.lv]}"); d=q[2][q[3]]-q[2][to]; touch('touchStart',[q[:2]])
        for i in range(1,9): touch('touchMove',[(q[0],q[1]+d*i/8)])
        p.wait_for_function("()=>cw.v.sdg"); frames(p,4); a=p.evaluate("SEE()"); real(p,700,'손가락을 대고 있는 시간'); m=p.evaluate("SEE()")
        p.evaluate("()=>{const v=cw.v,a=JSON.stringify(SEE().V);window.GO=null;const f=()=>{const s=SEE();if(!s.sdg){GO??=false;return}if(JSON.stringify(s.V)!==a)GO=true;else requestAnimationFrame(f)};const o=new MutationObserver(()=>{if(v.S.classList.contains('sgo')){o.disconnect();f()}});o.observe(v.S,{attributes:true})}")
        touch('touchEnd',[]); p.wait_for_function("()=>!cw.v.sdg&&GO!==null",timeout=20000); settle(p,600); return a,m,p.evaluate("GO"),p.evaluate("SEE()")
    # 1. 끄는 동안
    house('snowy'); a,m,go,e=drag(0); ok('끄는 동안 눈이 계속 내림',m['t']>a['t'] and m['lite']>a['lite'],(a,m)); ok('끄는 동안 집은 다시 그리지 않음',m['full']==a['full'],(a,m)); ok('손을 떼면 카드가 움직이는 동안 집도 출발',go is True or SLOW,go); ok('내린 자리에서 집이 갈 곳까지 감',e['lv']==0 and e['V']==e['G'],e)
    a,m,go,e=drag(1); ok('중간으로 올릴 때도 눈이 계속 내리고 집이 함께 출발',m['t']>a['t'] and (go is True or SLOW),(a,m,go))
    house('sunny','on'); a,m,_,_=drag(0); ok('끄는 동안 팬이 계속 돎',m['fan']!=a['fan'] and m['full']==a['full'],(a,m)); drag(1)
    house('sunny'); a,m,_,_=drag(0); ok('움직이는 것이 없으면 끄는 동안 아무것도 그리지 않음',m['full']==a['full'] and m['lite']==a['lite'],(a,m)); drag(1)
    # 2. 맨 위로 올림: 집이 보이는 자리는 중간일 때와 같으므로 그대로
    v0=p.evaluate("SEE().V"); _,_,go,e=drag(2); ok('맨 위로 올려도 집은 그대로',e['lv']==2 and go is False and e['V']==v0,(v0,go,e)); _,_,go,e=drag(1); ok('맨 위에서 중간으로 내려도 집은 그대로',go is False and e['V']==v0,(v0,go,e))
    # 놓은 뒤 집이 함께 움직이는 동안: 화면이 바뀌는 모든 장에 집을 그림. 한 장씩 건너뛰면 60Hz 화면에서 1초에 30장이 되어 끊겨 보임
    r=p.evaluate("""async()=>{const v=cw.v,r0=v.R.render,q0=v.ql;let n=0,t=0,on=false;v.ql=5;v.R.render=function(s,c){if(s===v.sc&&!s.overrideMaterial&&(c.layers.mask&1))n++};const tick=v.tick;v.tick=function(x){const a=JSON.stringify(v.view),b=n,g=v.sgo;tick.call(this,x);if(g&&v.sgo&&JSON.stringify(v.goal)!==a){t++;if(n===b)t+=1000}};v.shSet(0);await new Promise(r=>setTimeout(r,900));v.R.render=r0;delete v.tick;v.ql=q0;v.shSet(1);await new Promise(r=>setTimeout(r,900));return [t%1000,t/1000|0]}"""); ok('패널과 함께 집이 움직이는 동안 건너뛰는 장이 없음',r[0]>=3 and r[1]==0,r); settle(p,800)
    # 3. 확대·이동해 둔 화면
    p.evaluate("()=>{const v=cw.v;v.goal.r*=.6;v.goal.x+=1;v.goal.th+=.3;v.moved=true;v.dirty()}"); settle(p,1200); z=p.evaluate("SEE().V")
    for to,n in ((2,'맨 위로'),(1,'다시 중간으로'),(0,'아래로'),(1,'다시 중간으로')):
        _,_,_,e=drag(to); ok(f'확대해 둔 화면을 {n} 옮겨도 크기·각도·보던 곳이 그대로',e['V'][:5]==z[:5],(z,e['V']))
    ok('중간으로 돌아오면 높이도 처음과 같음',e['V']==z,(z,e['V']))
    p.evaluate("()=>{cw.v.setLv(2)}"); settle(p,500); p.evaluate("()=>{cw.v.setLv(1)}"); settle(p,500); ok('단추로 올리고 내려도 같음',p.evaluate("SEE().V")==z,p.evaluate("SEE().V"))
    # 4. 눈과 비의 넓이. 화면 네 모서리가 가리키는 땅이 모두 내리는 곳 안(옅어지기 전)에 있어야 함
    house('snowy')
    R=p.evaluate("""()=>{const v=cw.v,O=[],f0=v.view.r;for(const m of [.3,.6,1,1.6,2.4])for(const ph of [.2,.6,1])for(const dx of [0,4]){Object.assign(v.view,{r:f0*m,ph,x:4.5+dx});v.fxA();const A=v.fxW,r=A.r.value.y,c=A.c.value;let far=0;for(const x of [0,v.W])for(const y of [0,v.H]){const g=v.gnd(v.view,x,y);if(g)far=Math.max(far,Math.hypot(g[0]-c.x,g[1]-c.z)/r)}O.push([m,ph,dx,+far.toFixed(2),...A.L.map(q=>[q.g.instanceCount*25/(4*A.r.value.x**2)*q.g.drawRange.count/q.k/(q.N*q.am.value),A.r.value.z<1,q.g.instanceCount*q.g.drawRange.count/q.k/(q.N*q.am.value/25)])])}return O}""")
    low=[q for q in R if q[1]<1]; ok('어느 거리에서도 눈과 비가 화면 끝까지',all(q[3]<=1 for q in low),[q[:4] for q in low if q[3]>1]); ok('거리가 달라도 같은 빽빽함 (가장 멀 때만 듬성해짐)',all(abs(d-1)<.03 or cap for q in R for d,cap,_ in q[4:]) and not any(cap for q in R if q[0]<=1 for _,cap,_ in q[4:]) and all(n<4200 for q in R for _,_,n in q[4:]),[q for q in R if q[0]<=1][:4])
    b.close(); b,p=page(pw,700,620); p.evaluate(MK,[C,'pouring','off']); p.wait_for_function("()=>cw.v?.up",timeout=90000); settle(p,1500)
    G=p.evaluate("""()=>{const v=cw.v;Object.assign(v.view,{r:v.view.r*2});Object.assign(v.goal,v.view);v.moved=true;const w=v.cv.width,h=v.cv.height,c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d',{willReadFrequently:true}),D=[];v.draw(1);v.draw(1,true);for(let i=0;i<8;i++){v.fxTick(.05);v.draw(1,true);g.drawImage(v.cv,0,0);D.push(g.getImageData(0,0,w,h).data)}
      const mv=(x0,y0,x1,y1)=>{let n=0,t=0;for(let y=y0|0;y<y1;y+=2)for(let x=x0|0;x<x1;x+=2){const i=(y*w+x)*4;let a=255,b=0;for(const d of D){a=Math.min(a,d[i+2]);b=Math.max(b,d[i+2])}t++;if(b-a>10)n++}return n/t};const q=.22,k=w/v.W,P=v.prj(v.view,4.5,.02,2),s=8*k;return {corner:[mv(0,0,w*q,h*q),mv(w*(1-q),0,w,h*q),mv(0,h*(1-q),w*q,h),mv(w*(1-q),h*(1-q),w,h)].map(x=>+x.toFixed(3)),room:+mv(P[0]*k-s,P[1]*k-s,P[0]*k+s,P[1]*k+s).toFixed(3)}}""")
    # 5. 확대·축소하는 동안 알갱이가 제자리에 있어야 함(넓이가 바뀌는 순간 모양이 통째로 바뀌면 안 됨). 같은 자리에서 넓이만 바꿔 그린 두 장의 차이를, 3초 지나 모두 바뀐 것과 견줌(1에 가까우면 통째로 바뀐 것)
    for st in ('snowy','pouring'):
        p.evaluate(MK,[C,st,'off']); p.wait_for_function("()=>cw.v?.up",timeout=90000); settle(p,1500); J=p.evaluate("""()=>{const v=cw.v,c=document.createElement('canvas'),w=c.width=v.cv.width>>1,h=c.height=v.cv.height>>1,g=c.getContext('2d',{willReadFrequently:true}),O=[];v.moved=true;const r0=v.view.r;for(const o of v.sc.children)if(o!==v.wxG){o.visible=false;Object.defineProperty(o,'visible',{get:()=>false,set(){}})}for(const o of Object.values(v.wxGd))if(o.isMesh)Object.defineProperty(o,'visible',{get:()=>false,set(){}});v.sc.background=null;/* 눈과 비만 남김 */const sh=()=>{v.kept=false;v.draw(1);g.drawImage(v.cv,0,0,w,h);return g.getImageData(0,0,w,h).data},df=(a,b)=>{let n=0;for(let k=1;k<a.length;k+=4)n+=Math.abs(a[k]-b[k]);return n/(w*h)};for(const m of [.3,.5,.8,1,1.5]){const r=r0*m;v.view.r=r;v.fxTick(0);const A=sh();let d=0;for(const q of [1.06,1.15,1.3]){v.view.r=r*q;v.fxTick(0);v.view.r=r;d=Math.max(d,df(A,sh()))}v.fxTick(0);v.fxU.t.value+=3;const all=df(A,sh());O.push(+(d/all).toFixed(2))}return O}""")
        ok(f'{st}: 확대·축소로 넓이가 바뀌어도 보이던 알갱이는 제자리',max(J)<.1,J); print('   ',J)
    ok('멀리서 봐도 네 모서리에 비가 내림',all(x>.004 for x in G['corner']),G); ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); print('   ',G); b.close()
print('실패',bad); sys.exit(bool(bad))
