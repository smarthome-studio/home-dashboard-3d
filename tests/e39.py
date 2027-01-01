"""폰의 아래 카드(시트)를 손가락으로 끌기: 짧게 튕김, 천천히 끌기, 목록 당기기, 위로 펼치기, 끌다가 놓기, 기기가 켜지지 않는지"""
from et import *
import time
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:400]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,393,852,True,draw=False); c=json.load(open(ROOT+'tests/fixtures/auto.json'))
    p.evaluate("""(c)=>{for(const v of c.devices)H.states[v.e]||={entity_id:v.e,state:'on',attributes:{friendly_name:v.n||v.e},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};for(let i=0;i<14;i++){const e='light.z'+i;H.states[e]={entity_id:e,state:'off',attributes:{friendly_name:'등 '+i,supported_color_modes:i%2?['brightness']:['onoff'],brightness:120},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};c.devices.push({e,r:c.rooms[3].id,n:'등 '+i,p:[1+i*.1,1]})}document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;window.RR=c.rooms[3].id}""",c); p.wait_for_function("card.v?.up",timeout=60000); settle(p,500); p.evaluate("()=>{card.v.R.render=()=>{};card.v.pick(RR)}") # 3D 그리기를 멈춰야 손가락 시간이 실제와 맞음
    settle(p,10); settle(p,500)
    cd=p.context.new_cdp_session(p)
    def sw(x,y,d,ms,hold=0,mid=None):
        T=time.time(); t=lambda k,P,at: cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':a,'y':b2} for a,b2 in P],'timestamp':T+at/1000}); t('touchStart',[(x,y)],0); n=max(3,ms//16); m=None
        for i in range(1,n+1): t('touchMove',[(x,y+d*i/n)],ms*i/n)
        if mid: frames(p,3); m=p.evaluate(mid) # 끄는 도중: 손가락을 따라 화면이 그려진 뒤에 봄 (끄는 동안은 멈추지 않으므로 settle을 못 씀)
        t('touchEnd',[],ms+hold); settle(p,420); return (p.evaluate("card.v.lv"),m) if mid else p.evaluate("card.v.lv")
    def at(s,lv=1,top=0): p.evaluate("([l,t])=>{card.v.setLv(l);card.v.bd.scrollTop=t}",[lv,top]); settle(p,330); return p.evaluate("(s)=>{const q=card.v.S.querySelector(s).getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}",s)
    TILE=p.evaluate("()=>{card.v.setLv(1);const B=card.v.bd.getBoundingClientRect();const e=[...card.v.bd.querySelectorAll('button')].find(b=>{const r=b.getBoundingClientRect();return r.top>B.top&&r.bottom<B.bottom&&r.width>60});e.id='tileT';return e.className}"); print('칸',TILE)
    for nm,s,d,ms,w in (('제목을 20px 튕겨 내림','.hd h2',20,60,0),('제목을 60px 내림','.hd h2',60,160,0),('접기 단추 위에서 내림','.hd .fd',60,160,0),('목록 제목에서 50px 당김','.bd h3',50,140,0),('기기 칸 위에서 60px 당김','#tileT',60,160,0),('제목을 튕겨 올림','.hd h2',-25,60,2),('기기 칸 위에서 밀어 올림','#tileT',-60,150,2)):
        q=at(s); r=sw(q[0],q[1],d,ms); settle(p,300); ok(nm,r==w and not p.evaluate('!!card.v.pop'),(r,p.evaluate('!!card.v.pop')))
    q=at('.hd h2'); y=p.evaluate("()=>card.v.hd.getBoundingClientRect().top+9"); r=sw(q[0],y,15,50); ok('손잡이를 15px 내려도 커지지 않고 내려감',r==0,r)
    q=at('.hd h2'); r=sw(q[0],q[1],10,900,300); ok('10px 천천히 건드린 것은 그대로',r==1,r); q=at('.hd h2',2); r=sw(q[0],q[1],520,260); ok('크게에서 끝까지 내리면 한 번에 접힘',r==0,r); q=at('.hd h2',0); r=sw(q[0],q[1],-520,300); ok('접힘에서 끝까지 올리면 한 번에 크게',r==2,r)
    q=at('.hd h2'); r=sw(q[0],q[1],80,400,200,"()=>[card.v.segE.getBoundingClientRect().top-card.v.bd.parentNode.getBoundingClientRect().top,card.v.shs[1]]"); ok('끄는 동안 카드가 손가락을 따라 움직임',abs(r[1][1]-r[1][0]-74)<12,r); q=at('.hd h2'); T=p.evaluate("()=>card.v.S.style.getPropertyValue('--sh')"); sw(q[0],q[1],8,500,300); ok('조금 끌다 놓으면 제자리로',p.evaluate("()=>card.v.S.style.getPropertyValue('--sh')")==T)
    # 폰이 버벅이지 않으려면: 끄는 동안 높이(--sh, 모든 요소의 스타일을 다시 계산하게 함)를 바꾸지 않고 집도 다시 그리지 않음(움직이는 눈·팬은 보관한 집 위에 그것만 그림, e57). 놓으면 다시 그림
    for lv,d,n in ((1,150,'내리는'),(1,-150,'올리는'),(2,200,'크게에서 내리는')):
        q=at('.hd h2',lv); p.wait_for_function("()=>!card.v.sdg"); p.evaluate("()=>{const R=card.v.R;R.R1??=R.render;window.N3=window.NS=0;R.render=(...a)=>{N3++;if(card.v.sdg&&a[0]===card.v.sc&&a[1].layers.mask&1)NS++;return R.R1(...a)};window.SH=[];const o=new MutationObserver(()=>SH.push(card.v.S.style.getPropertyValue('--sh')));o.observe(card.v.S,{attributes:true,attributeFilter:['style']});window.OB=o}")
        r=sw(q[0],q[1],d,300,200,"()=>{const r=[NS,new Set(SH).size,card.v.sdg];N3=0;return r}"); ok(n+' 동안 높이를 바꾸지 않고 집을 다시 그리지 않음',r[1][0]==0 and r[1][1]<=1 and r[1][2],r)
        p.wait_for_function("()=>!card.v.sdg&&N3>0",timeout=20000); ok(n+' 카드를 놓으면 3D를 다시 그림',True); p.evaluate("()=>{OB.disconnect();card.v.R.render=card.v.R.R1}")
    q=at('.bd .tp',2,200); r=sw(q[0],max(q[1],300),60,160); ok('목록 가운데에서는 카드가 아니라 목록이 움직임',r==2,r)
    p.evaluate("()=>{card.v.setLv(1)}"); settle(p,350); q=p.evaluate("()=>{const r=card.v.hd.querySelector('h2').getBoundingClientRect();return [r.x+20,r.y+12]}"); p.touchscreen.tap(*q); settle(p,400); ok('제목을 누르면 펼쳐짐',p.evaluate("card.v.lv")==2); p.touchscreen.tap(*p.evaluate("()=>{const r=card.v.hd.querySelector('.fd').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")); settle(p,400); ok('접기 단추를 누르면 줄어듦',p.evaluate("card.v.lv")==1)
    q=at('.hd h2'); p.mouse.move(q[0],q[1]); p.mouse.down(); p.mouse.move(q[0],q[1]-250); real(p,30,'누르고 있는 시간'); p.mouse.up(); settle(p,420); ok('마우스로 한 번에 멀리 끌어도 커짐',p.evaluate('card.v.lv')==2,p.evaluate('card.v.lv'))
    q=at('.hd h2',2); p.mouse.move(q[0],q[1]); p.mouse.down(); p.mouse.move(q[0],q[1]+520); real(p,30,'누르고 있는 시간'); p.mouse.up(); settle(p,420); ok('마우스로 끝까지 내리면 접힘',p.evaluate('card.v.lv')==0,p.evaluate('card.v.lv'))
    # 끄는 중에는 급하지 않은 무거운 일(속도 재기, 화면 보관)을 시작하지 않고, 손을 떼면 그때 함
    q=at('.hd h2'); p.evaluate("()=>{const R=card.v.R,D=R.render;window.N4=0;R.render=function(...a){if(a[0]===card.v.sc&&a[1].layers.mask&1)N4++;return D.apply(this,a)};window.D4=()=>{R.render=D}}"); cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':q[0],'y':q[1]}]})
    for i in range(1,6): cd.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':q[0],'y':q[1]+i*12}]})
    p.wait_for_function("()=>card.v.sdg"); p.evaluate("()=>{const v=card.v;N4=0;try{localStorage.removeItem('hd3d_q')}catch(e){}v.qv=null;v.snK='';clearTimeout(v.snT);v.snT=0;v.moved=false;v.goal={...v.view};v.probe();v.snap()}"); real(p,2600,'끄는 동안 무거운 일이 시작되지 않는지 지켜보는 시간. 끄는 중에는 화면이 멈추지 않아 settle을 못 씀'); r=p.evaluate("N4"); ok('끄는 동안에는 속도 재기와 화면 보관을 하지 않음',r==0,r)
    cd.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); p.wait_for_function("()=>!card.v.sdg&&N4>0",timeout=30000); p.evaluate("()=>D4()")
    # 끄는 중에 HA가 카드를 떼었다 다시 붙임(다른 화면에 갔다 옴)
    q=at('.hd h2'); cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':q[0],'y':q[1]}]})
    for i in range(1,6): cd.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':q[0],'y':q[1]+i*12}]})
    p.wait_for_function("()=>card.v.sdg"); p.evaluate("async()=>{card.remove();await new Promise(r=>setTimeout(r,50));document.body.append(card)}"); cd.send('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]})
    try: p.wait_for_function("()=>card.v?.up&&!card.v.sdg&&!card.v.S.classList.contains('sdg')",timeout=60000); r=True
    except Exception: r=p.evaluate("()=>[card.v?.up,card.v?.sdg,card.v?.S.className]")
    ok('끄는 중에 카드가 떼였다 붙어도 다시 뜸',r is True and not [e for e in ERR if 'PAGE' in e],(r,ERR[:2])); settle(p,500)
    # 끄는 중에 폰을 돌림: 세 높이가 달라지거나(더 짧은 화면) 없어짐(넓은 화면). 끌기가 거기서 끝나고 3D가 다시 그려져야 함
    for nm,wh in (('폭이 다른 화면으로',330),('넓은 화면으로',1000)):
        for how in ('touchEnd','touchCancel'):
            q=at('.hd h2'); e0=len(ERR); cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':q[0],'y':q[1]}]})
            for i in range(1,6): cd.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':q[0],'y':q[1]+i*12}]})
            p.wait_for_function("()=>card.v.sdg"); p.evaluate("(w)=>{card.style.right='auto';card.style.width=w+'px'}",wh); p.wait_for_function("(w)=>card.v.S.clientWidth===w",arg=wh); p.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))") # 창 크기를 바꾸면 시험 브라우저가 손가락을 먼저 떼므로, 카드의 크기를 바꿔 흉내 냄
            cd.send('Input.dispatchTouchEvent',{'type':how,'touchPoints':[]})
            try: p.wait_for_function("()=>!card.v.sdg&&!card.v.S.classList.contains('sdg')&&!card.v.bd.parentNode.style.height&&!card.v.bd.parentNode.style.translate",timeout=15000); r=True
            except Exception: r=p.evaluate("()=>[card.v.sdg,card.v.S.className,card.v.bd.parentNode.style.cssText]")
            p.evaluate("()=>{const R=card.v.R;R.R1??=R.render;window.N3=0;R.render=(...a)=>{N3++;return R.R1(...a)};card.v.dirty()}")
            try: p.wait_for_function("()=>N3>0",timeout=15000); d=True
            except Exception: d=False
            p.evaluate("()=>{card.v.R.render=card.v.R.R1}"); ok(f'끄는 중에 {nm} 돌려도 끌기가 끝나고 3D가 그려짐 ({how})',r is True and d and not [e for e in ERR[e0:] if 'PAGE' in e],(r,d,ERR[e0:][:2]))
            p.evaluate("()=>{card.style.cssText='position:fixed;inset:0;display:block'}"); p.wait_for_function("()=>card.v.S.classList.contains('nar')&&card.v.shs&&!card.v.sdg",timeout=15000)
    # 카드 바로 위 방 단추 줄에서 시작한 세로 밀기: 카드가 움직이고 방은 눌리지 않음. 옆으로 밀기와 누르기는 그대로
    NB="()=>{const v=card.v,T=v.bd.parentNode.getBoundingClientRect().top;v.navE.scrollLeft=0;if(v.sel)v.pick(null);const b=v.navB[2].getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2,T]}"; SL="()=>card.v.sel?.id||card.v.sel||null"
    for d,ms,w in ((-60,80,2),(60,80,0),(-12,80,1),(12,80,1)):
        at('.hd h2'); q=p.evaluate(NB); settle(p,400); q=p.evaluate(NB); r=sw(q[0],q[1],d,ms); settle(p,450); ok(f'방 단추 줄에서 {d}px 밀면 카드가 움직이고 방은 그대로',r==w and p.evaluate(SL) is None,(r,p.evaluate(SL)))
    at('.hd h2'); q=p.evaluate(NB); settle(p,400); q=p.evaluate(NB); p.touchscreen.tap(q[0],q[1]); settle(p,500); ok('방 단추를 누르면 그 방으로 감',p.evaluate(SL) is not None and p.evaluate('card.v.lv')==1,p.evaluate(SL))
    # 카드가 미끄러지는 동안 그 위를 누른 것은 방이나 집을 누른 것이 아님
    at('.hd h2'); q=p.evaluate(NB); settle(p,400); q=p.evaluate(NB); r=p.evaluate("()=>{card.v.shSet(0);const b=card.v.navB[2],o={bubbles:true,cancelable:true,detail:1,pointerId:9,pointerType:'touch'},g=card.v.sdg;b.dispatchEvent(new PointerEvent('pointerdown',o));b.dispatchEvent(new PointerEvent('pointerup',o));b.dispatchEvent(new MouseEvent('click',o));return [g,card.v.sel?.id||card.v.sel||null]}"); settle(p,500); ok('카드가 미끄러지는 동안 닿은 방 단추는 눌리지 않음',r==[True,None],r)
    ok('끄는 동안 기기가 켜지거나 꺼지지 않음',p.evaluate("()=>calls.filter(c=>!/forecast|system_log/.test(JSON.stringify(c))).length")==0,p.evaluate("()=>JSON.stringify(calls)")); ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
