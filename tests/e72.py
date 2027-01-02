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
    r=p.evaluate("()=>cw.v.fans.flatMap(f=>{const a=[];f.H.traverse(o=>{if(o.isMesh)a.push(o.receiveShadow)});return a})"); ok('천장 팬을 한 덩어리로 합쳐도 그림자를 안 받음(받으면 흰 팬이 회색이 됨)',len(r)>0 and not any(r),r)
    # 흉내 낸 프레임 시간으로 움직이는 동안 맞추는 것. f(무거움)은 (해상도, 계절 그림)마다 걸리는 시간
    GO="""(src)=>{const v=cw.v,K=['qm1','sqk','mvg','lt','qd','qnA','qn0','qnS','qnB','qnM'],a=K.map(k=>v[k]),ls=localStorage.getItem('hd3d_q'),f=eval(src);Object.assign(v,{qm1:1,sqk:1,mvg:true,lt:1,qd:true,qnA:null,qn0:null,qnS:false,qnB:0,qnM:0});let n=0,when=null;for(;n<400;n++){v.qNow(f(n,v.qm1,v.sqk));if(when==null&&v.qm1<1)when=n}const r=[+v.qm1.toFixed(2),v.sqk,when,JSON.parse(localStorage.getItem('hd3d_q')||'{}').m??null];K.forEach((k,i)=>v[k]=a[i]);ls==null?localStorage.removeItem('hd3d_q'):localStorage.setItem('hd3d_q',ls);return r}"""
    f=lambda s:(p.evaluate("()=>localStorage.removeItem('hd3d_q')"),p.evaluate(GO,s))[1]
    R=[f('()=>8.3'),f('()=>16.7'),f('n=>n%40===9?60:16.7'),f('n=>n<10?60:16.7')]; ok('빠른 기기는 그대로: 120·60장, 가끔 한 번 끊김, 뜬 직후의 끊김',all(x[:3]==[1,1,None] for x in R),R)
    r=f('(n,q)=>q<.9?16.7:20'); ok('초당 50장(예전에는 놓침): 서른 장 안에 낮추고 기억함',r[0]==.8 and r[1]==.7 and r[2]<30 and r[3]==.8,r)
    r=f('(n,q)=>q<.9?16.7:n%4?16.7:33.4'); ok('넉 장에 한 장씩 빠짐(가운데 값은 멀쩡)',r[0]==.8 and r[2]<60,r)
    r=f('(n,q,s)=>s<1?16.7:22'); ok('계절 그림이 무거운 것도 풀림',r[1]==.7 and r[3] is not None,r)
    r=f('(n,q)=>q<.6?16.7:50'); ok('많이 느리면 끝까지',r[0]==.5 and r[3]==.5,r)
    r=f('(n,q)=>n<150?33.3:q<.9?16.7:22'); ok('30장으로 묶였다가 풀린 뒤에도 다시 맞춤',r[0]==.8 and r[3]==.8,r)
    r=f('()=>33.3'); ok('저전력 모드(늘 30장)는 낮춰도 소용없으니 선명하게 되돌림',r[:2]==[1,1] and r[3] is None,r)
    # 계절 그림: 느리다고 알려 오면 정말 작게 그리고, 그동안에도 비어 보이지 않음
    p.evaluate("()=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';window.cw=v;v.setConfig({...CF,season:{on:true,event:'on'}});v.hass=H;document.body.append(v)}".replace('CF',json.dumps(c))); p.wait_for_function("()=>cw.v?.up&&cw.v.sea&&cw.v.sea.nd>2",timeout=90000)
    Z="()=>{const s=cw.v.sea;return [s.k,s.pt.width,s.bg.width]}"; a=p.evaluate(Z); p.evaluate("()=>{window.NN=cw.v.sea.nd;cw.v.sqk=.7;cw.v.sea.act=performance.now();cw.v.sea.wake()}"); p.wait_for_function("()=>cw.v.sea.nd>NN+1"); d=p.evaluate(Z); ok('계절 그림의 해상도가 실제로 낮아지고 하늘은 그대로',a[0] and a[1]>0 and 0<d[1]<=a[1] and d[2]==a[2] and (d[0]<a[0] or a[0]<=1.6),[a,d])
    p.evaluate("()=>{cw.v.qd=false;cw.v.qm1=.65}"); p.evaluate("()=>{cw.v.sc1=1;clearTimeout(cw.v.pbT);cw.v.probe()}"); p.wait_for_function("()=>cw.v.qd",timeout=60000); ok('손을 쉬면 정확히 재서 정함',p.evaluate("()=>!!JSON.parse(localStorage.getItem('hd3d_q')||'0')")); ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
