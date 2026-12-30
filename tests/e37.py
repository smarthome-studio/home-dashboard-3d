"""숙련자 검토에서 나온 것: 작은 가구를 고른 뒤 끌기, 입체에서 끌기, 탁자 위 물건, 벽 정면의 범위, 잠금, 겹친 가구 고르기"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
def m(p,a,b,n=6):
    p.mouse.move(*a); p.mouse.down(); [p.mouse.move(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(1,n+1)]; p.mouse.up(); p.wait_for_timeout(80)
G="(k)=>{const f=ed.d.furniture.find(f=>f.k===k);return JSON.parse(JSON.stringify(f))}"
def put(p,k,x,z): p.evaluate("(k)=>{ed.tab='fur';ed.setTool({k:'fur',f:k})}",k); tap(p,x,z); p.wait_for_timeout(60); p.evaluate("()=>ed.pick(null)")
with sync_playwright() as pw:
    b,p=page(pw,1280,900); p.evaluate("()=>ed.setConfig({type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'거실',rects:[[0,0,6,5]]},{id:'b',name:'안방',rects:[[6,0,10,5]]}],devices:[{e:'light.living',r:'a',n:'등',p:[3,0.2,1.3]}],furniture:[],plan:{auto:true}})"); p.evaluate("()=>ed.open()"); p.wait_for_timeout(900); p.evaluate("()=>{ed.prev(false);ed.b3=false;ed.tab='fur';ed.fitV();ed.all()}"); p.wait_for_function("ed.sd.querySelectorAll('.as button').length>5")
    put(p,'deskl',4.6,4); f=p.evaluate(G,'deskl'); ok('빈 바닥에 놓은 스탠드는 바닥에',not f.get('gy'),f)
    K=['deskl','laptop','routera','stool','chair2','vase3','coffee','bed','sofa','plant']
    for k in K[1:4]: put(p,k,{'laptop':1.2,'routera':2.2,'stool':3.2}[k],4)
    for k in K[:4]:
        f=p.evaluate(G,k); tap(p,f['x'],f['z']); drag(p,(f['x'],f['z']),(f['x']+.5,f['z']-.4)); g=p.evaluate(G,k); ok(f'작은 가구({k})를 고른 뒤 끌면 옮겨지고 크기는 그대로',abs(g['x']-f['x']-.5)<.08 and g.get('sc')==f.get('sc') and g.get('w')==f.get('w') and g.get('d')==f.get('d'),(f,g)); p.keyboard.press('Control+z'); p.evaluate("()=>ed.pick(null)")
    # 탁자 위 물건
    p.evaluate("()=>{ed.d.furniture=[];ed.all()}"); put(p,'table2',3,2.5); put(p,'deskl',3,2.5); t=p.evaluate("()=>{const f=ed.d.furniture[0];return +(ed.ys({t:'fur',i:0})[1]).toFixed(3)}"); f=p.evaluate(G,'deskl'); ok('탁자 위에 놓으면 윗면 높이',abs(f.get('gy',0)-t)<.02,(f,t)); T=p.evaluate(G,'table2'); drag(p,(T['x']-.45,T['z']),(T['x']+.55,T['z']+.6)); T2=p.evaluate(G,'table2'); g=p.evaluate(G,'deskl'); ok('탁자를 옮기면 위의 물건도 함께',abs(T2['x']-T['x'])>.8 and abs((g['x']-f['x'])-(T2['x']-T['x']))<.01 and g['gy']==f['gy'],(T,T2,f,g))
    drag(p,(g['x'],g['z']),(1,1)); h=p.evaluate(G,'deskl'); ok('물건을 바닥으로 옮기면 바닥 높이로',abs(h['x']-1)<.1 and not h.get('gy'),h); p.keyboard.press('Control+z')
    p.evaluate("()=>ed.pick(null)"); tap(p,g['x'],g['z']); a=p.evaluate("ed.d.furniture[ed.sel.i].k"); tap(p,g['x'],g['z']); c=p.evaluate("ed.d.furniture[ed.sel.i].k"); ok('겹친 가구는 다시 누르면 아래 것이 골라짐',a=='deskl' and c=='table2',(a,c))
    p.evaluate("()=>{ed.d.furniture=[];ed.tab='fur';ed.pick(null);ed.all()}")
    for q in p.get_by_role('button',name='컴퓨터 책상').all()[:1]: q.scroll_into_view_if_needed(); q.click()
    if not p.evaluate("!!ed.tool"): p.evaluate("()=>ed.setTool({k:'fur',f:'desk'})")
    tap(p,3,2.5); p.evaluate("()=>ed.pick(null)"); D=p.evaluate(G,'desk'); put(p,'laptop',D['x']+.4,D['z']); L=p.evaluate(G,'laptop'); drag(p,(D['x']-.5,D['z']),(D['x']+.3,D['z']+.7)); D2=p.evaluate(G,'desk'); L2=p.evaluate(G,'laptop'); ok('컴퓨터 책상 위 노트북도 함께 옮겨짐',abs(L.get('gy',0)-.73)<.02 and abs(D2['x']-D['x'])>.5 and abs(L2['x']-L['x']-D2['x']+D['x'])<.01,(D,L,D2,L2))
    p.evaluate("()=>ed.pick({t:'fur',i:0})"); p.keyboard.press('r'); L3=p.evaluate(G,'laptop'); ok('책상을 돌리면 노트북도 책상 위에서 함께',abs(((L3['x']-D2['x'])**2+(L3['z']-D2['z'])**2)**.5-((L2['x']-D2['x'])**2+(L2['z']-D2['z'])**2)**.5)<.01 and abs(L3['z']-L2['z'])>.2 and p.evaluate("ed.onTop(ed.d.furniture[0]).length")==1,(L2,L3)); [p.keyboard.press('r') for _ in range(3)]; L4=p.evaluate(G,'laptop'); ok('네 번 돌리면 제자리',abs(L4['x']-L2['x'])<.01 and abs(L4['z']-L2['z'])<.01 and L4.get('r',0)==L2.get('r',0),(L2,L4))
    p.keyboard.press('Delete'); L5=p.evaluate(G,'laptop'); ok('책상을 빼면 노트북은 바닥으로',not L5.get('gy') and '내려놓았' in p.evaluate("ed.say"),L5)
    p.evaluate("()=>{ed.d.furniture=[{k:'rug',x:3,z:2.5,room:'a'}];ed.tab='room';ed.pick({t:'room',i:0,n:0});ed.und=[]}"); a=p.evaluate("()=>ed.d.rooms[0].rects[0][0]"); drag(p,(3,2.5),(2,2.5)); ok('러그 위를 잡아도 방이 끌림',p.evaluate("()=>ed.d.rooms[0].rects[0][0]")!=a); p.keyboard.press('Control+z')
    # 입체에서 고른 침대 가운데를 끌면 높이가 아니라 자리가 바뀜
    p.evaluate("()=>{ed.d.furniture=[];ed.all()}"); put(p,'bed',2,2.5); p.evaluate("()=>ed.pick({t:'fur',i:0})"); B(p,'입체'); p.wait_for_timeout(200); f=p.evaluate(G,'bed'); s=p.evaluate("()=>{const L=[...ed.sv.querySelectorAll('path[data-s^=fur]')],r=L.at(-1).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}"); m(p,s,(s[0]-40,s[1]+60)); g=p.evaluate(G,'bed'); ok('입체에서 고른 가구 가운데를 끌면 옮겨짐',g.get('sc')==f.get('sc') and (abs(g['x']-f['x'])>.2 or abs(g['z']-f['z'])>.2),(f,g)); p.keyboard.press('Control+z')
    y=p.evaluate("()=>{const q=ed.sv.querySelector('[data-h=yt]').getBoundingClientRect();return [q.x+20,q.y+16]}"); m(p,y,(y[0],y[1]-40)); g=p.evaluate("()=>[...ed.ys({t:'fur',i:0})]"); ok('화살표로는 높이가 바뀜',g[1]>1,g); m(p,p.evaluate("()=>{const q=ed.sv.querySelector('[data-h=ym]').getBoundingClientRect();return [q.x+20,q.y+16]}"),(y[0],y[1]-600)); g=p.evaluate("()=>[...ed.ys({t:'fur',i:0})]"); ok('천장을 뚫고 올라가지 않음',g[1]<=2.31,g); B(p,'평면')
    # 벽 정면
    p.evaluate("()=>{ed.d.furniture=[{k:'photo',x:3,z:0.03,gy:1.45,room:'a'}];ed.und=[];ed.pick({t:'fur',i:0})}"); B(p,'벽 정면'); p.wait_for_timeout(200)
    def mid(): return p.evaluate("()=>{const q=ed.sv.querySelector('[data-w=m]').getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}")
    for nm,dx,dy in (('위',0,-900),('아래',0,900),('왼쪽',-1200,0),('오른쪽',1200,0)):
        s=mid(); m(p,s,(s[0]+dx,s[1]+dy)); r=p.evaluate("()=>{const f=ed.d.furniture[0],y=ed.ys({t:'fur',i:0});return [f.x,y[0],y[1],ed.vw]}"); ok(f'벽 정면에서 {nm}으로 끝까지 끌어도 이 벽 안',-.01<=r[1] and r[2]<=2.31 and 0<=r[0]<=6 and r[3]=='el',r)
    n=p.evaluate("ed.und.length"); s=mid(); m(p,s,(s[0]+500,s[1])); ok('변화 없는 끌기는 되돌리기 칸을 안 씀',p.evaluate("ed.und.length")==n,(n,p.evaluate("ed.und.length")))
    p.evaluate("()=>{ed.vw='';ed.tab='open';ed.setTool({k:'open',o:'win'})}"); p.evaluate("()=>{ed.fitV();ed.draw()}"); tap(p,2,5.05); p.wait_for_timeout(80); ok('창문 놓임',p.evaluate("ed.sel?.t")=='win',p.evaluate("ed.say")); B(p,'벽 정면'); s=mid(); m(p,s,(s[0]+1500,s[1]),12); s=p.evaluate("()=>ed.d.windows[0].slice(0,4)"); r1=s; s=mid(); m(p,s,(s[0]-1500,s[1]),12); r2=p.evaluate("()=>ed.d.windows[0].slice(0,4)"); ok('창문을 멀리 끌면 이 방 벽 끝에서 멈춤',0<=min(r1[0],r2[0])<.3 and 5.7<max(r1[2],r2[2])<=6.05,(r1,r2))
    # 잠금
    p.evaluate("()=>{ed.vw='';ed.d.furniture=[{k:'table2',x:3,z:3,lk:true}];ed.tab='fur';ed.pick({t:'fur',i:0})}"); ok('잠그면 크기와 방향 칸이 꺼짐',p.get_by_label('폭 (m)').is_disabled() and p.get_by_role('button',name='90도 돌리기').is_disabled() and not p.get_by_label('움직이지 않게 잠그기').is_disabled())
    # 문 반대편
    p.evaluate("()=>{ed.setTool({k:'open',o:'door'});ed.tab='open';ed.fitV();ed.draw()}"); tap(p,6,2.5); p.wait_for_timeout(80); B(p,'벽 정면'); p.wait_for_timeout(100); a=p.evaluate("()=>ed.sv.textContent"); B(p,'반대편에서'); c=p.evaluate("()=>ed.sv.textContent"); ok('벽 정면에서 문을 반대편에서 볼 수 있음',('거실 안에서' in a)!=('거실 안에서' in c),(a[-40:],c[-40:]))
    ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
