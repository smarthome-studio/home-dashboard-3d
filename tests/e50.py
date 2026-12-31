"""편집 화면 2차 감사(1.6.2): 떼어 낸 네모의 기기·가구, 짝 방의 다른 모서리, 한 변의 두 짝, 마지막 내 카드 지우기, 올리는 중 번호가 바뀐 액자,
빠진 방의 센서, 두 이름의 같은 기기, 취소한 백업, 되돌린 뒤의 벽과 고른 네모, 매트 위 책상"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:900]); c or bad.append(n)
T_='custom:home-dashboard-3d'; J=lambda x:json.loads(json.dumps(x))
O="async(c)=>{ed.dg&&ed.shut();ed.setConfig(c);ed.sp3=false;await ed.open();await __h3d.wait(150)}"
with sync_playwright() as pw:
    b,p=page(pw,1280,900,draw=False); D=[]; ans=[True]
    def dlg(d): D.append(d.message); d.accept() if ans[0] else d.dismiss()
    p.on('dialog',dlg); btn=lambda t:p.evaluate("(t)=>{const b=[...ed.dg.querySelectorAll('button')].find(b=>b.textContent.trim()===t);b?.click();return !!b}",t)
    pick=lambda t,s:(p.evaluate("([t,s])=>{ed.tab=t;ed.pick(s)}",[t,s]),settle(p,80)); undo=lambda:(p.evaluate("ed.undo(ed.und,ed.red)"),settle(p,60)); redo=lambda:(p.evaluate("ed.undo(ed.red,ed.und)"),settle(p,60))
    TRI=[2.5,2.5,4,4,None,0,{'nw':[1.5,1.5]}]
    # 네모가 둘인 방에서 세모를 떼면 그 자리의 것
    C={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4,None,0,{'se':[1.5,1.5]}]]},{'id':'b','name':'창고','rects':[[4,0,7,4],TRI]}],'devices':[{'e':'light.living','r':'b','n':'등','p':[3.6,3.6],'pts':[[3.6,3.6],[3.8,3.8]],'strip':[3.5,3.7,3.9,3.7]}],'furniture':[{'k':'chair','x':3.7,'z':3.7},{'k':'chair','x':5,'z':1}]}
    IN="()=>{const v=ed.d.devices[0],P=[v.p,...(v.pts||[]),v.strip.slice(0,2),v.strip.slice(2)];return [P.every(q=>ed.rAt(q[0],q[1])?.id==='b'),ed.d.furniture.filter(f=>!f.o).length]}"
    p.evaluate(O,C); pick('room',{'t':'room','i':0,'n':0}); btn('오른쪽 아래'); settle(p,80); r=p.evaluate(IN); ok('모서리를 되살리면 창고 기기는 창고로, 그 자리의 가구는 거실 것이 됨',r==[True,2],(r,p.evaluate("[ed.d.devices[0],ed.say]")))
    p.evaluate(O,C); pick('room',{'t':'room','i':0,'n':0}); p.evaluate("()=>{const s=[...ed.sd.querySelectorAll('.f,label')].find(x=>/잘린 자리/.test(x.textContent)).querySelector('select');s.value='';s.dispatchEvent(new Event('change'))}"); settle(p,80); r=p.evaluate(IN); ok('떼어 낸 세모의 기기는 방 안으로, 가구는 함께 빠짐',r==[True,1] and '가구 1개' in p.evaluate("ed.say"),(r,p.evaluate("[ed.d.devices[0],ed.say]")))
    c=J(C); c['rooms'][0]['rects'][0]=[0,0,4,4]; c['rooms'][1]['rects']=[[4,0,7,4],[7,0,9,3]]; c['devices'][0].update(p=[8,1],pts=[[8,1],[8.5,1]],strip=[7.5,1,8.5,1]); p.evaluate(O,c); pick('room',{'t':'room','i':1,'n':1}); p.evaluate("ed.del()"); r=p.evaluate(IN); ok('네모를 지우면 여러 등과 띠 조명도 방 안으로 옮겨짐',r[0],p.evaluate("ed.d.devices[0]"))
    # 짝 방이 따로 자른 모서리와 창문
    c=J(C); c['rooms'][1]['rects']=[[2,2,4,4,None,0,{'nw':[2,2],'se':[.6,.6,'win']}]]; c['rooms'][0]['rects'][0][6]={'se':[2,2]}; c['devices']=[]; c['furniture']=[]; p.evaluate(O,c); p.evaluate("()=>ed.edit(()=>ed.resize({t:'room',i:0,n:0},'c0se',[2.5,4],0,0),true)"); r=p.evaluate("ed.d.rooms[1].rects[0]"); ok('옆방이 따로 자른 모서리와 창문은 남음',r[0]==2.5 and r[6]['nw'][0]==1.5 and r[6].get('se')==[.6,.6,'win'],r)
    # 한 변의 두 모서리가 모두 짝이 있음
    c={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4,None,0,{'sw':[2,2],'se':[2,2]}]]},{'id':'b','name':'왼','rects':[[0,2,2,4,None,0,{'ne':[2,2]}]]},{'id':'c','name':'오','rects':[[2,2,4,4,None,0,{'nw':[2,2]}]]}]}
    p.evaluate(O,c); p.evaluate("()=>ed.edit(()=>ed.resize({t:'room',i:0,n:0},'c0sw',[3,4],0,0),true)"); r=p.evaluate("[ed.d.rooms[0].rects[0][6],ed.d.rooms[1].rects[0],ed.d.rooms[2].rects[0]]"); ok('한 모서리를 늘리면 반대쪽 짝 방도 함께 맞춰짐',abs(r[1][2]-r[0]['sw'][0])<.01 and abs(4-r[2][0]-r[0]['se'][0])<.01,r)
    # 마지막 내 카드
    c={'type':T_,'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'info':{'tab':['u1','fix'],'sys':[{'id':'u1','t':'서버','r':[{'e':'light.living','n':'등'}]}]}}
    p.evaluate(O,c); p.evaluate("()=>{ed.tab='view';ed.pick(null)}"); settle(p,80); btn('정보 탭'); settle(p,80); p.evaluate("()=>{ed.io='u1';ed.all()}"); settle(p,80); a=btn('이 카드 지우기'); settle(p,80); r=p.evaluate("ed.d.info.tab"); ok('내 카드를 지워도 안 보이는 카드는 남음',a and r==['fix'],(a,r))
    # 사진을 올리는 동안 앞 가구를 지움
    p.evaluate("()=>{window.UP=[];H.fetchWithAuth=()=>new Promise(r=>UP.push((id)=>r(new Response(JSON.stringify({id}),{status:200}))));ed.hass=H}")
    c={'type':T_,'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'furniture':[{'k':'chair','x':4,'z':3},{'k':'photo','x':2,'z':2,'w':.6,'h':.4}]}
    CH="async()=>{const v=document.createElement('canvas');v.width=60;v.height=40;v.getContext('2d').fillRect(0,0,9,9);const f=await new Promise(r=>v.toBlob(b=>r(new File([b],'a.png',{type:'image/png'}))));const n=UP.length,i=[...ed.sd.querySelectorAll('input[type=file]')].find(i=>i.accept==='image/*');const t=new DataTransfer();t.items.add(f);i.files=t.files;i.dispatchEvent(new Event('change'));while(UP.length===n)await __h3d.wait(20)}"
    p.evaluate(O,c); pick('fur',{'t':'fur','i':1}); p.evaluate(CH); pick('fur',{'t':'fur','i':0}); p.evaluate("ed.del()"); pick('fur',{'t':'fur','i':0}); p.evaluate(CH); p.evaluate("async()=>{UP[1]('new');await __h3d.wait(200);UP[0]('old');await __h3d.wait(200)}"); r=p.evaluate("ed.d.furniture.map(f=>f.img)"); ok('늦게 끝난 옛 사진이 새 사진을 덮지 않음',r==['/api/image/serve/new/original'],r)
    # 붙여 넣기에서 묻는 것
    r=p.evaluate("""()=>{ed.dg&&ed.shut();const T='custom:home-dashboard-3d',R=[{id:'a',name:'거실',rects:[[0,0,4,4]]},{id:'b',name:'방',rects:[[4,0,8,4]]}],o={},S=H.states;S['switch.s1']={entity_id:'switch.s1',state:'on',attributes:{friendly_name:'스위치1'}};ed.hass={...H};const V=(c)=>{const q=structuredClone(c),v=ed.vet(q);return [ed.asks(q,v),ed.less(q),q]};
      const A={type:T,rooms:R,info:{air:{a:{t:'sensor.t1'},b:{t:'sensor.t2'}}}};ed.setConfig(A);o.air=V({type:T,rooms:R,info:{air:{a:{t:'sensor.t1',h:'sensor.h1'}}}})[1];
      const B={type:T,rooms:R,devices:[{e:'switch.s1',r:'a',n:'A',p:[1,1]},{e:'switch.s1',r:'a',n:'B',p:[2,1]}]};ed.setConfig(B);o.two=V(B)[0];
      const I=(d,x)=>({type:T,rooms:R,info:{idle:{dev:d.repeat(32),n:'mobile_app_a',b:'sensor.b',day:50,night:5,...x}}});ed.setConfig(I('0'));o.dev=V(I('1'))[0];
      o.nm=V({type:T,rooms:R,furniture:[{k:'zzchair',nm:'안방 의자',x:1,z:1}]})[2].furniture[0];return o}""")
    ok('방 하나의 센서가 빠지고 다른 것이 늘어도 알림',any('공기' in x for x in r['air']),r['air']); ok('같은 기기를 두 이름으로 쓰던 집은 그대로면 묻지 않음',r['two']=='',r['two']); ok('대기 화면의 기기만 바뀌면 그렇게 말함','기기나 센서가 다름' in r['dev'] and '%' not in r['dev'],r['dev']); ok('모르는 가구를 상자로 바꿔도 적어 둔 이름은 남음',r['nm'].get('nm')=='안방 의자' and r['nm']['k']=='box',r['nm'])
    # 백업: 취소했다가 다시
    BK={'type':T_,'grid_options':{'columns':'full'},'rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4]]}],'info':{'idle':{'dev':'1'*32,'n':'mobile_app_new','b':'sensor.b','day':80,'night':20}}}; CU={'type':T_,'rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4]]}],'info':{'idle':{'dev':'0'*32,'n':'mobile_app_old','b':'sensor.b','day':50,'night':10}}}
    AP="()=>{[...ed.shadowRoot.querySelectorAll('button')].find(b=>/확인하고 적용/.test(b.textContent)).click()}"
    p.evaluate("(c)=>{ed.setConfig(c);ed.small()}",CU); D.clear(); ans[0]=False; p.evaluate("(b)=>{for(const d of ed.shadowRoot.querySelectorAll('details'))d.open=true;const t=ed.shadowRoot.querySelector('details.ai textarea');t.value=JSON.stringify(b);ed.bk=t.value}",BK); p.evaluate(AP); settle(p,400); ans[0]=True; p.evaluate(AP); settle(p,400); r=p.evaluate("ed.c"); ok('취소했다가 다시 적용해도 백업의 대기 화면과 카드 자리가 돌아옴',r['info']['idle']['n']=='mobile_app_new' and r.get('grid_options')=={'columns':'full'} and len(D)==2 and 'mobile_app_new' in D[1],(r.get('info'),r.get('grid_options'),D))
    # 되돌리기와 벽
    c={'type':T_,'plan':{'auto':True,'pass':[],'base':[]},'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'windows':[[3.5,-.05,4.8,.05,.9]]}
    p.evaluate(O,c); p.evaluate("()=>{ed.edit((d)=>{d.windows[0].splice(0,4,3.5,6,4.8,6.1)},true)}"); settle(p,60); n1=p.evaluate("ed.bad?.size"); undo(); redo(); r=p.evaluate("[ed.bad?.size,ed.wd]"); ok('되돌렸다가 다시 해도 벽에서 떨어진 창문을 표시함',n1==1 and r==[1,True],(n1,r))
    c={'type':T_,'plan':{'auto':False,'pass':[]},'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'walls':[[0,-.1,5,.1],[0,3.9,5,4.1],[-.1,0,.1,4],[4.9,0,5.1,4]],'windows':[[1,-.05,2,.05,.9],[20,20,21,20.1,.9]]}
    p.evaluate(O,c); p.evaluate("()=>{ed.edit(d=>{d.rooms[0].name='새 이름'});ed.edit((d)=>{d.windows[0][0]=1.2;d.windows[0][2]=2.2},true)}"); undo(); r=p.evaluate("[ed.wd,ed.out().windows.length,ed.d.rooms[0].name]"); ok('문을 옮겼다 되돌리면 원래 벽 밖에 있던 창문을 지우지 않음',r==[False,2,'새 이름'],r)
    # ㄱ자 방에서 고른 네모
    c={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,3,3],[3,0,6,5]]}]}; p.evaluate(O,c); pick('room',{'t':'room','i':0,'n':0}); p.evaluate("ed.del()"); pick('room',{'t':'room','i':0,'n':0}); undo(); r=p.evaluate("ed.sel&&ed.d.rooms[ed.sel.i].rects[ed.sel.n]"); ok('되돌린 뒤에도 고른 네모가 그대로',r and r[:4]==[3,0,6,5],r)
    p.evaluate(O,c); pick('room',{'t':'room','i':0,'n':1}); p.evaluate("()=>ed.edit(d=>ed.shift({t:'room',i:0,n:1},.5,0,d),true)"); undo(); r=p.evaluate("ed.sel"); ok('방을 옮겼다 되돌리면 고른 방은 그대로',r and r['t']=='room' and r['i']==0 and r['n']==1,r)
    # 매트 위 책상과 모니터
    for k in ('rug','shag','mat2','rugr'):
        c={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,6,4]]}],'furniture':[{'k':k,'x':4.4,'z':2,'w':3,'d':2.4},{'k':'desk','x':5.55,'z':2,'w':1.2,'d':.6,'r':-90},{'k':'laptop','x':5.55,'z':2,'gy':.73}]}; p.evaluate(O,c); p.evaluate("()=>ed.edit(()=>ed.resize({t:'room',i:0,n:0},'r',[4.8,2],-1.2,0),true)"); r=p.evaluate("ed.d.furniture.filter(f=>!f.o).map(f=>[f.k,f.x])"); ok(f'{k} 위에 걸친 책상의 노트북은 책상을 따라감',r[1][1]<5.4 and abs(r[1][1]-r[2][1])<.02,r)
    # 벽에 붙은 선반은 밑에 깔린 매트가 아니라 벽을 따라감
    c={'type':T_,'plan':{'auto':True},'rooms':[{'id':'a','name':'거실','rects':[[0,0,6,4]]}],'furniture':[{'k':'shag','x':3,'z':2,'w':5.6,'d':2.4},{'k':'laptop','x':5.7,'z':2,'gy':1.2}]}; p.evaluate(O,c); p.evaluate("()=>ed.edit(()=>ed.resize({t:'room',i:0,n:0},'r',[4.8,2],-1.2,0),true)"); r=p.evaluate("ed.d.furniture.filter(f=>!f.o).map(f=>[f.k,f.x])"); ok('벽 쪽의 물건은 매트가 아니라 벽을 따라감',r[1][1]<4.8 and abs(r[1][1]-4.5)<.05,r)
    ok('오류 없음',not [e for e in ERR if 'PAGE' in e],[e for e in ERR if 'PAGE' in e][:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
