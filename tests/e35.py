"""초보자 검토에서 나온 것: 이어서 그리기, 가구 위에서 끌어도 방이 안 움직임, 맞닿은 벽이 함께 움직임, 3D로 보기에서 고르면 도면으로, 다른 탭 물건 안내, 채우기 두 번 누르기, 3D를 여러 번 다시 만들어도 남는 것 없음"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
R="()=>ed.d.rooms.map(r=>r.rects.map(q=>q.slice(0,4)))"
def m(p,a,b,st=6):
    p.mouse.move(*a); p.mouse.down(); p.mouse.move((a[0]+b[0])/2,(a[1]+b[1])/2,steps=st); p.mouse.move(*b,steps=st); p.mouse.up(); p.wait_for_timeout(60)
def room(p,n): return p.evaluate("(n)=>ed.d.rooms.findIndex(r=>r.name===n)",n)
def tpl(p):
    B(p,'자동으로 만들기'); p.wait_for_timeout(400); p.get_by_role('button',name=re.compile('^25평 방')).first.click(); B(p,'이 구조로 집 만들기'); p.wait_for_timeout(700)
with sync_playwright() as pw:
    b,p=page(pw,1280,900); B(p,'집 그리기'); p.wait_for_timeout(600)
    m(p,(200,250),(450,500)); r1=p.evaluate(R); ok('단추를 안 눌러도 첫 방이 끌면 그려짐',len(r1)==1,r1); m(p,(450,250),(700,500)); r=p.evaluate(R); ok('이어서 끌면 옆방이 생기고 첫 방은 그대로',len(r)==2 and r[0]==r1[0] and abs(r[1][0][0]-r[0][0][2])<.01,r)
    p.mouse.click(300,400); ok('그리는 중에 방을 누르면 그 방이 골라짐',p.evaluate("ed.sel?.i===0&&ed.tool?.k==='room'&&ed.d.rooms.length===2"),p.evaluate("[ed.sel,ed.tool]")); B(p,'그만 그리기'); ok('그만 그리기를 누르면 손잡이가 나옴',p.evaluate("!ed.tool&&ed.sel?.t==='room'&&ed.sv.querySelectorAll('[data-h]').length===8"))
    h=p.evaluate("()=>{const q=ed.sv.querySelector('[data-h=r]').getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}"); m(p,h,(h[0]+60,h[1])); r=p.evaluate(R); ok('맞닿은 벽을 밀면 옆방도 함께 (겹치지 않음)',r[0][0][2]>r1[0][0][2]+.3 and abs(r[0][0][2]-r[1][0][0])<.01 and p.evaluate("ed.over()")=='',r); ok('겹침 없음 경고',p.get_by_text('서로 겹칩니다').count()==0); b.close()
    b,p=page(pw,1280,900); tpl(p); ok('안 놓인 기기 수와 놓는 곳을 알려 줌',p.get_by_text(re.compile('방을 알 수 없는 기기 \\d+개는 아직 안 놓았습니다')).count()==1); p.evaluate("()=>ed.open()"); p.wait_for_timeout(1500); p.evaluate("()=>ed.prev(false)"); p.evaluate("()=>{ed.fitV();ed.draw()}")
    a=p.evaluate(R); s=p.evaluate("()=>{const f=ed.d.furniture.find(f=>f.k==='sofa');return [f.x,f.z]}"); tap(p,*s); drag(p,s,(s[0]+1,s[1])); ok('방을 고른 뒤 가구 위에서 끌어도 방이 안 움직임',p.evaluate(R)==a and '가구 탭' in p.evaluate("ed.say")); p.evaluate("()=>{ed.fitV();ed.draw()}")
    d=p.evaluate("()=>{const f=ed.d.furniture.find(f=>f.o&&f.k==='leaf');return [f.x,f.z]}"); tap(p,*d); ok('방 탭에서 문을 누르면 안내','문·창문 탭' in p.evaluate("ed.say"),p.evaluate("ed.say"))
    i=room(p,'거실'); q=a[i][0]; e=[q[0]+2.9,q[1]+.4]; tap(p,*e); ok('빈 바닥을 누르면 옮기는 법 안내',p.evaluate("ed.say").startswith('끌면 방이')); drag(p,e,(e[0]+.5,e[1])); ok('빈 바닥을 끌면 방이 옮겨짐',p.evaluate(R)!=a); p.keyboard.press('Control+z'); ok('되돌리기',p.evaluate(R)==a)
    for t in ('open','dev'):
        p.evaluate("(t)=>{ed.tab=t;ed.pick(null);ed.fitV();ed.draw()}",t); tap(p,*s); ok(f'{t} 탭에서 가구를 누르면 안내','가구 탭' in p.evaluate("ed.say"),p.evaluate("ed.say"))
    # 벽 함께 옮기기: 어느 방의 어느 벽을 밀어도 겹침이 생기지 않고 최소 크기를 지킴
    r=p.evaluate("""()=>{const o=JSON.stringify(ed.d),B=[];const area=()=>{let n=0;const L=ed.d.rooms.flatMap((r,i)=>r.rects.map(q=>[i,q]));for(let i=0;i<L.length;i++)for(let j=0;j<i;j++){const p=L[i][1],q=L[j][1],x=Math.min(p[2],q[2])-Math.max(p[0],q[0]),z=Math.min(p[3],q[3])-Math.max(p[1],q[1]);if(x>.01&&z>.01)n+=x*z}return n};const a0=area();
      for(let i=0;i<ed.d.rooms.length;i++)for(let n=0;n<ed.d.rooms[i].rects.length;n++)for(const [h,x,z] of [['l',.5,0],['l',-.5,0],['r',.5,0],['r',-.5,0],['t',0,.5],['t',0,-.5],['b',0,.5],['b',0,-.5],['br',.4,.4],['l',9,0],['r',-9,0],['b',0,-9]]){ed.d=JSON.parse(o);ed.resize({t:'room',i,n},h,[0,0],x,z);ed.sync();const k=area();if(k>a0+.02&&h!=='br')B.push(['겹침',ed.d.rooms[i].name,n,h,x,z,+k.toFixed(2)]);for(const r of ed.d.rooms)for(const q of r.rects)if(q[2]-q[0]<.39||q[3]-q[1]<.39)B.push(['작음',r.name,h]);if(ed.bad.size)B.push(['문',ed.d.rooms[i].name,n,h,x,z,[...ed.bad]])}ed.d=JSON.parse(o);ed.sync();ed.all();return B}"""); ok('어느 벽을 밀어도 방이 새로 겹치지 않고 0.4m보다 작아지지 않음',not [x for x in r if x[0]!='문'],r[:8]); print('벽에서 떨어진 문·창문',[x for x in r if x[0]=='문' and abs(x[4])<1 and abs(x[5])<1][:8])
    n=p.evaluate("()=>{const i=ed.d.rooms.findIndex(r=>r.name==='안방');ed.tab='room';ed.pick({t:'room',i,n:0});ed.del();return ed.say}"); ok('방을 지우면 무엇이 함께 빠졌는지 알려 줌','가구 2개' in n and '되돌리기' in n,n); p.keyboard.press('Control+z')
    # 3D로 보기에서 고르면 도면으로 돌아와 놓임
    p.evaluate("()=>{ed.tab='fur';ed.sel=null;ed.b3=false;ed.all();ed.prev(true)}"); p.wait_for_timeout(1500); p.evaluate("()=>ed.setTool({k:'fur',f:'plant'})"); p.wait_for_timeout(300); f0=p.evaluate("ed.d.furniture.length"); e=p.evaluate("()=>{const r=ed.d.rooms.find(r=>r.name==='복도').rects[0];return [(r[0]+r[2])/2,(r[1]+r[3])/2]}"); tap(p,*e); ok('3D로 보기에서 골라도 바로 놓을 수 있음',p.evaluate("!ed.v3||!!ed.sp3") and p.evaluate("ed.d.furniture.length")==f0+1)
    p.evaluate("()=>ed.pick(null)"); B(p,'벽 정면'); ok('벽 정면을 그냥 누르면 쓰는 법 안내','고른 뒤' in p.evaluate("ed.say"))
    p.evaluate("()=>{const i=ed.d.furniture.findIndex(f=>f.k==='sofa');ed.d.furniture[i].lk=true;ed.pick(null);ed.fitV();ed.draw()}"); tap(p,*s); ok('잠근 가구 안내',p.evaluate("ed.say").startswith('잠근 것'),p.evaluate("ed.say"))
    # 침대를 벽에서 15cm만 끌어도 움직임
    r=p.evaluate("()=>{const f=ed.d.furniture.find(f=>f.k==='bed');return [f.x,f.z,f.r||0]}"); drag(p,r[:2],(r[0]+.15,r[1])); c=p.evaluate("()=>{const f=ed.d.furniture.find(f=>f.k==='bed');return [f.x,f.z]}"); ok('벽에 붙은 침대도 15cm 끌면 움직임',c[0]-r[0]>.1,(r,c)); b.close()
    # 가구 목록이 늦게 오거나 못 올 때
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); p=b.new_page(viewport={'width':1280,'height':900}); W=[]; p.route('**/*assets.js*',lambda r:W.append(r)); p.goto(f'http://127.0.0.1:{PORT}/'); p.wait_for_function('window.up'); B(p,'집 그리기'); p.wait_for_timeout(500); m(p,(200,250),(450,500)); B(p,'그만 그리기'); q=p.get_by_role('button',name=re.compile('가구 채우기')); q.click(); p.wait_for_timeout(100); ok('불러오는 중이라고 알려 줌','불러오고' in p.evaluate("ed.say")); q=p.get_by_role('button',name=re.compile('가구 채우기')); q.click(); [r.continue_() for r in W]; p.wait_for_function("ed.d.furniture.length>0",timeout=15000); p.wait_for_timeout(300); r=p.evaluate("()=>{const K=ed.d.furniture.map(f=>f.k+f.x+f.z);return [K.length,new Set(K).size,ed.und.length]}"); ok('두 번 눌러도 한 번만 채움',r[0]==r[1] and r[2]==2,r); b.close()
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); p=b.new_page(viewport={'width':1280,'height':900}); A=[]; p.on('dialog',lambda d:(A.append(d.message),d.accept())); p.route('**/*assets.js*',lambda r:r.abort()); p.goto(f'http://127.0.0.1:{PORT}/'); p.wait_for_function('window.up'); B(p,'자동으로 만들기'); p.wait_for_timeout(400); p.get_by_role('button',name=re.compile('^25평 방')).first.click(); B(p,'이 구조로 집 만들기'); p.wait_for_timeout(500); ok('가구 목록을 못 받으면 빈 집을 만들지 않고 알림',len(A)==1 and '가구 목록' in A[0] and not p.evaluate("ed.c.rooms?.length"),A); b.close()
    # 3D를 여러 번 다시 만들어도 옛 화면이 남지 않음
    b,p=page(pw,640,420); p.evaluate("()=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:640px;height:420px';v.setConfig({type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'거실',rects:[[0,0,4,4]]}],devices:[{e:'light.living',r:'a',n:'등',p:[2,2]}],furniture:[{k:'sofa',x:1,z:1}]});v.hass=H;document.body.append(v);window.card=v;window.ed=null}"); p.wait_for_function("card.v?.up",timeout=60000)
    cd=p.context.new_cdp_session(p); cd.send('Performance.enable'); L=[]
    for k in range(5):
        for z in range(3): p.evaluate("(z)=>{card.hass={...H,states:{...H.states,'light.living':{...H.states['light.living'],state:z%2?'on':'off'}}}}",z); p.wait_for_timeout(120)
        p.wait_for_timeout(700); p.evaluate("()=>{card.v.teardown();card.v.start()}"); p.wait_for_function("card.v.up",timeout=60000); p.wait_for_timeout(700); cd.send('HeapProfiler.collectGarbage'); cd.send('HeapProfiler.collectGarbage'); L.append(int({x['name']:x['value'] for x in cd.send('Performance.getMetrics')['metrics']}['Nodes']))
    ok('다시 만들어도 화면 요소가 쌓이지 않음',L[-1]<L[1]+40,L); ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
