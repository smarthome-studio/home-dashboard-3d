"""처음 쓰는 사람을 이끄는 것: 다른 탭의 물건을 누르면 그 탭으로, "다음" 단추로 끝까지. 방을 지우면 그 방을 가리키던 것이 하나도 남지 않음"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:600]); c or bad.append(n)
with sync_playwright() as pw:
    for nm,w,h,t in (('PC',1280,860,False),('폰',390,844,True)):
        b,p=page(pw,w,h,t); p.set_default_timeout(15000); tap_=(lambda x,z:p.touchscreen.tap(*xy(p,x,z))) if t else (lambda x,z:tap(p,x,z)); st=lambda: p.evaluate("()=>[ed.tab,ed.sel&&[ed.sel.t,ed.sel.i]]")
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
    b,p=page(pw); r=p.evaluate("""()=>{const R='roomX',H0=window.H;const c={type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'거실',rects:[[0,0,5,4]]},{id:R,name:'지울 방',rects:[[5,0,9,4]]}],furniture:[{k:'sofa',x:2,z:2,room:R},{k:'bed',x:7,z:2,room:R}],devices:[{e:'light.living',r:'a',n:'등',p:[1,1]},{e:'light.bed',r:R,n:'등2',p:[7,1]}],info:{air:{[R]:{t:'sensor.t'},a:{t:'sensor.u'}},with:{[R]:['light.living']},alert:{doors:[{e:'binary_sensor.d',r:R,n:'문',min:5}]}}};
      // 형식 검사가 방 id로 받는 속성 이름을 모두 모음: 임의의 표식이 그대로 통과하는 자리
      ed.setConfig(c);ed.open();const has=(o)=>JSON.stringify(o).includes(R);const before=has(ed.d);ed.pick({t:'room',i:1,n:0});ed.del();const d=ed.d,left=JSON.stringify(d),o=ed.out();
      const u=ed.und.length;ed.undo(ed.und,ed.red);return {before,left:left.includes(R)?left:'',out:JSON.stringify(o).includes(R),dev:d.devices.map(v=>v.e),air:d.info?.air,sofa:d.furniture.filter(f=>f.k==='sofa').length,back:JSON.stringify(ed.d).split(R).length}}""")
    ok('방을 지우면 그 방을 가리키던 것이 하나도 남지 않음',r['before'] and not r['left'] and not r['out'],r); ok('다른 방의 것은 그대로',r['dev']==['light.living'] and r['air']=={'a':{'t':'sensor.u'}} and r['sofa']==1,r); ok('되돌리면 모두 돌아옴',r['back']>6,r)
    b.close()
# 형식표에서 방 id를 담는 자리가 늘면 위 시험의 집에도 넣어야 함
s=open(ROOT+'src/schema.js').read(); got=sorted(re.findall(r"\b(room|r): id\b",s)); ok('방 id를 담는 자리의 수가 그대로 (늘었으면 dropRooms와 이 시험에 더하세요)',got==['r','r','room'],got)
print('실패',bad); sys.exit(bool(bad))
