"""감사 지시서로 찾은 편집 화면의 것(1.6.2): 떼어 낸 모서리의 방, 따로 정한 focus, 안 보이는 카드의 순서, 백업의 대기 화면,
내 카드가 있는 빈 집의 자동 만들기, 여러 기기 가구, 빈 등 자리, 도면 연달아 돌리기, 되돌린 벽, 옆방 가구, 러그 위 책상, 조합 중 Esc"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:900]); c or bad.append(n)
T_='custom:home-dashboard-3d'; J=lambda x:json.loads(json.dumps(x))
O="async(c)=>{ed.dg&&ed.shut();ed.setConfig(c);ed.sp3=false;await ed.open();await __h3d.wait(150)}"
PE=lambda:[e for e in ERR if 'PAGE' in e]
with sync_playwright() as pw:
    b,p=page(pw,1280,900,draw=False); D=[]; ans=[True]
    def dlg(d): D.append(d.message); d.accept() if ans[0] else d.dismiss()
    p.on('dialog',dlg); btn=lambda t:p.evaluate("(t)=>{const b=[...ed.dg.querySelectorAll('button')].find(b=>b.textContent.trim()===t);b?.click();return !!b}",t)
    pick=lambda t,s:(p.evaluate("([t,s])=>{ed.tab=t;ed.pick(s)}",[t,s]),settle(p,80))
    # 잘린 모서리에만 있는 방: 떼어 내면 방이 통째로 사라지던 것
    C={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4,None,0,{'se':[1.5,1.5]}]]},{'id':'b','name':'창고','rects':[[2.5,2.5,4,4,None,0,{'nw':[1.5,1.5]}]]}],'devices':[{'e':'light.living','r':'b','n':'창고등','p':[3.5,3.5]}],'info':{'air':{'b':{'t':'sensor.t'}}}}
    p.evaluate(O,C); pick('room',{'t':'room','i':0,'n':0}); btn('오른쪽 아래'); settle(p,80); r=p.evaluate("[ed.d.rooms.map(r=>r.rects.length),ed.say,ed.und.length]"); ok('모서리에만 있는 방은 떼어 내지 않고 까닭을 말함',r[0]==[1,1] and '창고' in r[1] and r[2]==0,r)
    # 파란 점을 끌어도 옆방 세모가 함께 바뀜
    p.evaluate("()=>ed.edit(()=>ed.resize({t:'room',i:0,n:0},'c0se',[3,4],0,0),true)"); r=p.evaluate("[ed.d.rooms[0].rects[0][6].se,ed.d.rooms[1].rects[0]]"); ok('파란 점을 끌면 옆방의 세모도 따라옴',r[0][0]==1 and r[1][0]==3 and r[1][6]['nw'][0]==1,r)
    # 잘린 방을 옮기거나 단을 높여도 옆방 물건은 그대로
    c=J(C); c['furniture']=[{'k':'chair','x':3.7,'z':3.7},{'k':'chair','x':1,'z':1}]; p.evaluate(O,c); p.evaluate("()=>ed.edit(d=>ed.shift({t:'room',i:0,n:0},-1,0,d),true)"); r=p.evaluate("ed.d.furniture.filter(f=>!f.o).map(f=>f.x)"); ok('잘린 방을 옮겨도 옆방의 가구는 남음',r[0]==3.7 and r[1]!=1,r)
    p.evaluate(O,c); pick('room',{'t':'room','i':0,'n':0}); p.evaluate("()=>{const i=[...ed.sd.querySelectorAll('.f,label')].find(x=>/바닥 단 높이/.test(x.textContent)).querySelector('input');i.value='10';i.dispatchEvent(new Event('change'))}"); settle(p,80); r=p.evaluate("ed.d.furniture.filter(f=>!f.o).map(f=>f.gy||0)"); ok('단을 높여도 옆방의 가구 높이는 그대로',r==[0,.1],r)
    # 네모 없는 방
    c=J(C); c['rooms'].append({'id':'z','name':'빈방','rects':[]}); p.evaluate(O,c); n=len(PE()); pick('room',{'t':'room','i':2,'n':0}); ok('네모 없는 방을 골라도 화면이 멈추지 않음',len(PE())==n and '이 방의 네모 그리기' in p.evaluate("ed.sd.innerText"),(PE()[n:],p.evaluate("ed.sd.innerText.slice(0,200)")))
    # 따로 정한 focus
    F={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]],'focus':[[0,0,8,6]]},{'id':'b','name':'방','rects':[[8,0,11,4]],'focus':[[8,0,11,4]]}]}
    p.evaluate(O,F); p.evaluate("()=>{ed.edit(d=>ed.shift({t:'room',i:0,n:0},1,0,d),true);ed.edit(()=>ed.resize({t:'room',i:1,n:0},'r',[12,2],1,0),true)}"); r=p.evaluate("[ed.d.rooms[0].rects[0][0],ed.d.rooms[0].focus,ed.d.rooms[1].rects[0].slice(0,4),ed.d.rooms[1].focus[0]]"); ok('따로 정한 focus는 함께 옮기기만 하고, 방 그대로인 focus는 크기를 따라감',r[1]==[[r[0],0,8+r[0],6]] and r[0]>.5 and r[2]==r[3] and r[2][2]>11,r)
    p.evaluate("()=>ed.edit(()=>ed.resize({t:'room',i:0,n:0},'b',[2,5],0,1),true)"); r2=p.evaluate("ed.d.rooms[0].focus"); ok('방 크기를 바꿔도 따로 정한 focus는 그대로',r2==r[1],r2)
    # 지금 안 보이는 카드의 순서
    c={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'info':{'tab':['wx','fix','u1','bat'],'sys':[{'id':'u1','t':'서버','r':[{'e':'light.living','n':'등'}]}]}}
    p.evaluate(O,c); p.evaluate("()=>{ed.tab='view';ed.sv2='info';ed.pick(null)}"); settle(p,100); btn('내 카드 만들기'); settle(p,100); a=p.evaluate("ed.d.info.tab"); btn('이 카드 지우기'); settle(p,100); z=p.evaluate("ed.d.info.tab"); ok('카드를 만들고 지워도 안 보이는 카드가 남음',a[:4]!=[] and 'fix' in a and len(a)==5 and 'fix' in z and len(z)==4,(a,z))
    # 여러 기기가 이어진 가구, 빈 등 자리
    c={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'furniture':[{'k':'wsw','x':1,'z':1,'e':{'a':'light.living','b':'light.k'}}],'devices':[{'e':'light.living','r':'a','n':'등','p':[2,2,2],'pts':[]}]}
    n=len(PE()); p.evaluate(O,c); pick('fur',{'t':'fur','i':0}); a=p.evaluate("ed.sd.innerText"); pick('dev',{'t':'dev','i':0,'n':0}); q=p.evaluate("ed.sv.querySelectorAll('[data-s^=\"dev:0\"]').length"); ok('여러 기기가 이어진 가구와 등 자리가 빈 기기를 골라도 멈추지 않고 보임','기기 2개가 이어진' in a and q>0 and len(PE())==n,(a[:200],q,PE()[n:]))
    # 도면을 연달아 돌림
    p.evaluate(O,F); r=p.evaluate("""async()=>{const v=document.createElement('canvas');v.width=120;v.height=80;const g=v.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,120,80);g.fillStyle='#000';g.fillRect(0,0,120,8);ed.img={src:v.toDataURL(),w:120,h:80,s:10,op:.6};ed.turn();ed.turn();await __h3d.wait(400);const o=ed.img,i=new Image();await new Promise(r=>{i.onload=r;i.src=o.src});return [o.w,o.h,i.width,i.height]}"""); ok('도면 돌리기를 연달아 눌러도 그림이 잘리지 않음',r[:2]==r[2:] and r[0]*r[1]==9600 and sorted(r[:2])==[80,120],r); p.evaluate("()=>{ed.img=null}")
    # 되돌린 뒤 고른 벽
    W={'type':T_,'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'walls':[[0,-.2,5,0],[0,4,5,4.2],[-.2,0,0,4],[5,0,5.2,4]]}
    p.evaluate(O,W); r=p.evaluate("""()=>{const B=()=>ed.d.plan.base,b2=JSON.stringify(B()[2]);ed.sel={t:'wall',i:0};ed.del();ed.sel={t:'wall',i:1};const a=JSON.stringify(B()[1]);ed.undo(ed.und,ed.red);return [a===b2,ed.sel&&JSON.stringify(B()[ed.sel.i])===b2,ed.wd]}"""); ok('되돌린 뒤에도 고른 벽이 같은 벽',r[0] and r[1],r); ok('연 때로 되돌리면 벽을 손대지 않은 것으로 침',r[2] is False,r)
    # 러그 위 책상의 모니터
    M={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'방','rects':[[0,0,5,4]]}],'furniture':[{'k':'rug','x':2.5,'z':2,'w':4.6,'d':3.6},{'k':'desk','x':4.1,'z':2,'r':-90},{'k':'moni','x':4.3,'z':2,'gy':.73,'r':-90}]}
    p.evaluate(O,M); r=p.evaluate("()=>{const F=()=>ed.d.furniture.filter(f=>!f.o),d0=F()[2].x-F()[1].x;ed.edit(()=>ed.resize({t:'room',i:0,n:0},'r',[4,2],-1,0),true);return [d0,F()[2].x-F()[1].x,ed.d.rooms[0].rects[0][2]]}"); ok('방을 줄여도 책상 위 모니터는 책상과 함께',abs(r[0]-r[1])<.005 and r[2]<5,r)
    # 조합 중 Esc가 창의 cancel로 옴
    p.evaluate(O,F); pick('room',{'t':'room','i':0,'n':0}); D.clear(); p.evaluate("()=>{const i=[...ed.sd.querySelectorAll('input')].find(i=>i.value==='거실');i.focus();ed.dg.dispatchEvent(new Event('cancel',{cancelable:true}))}"); settle(p,80); r=p.evaluate("[!!ed.dg,ed.sel]"); ok('이름 칸에서 온 cancel은 칸에서만 나옴',r[0] and r[1] and r[1]['t']=='room' and not D,(r,D))
    # 색 탭을 누르고 바로 닫음
    p.evaluate("()=>{ed.v3=null;[...ed.tE.children].at(-1).click();ed.sv2='look';[...ed.tE.children].at(-1).click();ed.shut()}"); p.wait_for_timeout(200); r=p.evaluate("!!ed.v3"); ok('색 탭을 누르고 바로 닫으면 3D를 만들지 않음',not r and not PE()[n:],(r,PE()[n:]))
    # 끌고 있는 동안 끝난 일은 기다렸다가
    p.evaluate(O,F); r=p.evaluate("async()=>{ed.g={k:'x'};let f=0;const w=ed.free().then(()=>{f=1});await __h3d.wait(150);const a=f;ed.g=null;await w;return [a,f]}"); ok('끄는 동안에는 기다림',r==[0,1],r); p.evaluate("ed.shut()")
    # 백업: 대기 화면 설정이 돌아오고, 새 앱이면 물어봄. AI 답에는 지금 것을 둠
    B0={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'info':{'idle':{'n':'mobile_app_old','day':50}}}; B1=J(B0); B1['info']['idle']={'n':'mobile_app_new','day':80}
    AP="""async([c,t,bk])=>{ed.setConfig(c);ed.hass=H;ed.small();for(const d of ed.shadowRoot.querySelectorAll('details'))d.open=true;out.length=0;const T=ed.shadowRoot.querySelector('details.ai textarea');if(bk){const i=ed.shadowRoot.querySelector('input[type=file][accept*=json]'),q=new DataTransfer();q.items.add(new File([t],'b.json'));i.files=q.files;i.dispatchEvent(new Event('change'))}else{T.value=t;[...ed.shadowRoot.querySelectorAll('button')].find(b=>/확인하고 적용/.test(b.textContent)).click()}await __h3d.wait(700);return ed.c}"""
    D.clear(); r=p.evaluate(AP,[B0,json.dumps(B1),True]); ok('백업을 불러오면 대기 화면 설정도 돌아오고, 알림 받을 앱이 다르면 물어봄',r['info']['idle']=={'n':'mobile_app_new','day':80} and any('mobile_app_new' in x for x in D),(r.get('info'),D))
    r=p.evaluate(AP,[B0,json.dumps(B1),False]); ok('AI 답의 대기 화면은 받지 않고 지금 것을 둠',r['info']['idle']['n']=='mobile_app_old',r.get('info'))
    # 집은 비었지만 내 카드가 있는 설정
    E0={'type':T_,'rooms':[],'devices':[],'info':{'sys':[{'id':'u1','t':'서버','r':[{'e':'light.living','n':'등'}]}],'bat':{'hide':['sensor.b']},'wx':{'out':'sensor.o'}}}
    D.clear(); ans[0]=False; r=p.evaluate(AP,[E0,json.dumps({'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}]}),False]); ans[0]=True; ok('방이 없어도 내 카드가 사라질 것이면 물어봄',any('정보 탭' in x for x in D) and r['rooms']==[],(D,r['rooms']))
    r=p.evaluate("async(c)=>{ed.setConfig(c);ed.hass=H;ed.small();[...ed.shadowRoot.querySelectorAll('button')].find(b=>/자동으로 만들기/.test(b.textContent)).click();await __h3d.wait(600);ed.shadowRoot.querySelector('button.go').click();await __h3d.wait(900);return [ed.c.rooms.length,ed.c.info]}",E0); ok("자동으로 만들기가 내 카드를 지우지 않음",r[0]>=1 and r[1].get('sys')==E0['info']['sys'] and r[1].get('bat') and 'out' in (r[1].get('wx') or {}),r)
    # 줄어든 것
    L0={'type':T_,'plan':{'auto':True,'pass':[[2,1,2.2,2]]},'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4],[5,0,7,2]]}],'devices':[{'e':'light.living','r':'a','n':'등','p':[1,1,2],'pts':[[1,1],[2,1],[3,1]]}],'info':{'wx':{'out':'sensor.o'},'bat':{'hide':[]}}}
    L1=J(L0); L1['rooms'][0]['rects'].pop(); L1['devices'][0]['pts'].pop(); L1['plan']={'auto':True}; del L1['info']['wx']
    r=p.evaluate("([a,b])=>{ed.setConfig(a);return [ed.less(b),ed.less(structuredClone(a))]}",[L0,L1]); s=' | '.join(r[0]); ok('네모, 등 자리, 통로, 날씨 센서가 줄면 알리고 그대로면 조용함',all(x in s for x in ('네모 2개 → 1개','등 자리 3개 → 2개','뚫린 통로 1개 → 0개','날씨 센서')) and r[1]==[],r)
    ok('편집 화면 오류 없음',not PE(),PE()[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
