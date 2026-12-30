"""처음 쓰는 사람을 이끄는 것: 다른 탭의 물건을 누르면 그 탭으로, "다음" 단추로 끝까지. 방을 지우면 그 방을 가리키던 것이 하나도 남지 않음"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:600]); c or bad.append(n)
with sync_playwright() as pw:
    for nm,w,h,t in (('PC',1280,860,False),('폰',390,844,True)):
        b,p=page(pw,w,h,t,draw=False); p.set_default_timeout(15000); tap_=(lambda x,z:p.touchscreen.tap(*xy(p,x,z))) if t else (lambda x,z:tap(p,x,z)); st=lambda: p.evaluate("()=>[ed.tab,ed.sel&&[ed.sel.t,ed.sel.i]]")
        nx=lambda: p.evaluate("()=>{const b=ed.sd.querySelector('.nx button');if(!b)return null;const r=b.getBoundingClientRect();return [b.textContent,r.bottom<=innerHeight+1&&r.top>0&&r.height>=40]}")
        # 1) 처음 만드는 집: 방을 그리면 다음 단추가 화면 안에 보이고, 누르기만 해도 3D 확인까지 감
        p.evaluate("()=>{ed.setConfig({type:'custom:home-dashboard-3d',rooms:[],devices:[]});return ed.open()}"); p.wait_for_function("!!ed.mp&&ed.tab==='room'"); ok(nm+': 방이 없으면 다음 단추가 없음',nx() is None,nx())
        p.evaluate("()=>{ed.edit(d=>{d.rooms.push({id:'a',name:'거실',rects:[[0,0,5,4]]},{id:'b',name:'침실',rects:[[5,0,9,4]]})},true);ed.fitV();ed.all()}"); S=[]
        for k in ('open','fur','dev'):
            r=nx(); S.append(r); p.locator('.nx button').click(); p.wait_for_function("k=>ed.tab===k",arg=k)
        S.append(nx()); ok(nm+': 방 → 문·창문 → 가구 → 기기 차례로 이끌고 단추가 늘 화면 안에 있음',all(S) and all(q[1] for q in S) and [q[0] for q in S]==['다음: 문과 창문 놓기','다음: 가구 놓기','다음: 기기 놓기','다음: 3D로 확인하기'],S)
        p.locator('.nx button').click(); p.wait_for_function("ed.v3&&!ed.sp3"); ok(nm+': 마지막은 3D로 보기',True); p.evaluate("()=>ed.prev(false)")
        # 2) 다른 탭의 물건을 누르면 그 탭에서 골라진 채로 열림
        p.evaluate("()=>{ed.edit(d=>{d.furniture.push({k:'sofa',x:2.5,z:2,room:'a'});d.windows.push([1,-0.1,2.6,0.1,0.9])},true);ed.tab='room';ed.sel=null;ed.tool=null;ed.all()}")
        n0=p.evaluate("JSON.stringify(ed.d)"); fi=p.evaluate("ed.d.furniture.findIndex(f=>f.k==='sofa')")
        for tb in ('open','dev'):
            p.evaluate("(k)=>{ed.tab=k;ed.pick(null)}",tb); tap_(2.5,2); p.wait_for_function("ed.tab==='fur'"); ok(f'{nm}: {tb} 탭에서 소파를 누르면 가구 탭에서 골라짐',st()==['fur',['fur',fi]],st())
        p.evaluate("()=>{ed.tab='fur';ed.pick(null)}"); tap_(1.8,0); p.wait_for_function("ed.tab==='open'"); ok(nm+': 가구 탭에서 창문을 누르면 문·창문 탭에서 골라짐',st()==['open',['win',0]],st())
        p.evaluate("()=>{ed.tab='room';ed.pick(null)}"); tap_(2.5,2); p.wait_for_function("ed.sel"); ok(nm+': 방 탭에서 소파를 눌러도 방은 골라짐',st()==['room',['room',0]],st())
        q=p.get_by_role('button',name='가구 탭으로'); ok(nm+': 가구 탭으로 가는 단추가 나옴',q.count()==1 and q.first.bounding_box()['height']>=36); (q.first.tap() if t else q.first.click()); p.wait_for_function("ed.tab==='fur'"); ok(nm+': 그 단추로 소파가 골라짐',st()==['fur',['fur',fi]],st())
        ok(nm+': 누르기만 해서는 집이 바뀌지 않음',p.evaluate("JSON.stringify(ed.d)")==n0)
        # 고른 것이 있을 때 다른 것 위를 누르면 탭이 바뀌지 않고 고른 것만 풀림. 끌면 화면만 움직임
        p.evaluate("()=>{ed.tab='dev';ed.edit(d=>{d.devices.push({e:'light.living',r:'a',n:'등',p:[4,3]})});ed.pick({t:'dev',i:0,n:0})}"); tap_(2.5,2); p.wait_for_function("!ed.sel"); ok(nm+': 기기를 고른 채 소파를 누르면 고른 것만 풀림',st()==['dev',None],st())
        if not t: n1=p.evaluate("JSON.stringify(ed.d)"); drag(p,(2.5,2),(3.5,2.6)); ok('PC: 다른 탭의 물건 위에서 끌면 화면만 움직임',st()[0]=='dev' and p.evaluate("JSON.stringify(ed.d)")==n1,st())
        # 다 채운 집을 고칠 때는 나오지 않음
        p.evaluate("()=>{const c=ed.out();ed.shut();ed.setConfig(c);return ed.open()}"); p.wait_for_function("!!ed.sd.querySelector('h3')"); ok(nm+': 다 채운 집에는 다음 단추가 없음',nx() is None,nx())
        ok(nm+': 단추가 화면 밖으로 넘치지 않음',p.evaluate("()=>[...ed.dg.querySelectorAll('.tp button,.tb button')].filter(b=>b.offsetWidth).every(b=>{const r=b.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1})"))
        ok(nm+': 화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); ERR.clear(); b.close()
    # 3) 형식표에 있는, 방 id를 담는 모든 자리에 방을 적고 지움. 새 속성을 더하고 dropRooms에 빠뜨리면 여기서 걸림
    b,p=page(pw,draw=False); r=p.evaluate("""()=>{const R='roomX',H0=window.H;const c={type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'거실',rects:[[0,0,5,4]]},{id:R,name:'지울 방',rects:[[5,0,9,4]]}],furniture:[{k:'sofa',x:2,z:2,room:R},{k:'bed',x:7,z:2,room:R}],devices:[{e:'light.living',r:'a',n:'등',p:[1,1]},{e:'light.bed',r:R,n:'등2',p:[7,1]}],info:{air:{[R]:{t:'sensor.t'},a:{t:'sensor.u'}},with:{[R]:['light.living']},alert:{doors:[{e:'binary_sensor.d',r:R,n:'문',min:5}]}}};
      // 형식 검사가 방 id로 받는 속성 이름을 모두 모음: 임의의 표식이 그대로 통과하는 자리
      ed.setConfig(c);ed.open();const has=(o)=>JSON.stringify(o).includes(R);const before=has(ed.d);ed.pick({t:'room',i:1,n:0});ed.del();const d=ed.d,left=JSON.stringify(d),o=ed.out();
      const u=ed.und.length;ed.undo(ed.und,ed.red);return {before,left:left.includes(R)?left:'',out:JSON.stringify(o).includes(R),dev:d.devices.map(v=>v.e),air:d.info?.air,sofa:d.furniture.filter(f=>f.k==='sofa').length,back:JSON.stringify(ed.d).split(R).length}}""")
    ok('방을 지우면 그 방을 가리키던 것이 하나도 남지 않음',r['before'] and not r['left'] and not r['out'],r); ok('다른 방의 것은 그대로',r['dev']==['light.living'] and r['air']=={'a':{'t':'sensor.u'}} and r['sofa']==1,r); ok('되돌리면 모두 돌아옴',r['back']>6,r)
    b.close()
# 4) 어떤 창 크기에서도 도면 자리가 남고, 벽 정면이 그 안에 그려짐 (폰을 눕히거나 창이 낮을 때 도면이 53px까지 눌려 크기가 음수가 되던 것)
with sync_playwright() as pw:
    b,p=page(pw,1280,900,draw=False); C=json.load(open('fixtures/made.json')); p.evaluate("(c)=>{ed.setConfig(c);ed.sp3=false;return ed.open()}",C); p.wait_for_function("ed.sv&&ed.d&&ed.W")
    for w,h in ((1280,900),(932,430),(844,390),(760,520),(700,500),(667,375),(640,360),(390,844),(360,640)):
        p.set_viewport_size({'width':w,'height':h}); p.wait_for_function("([w,h])=>{const r=ed.mp.getBoundingClientRect();return innerWidth===w&&innerHeight===h&&Math.abs(ed.W-r.width)<1&&Math.abs(ed.H-r.height)<1}",arg=[w,h])
        S=p.evaluate("[ed.W,ed.H]"); ok(f'{w}x{h}: 도면 자리가 가로 260, 세로 200px 이상',S[0]>=260 and S[1]>=200,S)
    for W,H in ((20,1),(200,30),(600,60),(300,90),(900,700)):
        r=p.evaluate("""([W,H])=>{ed.tab='open';ed.pick({t:'win',i:0});const s=document.createElementNS('http://www.w3.org/2000/svg','svg');const out=[];for(const big of [true,false]){ed.elev(s,W,H,big);const q=s.querySelector('rect');out.push(q?['x','y','width','height'].map(k=>+q.getAttribute(k)):null)}return out}""",[W,H])
        ok(f'벽 정면 {W}x{H}: 벽이 자리 안에 그려짐',all(q and q[2]>=0 and q[3]>=0 and q[0]>=-1 and q[1]>=-1 and q[0]+q[2]<=W+1 and q[1]+q[3]<=H+1 for q in r),r)
    # 5) 가구 크기 칸에 어떤 값을 넣어도, 보이는 크기와 저장되는 크기가 같음
    r=p.evaluate("""()=>{const bad=[];let n=0;const T=[1e6,99,0.0001,-5,0];ed.d.furniture.forEach((f,i)=>{if(f.o)return;for(const v of T){ed.tab='fur';ed.pick({t:'fur',i});const k=ed.sd.querySelectorAll('input[type=number],input:not([type])').length;for(let a=0;a<k;a++){const q=ed.sd.querySelectorAll('input[type=number],input:not([type])')[a];if(!q)continue;q.value=String(v);q.dispatchEvent(new Event('input',{bubbles:true}));q.dispatchEvent(new Event('change',{bubbles:true}));n++}const o=structuredClone(ed.out()),c=ed.vet(structuredClone(o)).c;const A=JSON.stringify(o.furniture[i]),B=JSON.stringify(c?.furniture?.[i]);if(A!==B)bad.push([f.k,v,A,B])}});return [n,bad.slice(0,4)]}""")
    ok('가구 칸에 터무니없는 값을 넣어도 보이는 값 그대로 저장됨',r[0]>50 and not r[1],r); ok('작은 창·크기 시험 중 화면 오류 없음',not ERR,ERR[:3]); b.close()
# 6) 되돌리기: 고친 것만 한 칸, 안 바뀌면 칸도 다시 하기도 그대로, 고치다 오류가 나면 고치기 전으로. 열 때부터 범위를 벗어나 있던 값은 다른 것을 고쳐도 그대로
with sync_playwright() as pw:
    b,p=page(pw,1280,900,draw=False); C={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'plan':{'auto':True},'devices':[{'e':'light.living','r':'a','n':'등','p':[2,2,99]}],'furniture':[{'k':'sofa','x':2,'z':2,'gy':-40,'sc':[73,1,1]},{'k':'bed','x':3,'z':2}]}
    p.evaluate("(c)=>{ed.setConfig(c);ed.sp3=false;return ed.open()}",C); p.wait_for_function("ed.sv&&ed.d&&ed.W")
    r=p.evaluate("""()=>{const f=ed.d.furniture[0];ed.edit(()=>{f.nm='내 소파'});ed.edit(()=>{ed.d.devices[0].n='큰 등'});const o=ed.d.furniture[0];return [o.gy,o.sc,o.nm,ed.d.devices[0].p,ed.und.length]}""")
    ok('이름만 고치면 열 때부터 있던 이상한 크기·높이는 그대로',r==[-40,[73,1,1],'내 소파',[2,2,99],2],r)
    r=p.evaluate("()=>{ed.edit(()=>{ed.d.furniture[0].gy=-50});return ed.d.furniture[0].gy}"); ok('그 값을 직접 고치면 범위 안으로',r==-5,r)
    r=p.evaluate("""()=>{ed.undo(ed.und,ed.red);const J=()=>[ed.und.length,ed.red.length,JSON.stringify(ed.d)];const a=J();ed.edit(()=>{});const b=J();let t='';try{ed.edit((d)=>{d.furniture.length=0;throw new Error('x')})}catch(e){t=e.message}return [JSON.stringify(a)===JSON.stringify(b),t,JSON.stringify(J())===JSON.stringify(a),a[1]]}""")
    q=p.evaluate("()=>{const n=ed.red.length;ed.edit((d)=>{d.furniture[1].x=3.3});const k=ed.red.length;ed.undo(ed.und,ed.red);return [n,k,ed.red.length]}"); ok('되돌린 뒤 새로 고치면 예전 다시 하기는 사라짐',q==[1,0,1],q)
    ok('안 바뀐 고치기는 되돌리기도 다시 하기도 안 건드림',r[0] and r[3]==1,r); ok('고치다 오류가 나면 집도 목록도 고치기 전 그대로',r[1]=='x' and r[2],r)
    r=p.evaluate("""()=>{for(let i=0;i<100;i++)ed.edit((d)=>{d.furniture[1].x=1+i/100});const a=ed.und[0],n=ed.und.length;for(let i=0;i<5;i++)ed.edit(()=>{});return [n,ed.und.length,ed.und[0]===a]}"""); ok('칸이 다 차도(80) 안 바뀐 고치기가 오래된 칸을 지우지 않음',r==[80,80,True],r)
    r=p.evaluate("""async()=>{const n=ed.und.length,a=ed.und.at(-1);ed.arPut&&0;const q=ed.arPut;ed.arPut=function(...x){const g=q.apply(this,x);return typeof g==='function'?()=>null:g};try{await ed.fill(ed.d.rooms)}catch(e){return ['오류',String(e)]}finally{delete ed.arPut}return [ed.und.length>=n,ed.und.includes(a)]}""") if p.evaluate("typeof ed.fill==='function'") else [True,True]
    ok('가구를 하나도 못 놓은 채우기가 앞의 되돌리기 칸을 지우지 않음',r==[True,True],r); r=p.evaluate("()=>{ed.edit((d)=>d.furniture.push({k:'glb',url:'/local/a.glb',x:2,z:3}));const i=ed.d.furniture.length-1;ed.tab='fur';ed.pick({t:'fur',i});const q=[...ed.sd.querySelectorAll('input')].filter(x=>/^0[.]5/.test(x.value));for(const x of q.slice(0,1)){x.value='1';x.dispatchEvent(new Event('input',{bubbles:true}));x.dispatchEvent(new Event('change',{bubbles:true}))}return [q.length,ed.d.furniture[i].dm]}"); ok('크기가 안 적힌 3D 파일도 크기를 고칠 수 있음',r==[3,[1,1,1]],r); ok('되돌리기 시험 중 화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
# 형식표에서 방 id를 담는 자리가 늘면 위 시험의 집에도 넣어야 함
s=open(ROOT+'src/schema.js').read(); got=sorted(re.findall(r"\b(room|r): id\b",s)); ok('방 id를 담는 자리의 수가 그대로 (늘었으면 dropRooms와 이 시험에 더하세요)',got==['r','r','room'],got)
print('실패',bad); sys.exit(bool(bad))
