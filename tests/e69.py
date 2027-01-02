"""편집 화면의 작은 판단들: 무작위로 심은 버그를 다른 시험이 놓친 자리. 집 구조의 처음 고르기, 이벤트 켜고 끄기, 항목 찾기, 천장 낮추기, 이어진 벽의 문·창문, 벽에 묻힌 창 알림"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:700]); c or bad.append(n)
AR="""(N)=>{const S={},E={},A={};N.forEach((n,i)=>{A['a'+i]={name:n,area_id:'a'+i};const e='light.q'+i;S[e]={entity_id:e,state:'off',attributes:{friendly_name:n+' 등'}};E[e]={entity_id:e,area_id:'a'+i}});
 S['light.lost']={entity_id:'light.lost',state:'off',attributes:{friendly_name:'모르는 등'}};E['light.lost']={entity_id:'light.lost'};
 ed.dg&&ed.shut();ed.setConfig({type:'custom:home-dashboard-3d',rooms:[],devices:[]});ed.hass={...H,states:S,entities:E,areas:A,devices:{}};ed.small()}"""
HOME={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]},{'id':'b','name':'침실','rects':[[5,0,9,4]]}],'furniture':[{'k':'sofa','x':2.5,'z':2,'room':'a'}],'devices':[{'e':'light.living','r':'a','n':'등','p':[1,1]}],'windows':[],'plan':{'auto':True}}
SET="(c)=>{ed.dg&&ed.shut();ed.hass=H;ed.setConfig(c);ed.open();ed.fitV();ed.draw()}"
with sync_playwright() as pw:
    b,p=page(pw,1280,900,draw=False); p.set_default_timeout(15000)
    # 1) 방 이름만 보고 맞는 구조를 먼저 골라 둠
    for N,w in ((['거실','주방','안방','침실1','침실2','침실3','욕실'],'a45'),(['거실','주방','안방','침실1','침실2','욕실1','욕실2'],'a25'),(['거실','주방','안방','침실1','침실2','욕실'],'old'),(['거실','주방','안방','침실1','욕실1','욕실2'],'a25'),(['거실','주방','안방','침실1','욕실'],'two'),(['거실','주방','안방','욕실'],'two'),(['주방','안방','욕실'],'one'),(['거실','주방'],'')):
        p.evaluate(AR,N); B(p,'자동으로 만들기'); p.wait_for_function("!!ed.ap"); r=p.evaluate("ed.ap.t"); ok(f'방 {len(N)}개({N[-1]}) → {w}',r==w,r)
        t=p.evaluate("()=>ed.shadowRoot.textContent"); n=p.evaluate("()=>ed.arList().length"); g=re.search(r'기기 (\d+)개를 방에 맞춰',t); u=re.search(r'방을 알 수 없는 기기 (\d+)개',t); ok('  놓을 기기와 못 놓는 기기 수',g and int(g[1])<=len(N) and u and u[1]=='1',(g and g[0],u and u[0],n))
    # 구역이 없어도 이름으로 방을 찾은 기기는, 그 방을 넣을 때만 셈
    p.evaluate(AR,['거실','주방']); p.evaluate("()=>{ed.hs.states['light.x1']={entity_id:'light.x1',state:'off',attributes:{friendly_name:'주방 간접등'}};ed.small()}"); B(p,'자동으로 만들기'); N=lambda: int(re.search(r'기기 (\d+)개를 방에 맞춰',p.evaluate("()=>ed.shadowRoot.querySelector('.sum').textContent"))[1])
    a=N(); p.evaluate("()=>{const x=[...ed.shadowRoot.querySelectorAll('.arp,.ls label,.ls .ck')].find(x=>/^주방/.test(x.textContent)),i=x.querySelector('input')||x;i.click()}"); c=N(); ok('방을 빼면 그 방의 기기와 이름으로 찾은 기기를 함께 빼고 셈',(a,c)==(3,1),(a,c))
    # 2) 이름만 보고 만든 집: 방이 겹치지 않고, 거실과 주방이 가장 넓고, 다른 방도 쓸 만한 깊이
    p.evaluate(AR,['거실','주방','현관','안방','침실1','욕실','서재','드레스룸']); B(p,'자동으로 만들기'); p.evaluate("()=>{[...ed.shadowRoot.querySelectorAll('button')].find(b=>/다른 구조 더 보기/.test(b.textContent))?.click()}"); p.get_by_role('button',name=re.compile('^방 이름만 보고')).click(); p.evaluate("()=>{out.length=0;ed.shadowRoot.querySelector('button.go').click()}"); p.wait_for_function("out.length>0")
    r=p.evaluate("()=>out.at(-1).rooms.map(r=>[r.name,...r.rects[0].slice(0,4)])"); D={q[0]:q[4]-q[2] for q in r}; ok('이름만 보고: 거실 3.5m, 주방 2.5m 넘게, 모든 방 1m 넘게',len(r)==8 and D['거실']>=3.5 and D['주방']>=2.5 and D['현관']<=D['주방'] and min(D.values())>=1,D)
    C=[(x[0],y[0]) for i,x in enumerate(r) for y in r[:i] if min(x[3],y[3])-max(x[1],y[1])>.01 and min(x[4],y[4])-max(x[2],y[2])>.01]; ok('이름만 보고: 방이 겹치지 않음',not C,C)
    # 3) 붙여 넣은 집의 창 검사: 벽 사이에 바로 놓인 창은 말이 없고, 벽에서 떨어진 창만 알림
    r=p.evaluate("""()=>{const W=[[0,-.1,5,0],[0,0,.1,1],[0,2.5,.1,4],[0,3.9,1,4],[3,3.9,5,4],[4.9,0,5,4]],S=(w)=>ed.shape({type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'거실',rects:[[0,0,5,4]]}],walls:W,windows:[w],furniture:[],devices:[],plan:{}});return [[0,1,.1,2.5,.9],[1,3.9,3,4,.9],[2,1.5,3,1.6,.9],[1,-.1,3,0,.9]].map(w=>{const o=S(w);return JSON.stringify(o.W||o)})}""")
    K=['떨어져' in q and '떨어져' or '묻혔' in q and '묻혔' or '' for q in r]; K=['떨어져' if '빈자리' in q else k for q,k in zip(r,K)]; ok('창: 세로 벽·가로 벽 사이는 조용, 허공은 떨어짐, 벽 속은 묻힘',K==['','','떨어져','묻혔'],(K,r))
    # 4) 벽을 길이 방향으로 옮기면 그 벽의 창도 같은 만큼
    p.evaluate(SET,{**HOME,'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'windows':[[1,-.2,2.6,0,.9]]}); w=lambda: p.evaluate("()=>ed.d.windows[0].slice(0,4).map(v=>Math.round(v*100)/100)")
    a=w(); tap(p,4.3,3.3); drag(p,(4.3,3.3),(5.3,3.3)); c=w(); q=p.evaluate("ed.d.rooms[0].rects[0]"); ok('방을 옆으로 옮기면 창도 같은 만큼',q[0]>.5 and abs((c[0]-a[0])-q[0])<.06 and abs((c[2]-c[0])-(a[2]-a[0]))<.02 and abs(c[1]-a[1])<.02,(a,c,q))
    # 5) 되돌려서 없어진 것은 고른 채로 남지 않고, 남아 있는 방은 고른 채로
    p.evaluate(SET,HOME); r=p.evaluate("()=>{const R=[];ed.pick({t:'room',i:0,n:0});ed.edit(d=>{d.rooms[0].rects.push([0,4,2,6])});ed.pick({t:'room',i:0,n:1});ed.undo(ed.und,ed.red);R.push(ed.sel);ed.pick({t:'room',i:1,n:0});ed.edit(d=>{d.wall='#ffffff'});ed.undo(ed.und,ed.red);R.push(ed.sel?.i);return R}"); ok('되돌리면 없어진 칸은 풀리고 있는 방은 그대로 골라짐',r==[None,1] or r[0] in (None,) and r[1]==1,r)
    # 6) 다른 탭에서 창의 끝자락을 눌러도 그 창
    p.evaluate(SET,{**HOME,'windows':[[1,-.05,2.6,.05,.9]]}); r=p.evaluate("()=>{ed.tab='fur';return [[1.03,0],[2.57,0],[2.63,0],[1.8,.08]].map(q=>ed.otherS(q)?.t||'')}"); ok('창의 양 끝과 5cm 둘레까지 그 창',r==['win']*4,r)
    # 7) 천장을 낮추면 천장보다 높은 창만 천장 아래로
    p.evaluate(SET,{**HOME,'windows':[[1,-.05,2.6,.05,.9,None,None,{'t':2.25}],[3,-.05,4,.05,.9,None,None,{'t':1.8}]]}); p.evaluate("()=>{ed.tab='room';ed.pick(null);const D=[...ed.sd.querySelectorAll('details')].find(d=>/집 전체/.test(d.textContent));D.open=true}"); i=p.get_by_label('천장 높이 (m)'); i.fill('2.1'); i.press('Enter'); r=p.evaluate("ed.d.windows.map(w=>w[7]?.t)"); ok('천장을 낮추면 높은 창만 낮아짐',r==[2,1.8],r)
    # 8) 숫자판: 빼기가 필요 없는 칸만 소수점 숫자판
    r=p.evaluate("()=>[ed.fNum('ㄱ',1,()=>{}),ed.fNum('ㄴ',1,()=>{},-5,5)].map(l=>l.querySelector('input').inputMode)"); ok('빼기를 적는 칸에는 빼기가 없는 숫자판을 안 띄움',r==['decimal',''],r)
    # 9) 도어락을 고르면 그 문의 방으로
    p.evaluate("()=>{H.states['lock.x']={entity_id:'lock.x',state:'locked',attributes:{friendly_name:'도어락'}}}"); p.evaluate(SET,{**HOME,'furniture':[{'k':'leaf','x':9,'z':2,'o':[8.95,1.5,9.05,2.5],'room':'b'}]}); p.evaluate("()=>{ed.tab='open';ed.pick({t:'door',i:0})}"); p.get_by_label('도어락').select_option('lock.x'); r=p.evaluate("ed.d.devices.find(v=>v.e==='lock.x')"); ok('도어락은 문이 있는 방에 들어감',r and r.get('r')=='b',r)
    # 10) 내 카드에 넣을 항목 찾기: 이미 넣은 것과 숨긴 것은 안 나옴
    p.evaluate("()=>{for(const [e,n] of [['sensor.zz1','물탱크 가'],['sensor.zz2','물탱크 나'],['sensor.zz3','물탱크 다']])H.states[e]={entity_id:e,state:'1',attributes:{friendly_name:n}};H.entities={...H.entities,'sensor.zz3':{entity_id:'sensor.zz3',hidden:true}}}")
    p.evaluate(SET,HOME); p.evaluate("()=>{ed.tab='view';ed.sv2='info';ed.pick(null)}"); B(p,'내 카드 만들기'); q=p.get_by_label('카드에 넣을 항목 찾기').first; q.wait_for()
    F=lambda: p.evaluate("()=>['가','나','다'].map(n=>[...ed.sd.querySelectorAll('.ls button')].filter(b=>b.textContent.includes('물탱크 '+n)).length)"); q.fill('물탱크'); r=[F()]; p.locator('.ls button',has_text='물탱크 가').first.click(); settle(p,150); q=p.get_by_label('카드에 넣을 항목 찾기').first; q.fill('물탱크'); r.append(F()); ok('항목 찾기: 숨긴 것은 안 나오고, 넣은 것은 목록에서 빠짐',r==[[1,1,0],[0,1,0]],r)
    # 11) 계절: 끈 이벤트가 쌓이고, 다시 켜면 빠짐
    p.evaluate(SET,{**HOME,'season':{'on':True}}); p.evaluate("()=>{ed.tab='view';ed.sv2='sea';ed.pick(null)}"); K=p.evaluate("()=>[...ed.sd.querySelectorAll('label')].filter(l=>l.querySelector('input[type=checkbox]')).map(l=>l.textContent.trim())")
    k=[q for q in K if re.match('성탄절|핼러윈',q)][:2]
    for q in k: p.evaluate("(t)=>[...ed.sd.querySelectorAll('label')].find(l=>l.textContent.trim()===t).querySelector('input').click()",q)
    a=p.evaluate("ed.d.season?.off"); p.evaluate("(t)=>[...ed.sd.querySelectorAll('label')].find(l=>l.textContent.trim()===t).querySelector('input').click()",k[0] if k else ''); c=p.evaluate("ed.d.season?.off"); ok('이벤트를 둘 끄고 하나를 다시 켬',len(k)==2 and len(a or [])==2 and len(c or [])==1 and c[0] in a,(K,a,c))
    # 12) 고른 가구의 이름과 움직여 보기
    p.evaluate("()=>{H.states['binary_sensor.door9']={entity_id:'binary_sensor.door9',state:'off',attributes:{friendly_name:'문 센서',device_class:'door'}}}"); p.evaluate(SET,{**HOME,'furniture':[{'k':'sofa','x':2.5,'z':2,'room':'a','nm':'우리 소파'},{'k':'leaf','x':9,'z':2,'o':[8.95,1.5,9.05,2.5],'room':'b','e':'binary_sensor.door9'}]})
    p.evaluate("()=>{ed.tab='fur';ed.pick({t:'fur',i:0})}"); r=p.evaluate("()=>[...ed.sd.querySelectorAll('h3')].map(h=>h.textContent)"); ok('가구 제목은 종류 이름',any('소파' in q for q in r) and '우리 소파' not in r,r)
    p.evaluate("()=>{ed.tab='open';ed.pick({t:'door',i:1})}"); ok('센서를 이은 문에는 움직여 보기가 나옴',p.evaluate("()=>ed.tryE().length>0"))
    # 13) 기기 상태가 바뀌면 옆 칸도 (적는 중이면 그대로)
    r=p.evaluate("()=>{let n=0;const o=ed.side;ed.side=function(){n++;return o.apply(this,arguments)};ed.pick({t:'door',i:1});n=0;ed.trS('binary_sensor.door9','on');const a=n;ed.sd.querySelector('input,select')?.focus();const f=ed.sd.contains(ed.shadowRoot.activeElement);n=0;ed.trS('binary_sensor.door9','off');const r=[a,f,n];delete ed.side;return r}"); ok('상태가 바뀌면 옆 칸을 다시 그리고, 적는 중이면 안 그림',r[0]>0 and (not r[1] or r[2]==0),r)
    # 14) 방 사이 좁은 틈은 그 틈만큼만 벽으로 채우고 방 안으로 튀어나오지 않음
    for g in (.05,.12,.15,.3):
        for v in (0,1):
            c=[[0,0,3,3],[3+g,0,6,3]]; c=[[q[1],q[0],q[3],q[2]] for q in c] if v else c; p.evaluate(SET,{'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'ㄱ','rects':[c[0]]},{'id':'b','name':'ㄴ','rects':[c[1]]}],'devices':[],'plan':{'auto':True}})
            r=p.evaluate("()=>{ed.sync();return ed.d.walls.map(w=>w.slice(0,4))}"); k=1 if v else 0; M=[w for w in r if w[k]>2.5 and w[k+2]<3.9 and w[3-k]-w[1-k]>1]
            ok(f'틈 {g}m {"위아래" if v else "옆"}: 틈만 벽',len(M)==1 and abs(M[0][k]-3)<.01 and abs(M[0][k+2]-3-g)<.01,r) if g<=.35 else None
    # 15) 화면 탭을 눌러도, 색을 고르던 중이 아니면 3D가 저절로 켜지지 않음
    p.evaluate(SET,HOME); r=p.evaluate("async()=>{let n=0;ed.prev=()=>{n++};const R=[];for(const s of ['ctl','look']){ed.off3();ed.tab='room';ed.sv2=s;ed.all();n=0;[...ed.dg.querySelectorAll('[role=tab]')].find(b=>/화면/.test(b.textContent)).click();await __h3d.wait(50);R.push(n)}delete ed.prev;return R}"); ok('화면 탭: 색을 볼 때만 3D',r==[0,1],r)
    # 16) 비스듬히 잘린 방을 가구로 채워도 잘린 모서리 밖으로 나가지 않음
    r=p.evaluate("""async(c)=>{const B=[];let N=0;for(const n of ['거실','침실','서재','주방'])for(const k of ['nw','ne','sw','se'])for(const a of [1,1.8]){ed.hass=H;ed.dg&&ed.shut();ed.setConfig({...c,rooms:[{id:'a',name:n,rects:[[0,0,4,4,null,0,{[k]:[a,a]}]]}]});ed.open();await ed.fill(ed.d.rooms);
      for(const f of ed.d.furniture){if(f.o||f.k==='rug')continue;N++;const x=k[1]==='w'?f.x:4-f.x,z=k[0]==='n'?f.z:4-f.z;if(x+z<a*1.05)B.push([n,k,a,f.k,f.x,f.z])}
      const G=ed.fOut();if(G)B.push([n,k,a,'벽에 걸침',G])}return [N,B]}""",{**HOME,'furniture':[],'devices':[]}); ok('잘린 방에도 가구가 잘린 자리 밖으로 안 나감',r[0]>40 and not r[1],(r[0],r[1][:6]))
    # 17) 같이 보기를 켠 채 화면이 좁아져도(회전, 접기, 창 줄이기) 도면이 남고, 넓어지면 다시 나옴
    p.evaluate(SET,HOME); p.evaluate("()=>{ed.b3=true;ed.prev(true,true)}"); V=lambda: p.evaluate("()=>{const q=(e)=>{const r=e?.getBoundingClientRect();return r?[Math.round(r.width),Math.round(r.height)]:null};return [!!ed.v3,!!ed.sp3,q(ed.mp),q(ed.w3)]}")
    for w,h,on in ((1280,900,1),(390,844,0),(820,1180,0),(1180,820,1),(1280,560,0),(1000,900,0),(1280,900,1)):
        p.set_viewport_size({'width':w,'height':h}); settle(p,500); r=V(); ok(f'{w}×{h}: 도면이 보이고 같이 보기는 {"나옴" if on else "닫힘"}',r[0]==bool(on) and r[2][0]>=min(w,300)*.9 and r[2][1]>150 and (not on or (r[3][0]>300 and r[3][1]>150)),r)
    p.set_viewport_size({'width':820,'height':1180}); settle(p,400); p.evaluate("()=>ed.prev(true,false)"); settle(p,300); p.evaluate("()=>ed.pB.click()"); settle(p,300); ok('좁은 화면에서 3D로 보기를 닫아도 같이 보기가 안 열림',not V()[0],V())
    p.set_viewport_size({'width':1280,'height':900}); settle(p,500); B(p,'같이 보기'); settle(p,200); p.set_viewport_size({'width':820,'height':1180}); settle(p,300); p.set_viewport_size({'width':1280,'height':900}); settle(p,500); ok('사용자가 끈 같이 보기는 넓어져도 안 열림',not V()[0],V())
    # 18) 너무 작게 그린 방은 만들지 않고 까닭을 말함. 가로나 세로 하나만 작아도
    p.evaluate(SET,{**HOME,'rooms':HOME['rooms'][:1]}); R=[]
    for bx in ((9,7,9.2,10),(9,7,12,7.2),(9,7,11,10)):  # 이웃 벽의 선에 달라붙지 않게 집에서 떨어진 곳
        p.evaluate("()=>{ed.tab='room';ed.setTool({k:'room'})}"); settle(p,500); p.evaluate("()=>{ed.v={s:60,x:0,z:0};ed.draw()}"); n=p.evaluate("ed.d.rooms.length"); A,Z=xy(p,bx[0],bx[1]),xy(p,bx[2],bx[3]); p.mouse.move(*A); p.mouse.down(); p.mouse.move(*Z,steps=5); p.mouse.up(); settle(p,100); R.append((p.evaluate("ed.d.rooms.length")-n,'너무 작' in p.evaluate("ed.say")))
    ok('가로나 세로가 40cm보다 작으면 방이 안 생기고 알려 줌',R==[(0,True),(0,True),(1,False)],R)
    # 19) 방 구석의 가구를 하나 더 놓아도 그 방 안에, 원래 것과 다른 자리에
    r=p.evaluate("""(c)=>{const B=[];for(const k of ['rug','plant','sofa'])for(const [x,z] of [[4.9,3.9],[.1,.1],[4.9,.1],[.1,3.9],[2.5,2],[5.05,4.05],[-.05,-.05]]){ed.dg&&ed.shut();ed.setConfig({...c,rooms:[{id:'a',name:'거실',rects:[[0,0,5,4]]}],devices:[],furniture:[{k,x,z,room:'a'}]});ed.open();ed.pick({t:'fur',i:0});ed.dup();const [f,g]=ed.d.furniture;if(!g||g.x<0||g.x>5||g.z<0||g.z>4||Math.hypot(f.x-g.x,f.z-g.z)<.1)B.push([k,x,z,g&&[g.x,g.z]])}return B}""",HOME); ok('구석의 가구를 하나 더 놓아도 방 안',not r,r)
    # 20) 계절, 색, 내 파일: 모든 항목을 채운 집이 편집 화면에서 다른 것을 고쳐 저장해도, AI 답으로 붙여 넣어도 그대로
    FULL={**HOME,'season':{'on':True,'country':'none','off':['xmas','party'],'days':['3/14','음 8/15'],'plan':'calendar.a','holiday':'calendar.b','tint':'soft','deco':'color','tap':'ring'},'theme':{'preset':'black','opacity':70,'bg':'#101010','panel':'#202020','chip':'#303030','ac':'#ff0000','on':'#00ff00','tx':'#ffffff'},'furniture':[{'k':'glb','url':'/local/my.glb','x':1,'z':1,'nm':'내 소파'},{'k':'sofa','x':3,'z':2,'c':'#123456'},{'k':'made','m':'my1','x':4,'z':1,'dm':[1,1,1],'tn':{'#a9784c':'#222222'}}],'models':[{'id':'my1','n':'내 선반','parts':[{'s':'box','p':[0,0,0],'size':[1,.02,.3],'rot':[0,5,0],'c':'#a9784c','f':'wood','round':.01,'mir':'x','n':3,'step':[0,.3,0]},{'s':'tube','pts':[[0,0,0],[0,1,0]],'t':.02,'loop':False}]}]}
    p.evaluate(SET,FULL); r=p.evaluate("(c)=>{ed.edit(d=>{d.rooms[0].name='새 이름'});const a=ed.out(),b=ed.vet(structuredClone(c)).c,J=JSON.stringify;return [a,b].map(o=>['season','theme','models'].every(k=>J(o[k])===J(c[k]))&&o.furniture.some(f=>f.k==='glb'&&f.url===c.furniture[0].url&&f.nm==='내 소파')&&o.furniture.some(f=>f.c==='#123456')&&o.furniture.some(f=>f.m==='my1'&&f.dm[0]===1&&f.tn['#a9784c']==='#222222'))}",FULL); ok('계절·색·내 파일의 모든 항목이 저장과 붙여 넣기에서 그대로',r==[True,True],r)
    r=p.evaluate("(c)=>{const q=ed.vet({...structuredClone(c),season:{on:true,snow:{amount:.5}}});return [q.c.season,JSON.stringify(q)]}",FULL); ok('AI가 없는 속성을 지어내면 빼고 알려 줌',r[0]=={'on':True} and 'snow' in r[1] and '쓰지 않는 속성' in r[1],r[1][-300:])
    ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3])
    b.close(); print('실패',bad); sys.exit(bool(bad))
