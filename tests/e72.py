"""3D가 뜨자마자 쉬지 않고 만져도 곧 부드러워지는지: 가벼운 모델이 바로 만들어지고, 느린 기기는 움직이는 동안의 해상도를 바로 낮추고, 손을 쉬면 정확히 잼.
예전에는 둘 다 손을 쉴 때까지 미뤄, 계속 만지면 몇 분이 지나도 무거운 채였음"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:600]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,393,852,True,draw=False); p.set_default_timeout(90000); c=json.load(open(FX+'auto.json')); cd=p.context.new_cdp_session(p); T=lambda k,P:cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':P})
    p.evaluate("(c)=>{localStorage.removeItem('hd3d_q');document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';window.cw=v;v.setConfig({...c,touch:'3d'});v.hass=H;document.body.append(v)}",c); p.wait_for_function("()=>cw.v?.up")
    p.evaluate("()=>{const v=cw.v;window.T0=performance.now();window.G={};v.probe=((f)=>function(){G.p=(G.p||0)+1;return f.call(this)})(v.probe);const g=setInterval(()=>{if(v.lgK===null&&!G.lo){G.lo=performance.now()-T0;clearInterval(g)}},20)}")
    for i in range(10): # 뜨자마자 쉬지 않고 집을 돌림
        x0=120+(i%2)*150; T('touchStart',[{'x':x0,'y':400}])
        for q in range(1,6): T('touchMove',[{'x':x0+(18*q if i%2==0 else -18*q),'y':400}]); real(p,16,'손가락이 움직이는 간격')
        T('touchEnd',[])
    r=p.evaluate("()=>({...G,n:cw.v.bkd.filter(m=>m.userData.lo).length,t:performance.now()-T0})"); ok('계속 만지는 중에도 가벼운 모델이 만들어짐',r.get('lo') and r['lo']<r['t']-200 and r['n']>3,r)
    # 손을 한 번도 쉬지 않아도: 늘 방금 만진 것으로 해 두고 처음부터 다시 만듦
    r=p.evaluate("async()=>{const v=cw.v;for(const m of v.bkd){if(m.userData.hi)m.geometry=m.userData.hi;delete m.userData.lo}const g=setInterval(()=>{v.dT=performance.now()},15);v.dT=performance.now();const t=performance.now();v.thin();while(v.lgK&&performance.now()-t<6000)await new Promise(r=>setTimeout(r,20));clearInterval(g);return [Math.round(performance.now()-t),v.lgK===null,v.bkd.filter(m=>m.userData.lo).length]}"); ok('손을 한 번도 쉬지 않아도 만들어짐',r[1] and r[2]>3,r)
    # 아직 재지 않은 느린 기기: 움직이는 열두 장만에 해상도를 낮춤. 빠른 기기는 그대로
    f=lambda ms: p.evaluate("(ms)=>{const v=cw.v,a=[v.qm1,v.mvg,v.lt];v.qm1=1;v.mvg=true;v.lt=1;v.qnA=null;for(let i=0;i<12;i++)v.qNow(ms);const r=v.qm1;[v.qm1,v.mvg,v.lt]=a;v.qnA=null;return r}",ms); R=[f(8.3),f(16.7),f(26),f(50)]; ok('실제 프레임으로 바로 맞춤: 120·60fps는 그대로, 38fps와 20fps는 낮춤',R[:2]==[1,1] and R[3]<R[2]<1,R)
    p.evaluate("()=>{cw.v.qd=false;cw.v.qm1=.65}"); p.evaluate("()=>{cw.v.sc1=1;clearTimeout(cw.v.pbT);cw.v.probe()}"); p.wait_for_function("()=>cw.v.qd",timeout=60000); ok('손을 쉬면 정확히 재서 정함',p.evaluate("()=>!!JSON.parse(localStorage.getItem('hd3d_q')||'0')")); ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
