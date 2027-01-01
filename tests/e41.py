"""예전 버전에서 만든 집을 이 버전으로 열고 고쳐도 설정이 하나도 없어지지 않는지: 모든 속성이 든 집으로 보기·열고 닫기·완료·작은 수정·되돌리기·여러 카드 대시보드 저장을 해 보고 저장된 것을 원본과 낱낱이 비교
   쓰는 법: python3 e41.py   (다른 dist를 보려면 DIST=/경로/dist/)"""
import os,sys
sys.path.insert(0,os.path.join(os.environ.get('ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'tests')); sys.dont_write_bytecode=True
from et import *
import copy
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:900]); c or bad.append(n)
def dd(a,b,p='',o=None):
    o=[] if o is None else o
    if len(o)>40: return o
    num=lambda v:isinstance(v,(int,float)) and not isinstance(v,bool)
    if num(a) and num(b): a==b or o.append((p,a,b))
    elif type(a)!=type(b): o.append((p,a,b))
    elif isinstance(a,dict):
        for k in list(a)+[k for k in b if k not in a]:
            if k not in b: o.append((p+'.'+k,a[k],'없어짐'))
            elif k not in a: o.append((p+'.'+k,'없었음',b[k]))
            else: dd(a[k],b[k],p+'.'+k,o)
    elif isinstance(a,list):
        len(a)==len(b) or o.append((p+'#개수',len(a),len(b)))
        for i in range(min(len(a),len(b))): dd(a[i],b[i],f'{p}[{i}]',o)
    elif a!=b: o.append((p,a,b))
    return o
sh=lambda d:[(p,json.dumps(a,ensure_ascii=False)[:60],json.dumps(b,ensure_ascii=False)[:60]) for p,a,b in d[:10]]
def ALL(items):
    """모든 속성이 든 집. 바탕은 시험용 집(cfg.json), 거기에 형식표(src/schema.js)의 모든 속성과 HA가 쓰는 자리, 모르는 속성을 더함"""
    c=json.load(open(ROOT+'tests/fixtures/cfg.json'))
    c.update(height=2.6,wall='#e8dcc8',outer='#777777',face=90,floor='tile',check=True,touch='3d',view=[30,45],cam='still',view_layout={'position':'main'},grid_options={'columns':'full','rows':8},layout_options={'grid_columns':4},visibility=[{'condition':'user','users':['abc']}],zz_unknown={'a':[1,{'b':2}]},title='내 집')
    R=c['rooms']; R[0].update(short='거실',presence='binary_sensor.living_motion',wall='#ffffff',color='#aabbcc',wt='paper',label=[2.5,5],th=0.5,wz=4.2,mb=[0.5,3,5,6.5],zz='room-unknown'); R[2].update(floor='wood',small=False); R[0]['rects'][0]=[0.2,2.9,5.2,6.8,'wood',0.05,{'sw':[0.6,0.6,'win'],'se':[0.3,0.3]}]; R[3]['rects'][0]=R[3]['rects'][0]+['tile',-0.1]
    W=c['windows']; W[0]=W[0][:5]+[[0.3,0.7],{'a':1},{'t':1.4,'c':'#333333','e':'binary_sensor.win1'}]; W[1]=W[1][:5]+['louver']; W[3]=W[3][:5]+[[0.5],None,{'e':'cover.blind'}]
    D=c['devices']
    D[0].update(i='mdi:ceiling-light',s='메인',quiet=True,nock=True,pend=True,info=True,cob=True,px=0.2,pn=3,gh=0.5,edge='rd',es=0.5,**{'in':2},al='bedroom',lo=[0.5,-0.5],ex=[[1,4],[2,5]],show='home',confirm=True,zz='dev-unknown')
    D+= [{'e':'light.all_opt','r':'living','n':'옵션등','p':[1,4,2.2],'pts':[[1,4,2],[2,4]],'strip':[1,3,2,3,0.4],'dim':True,'ct':[2200,6500],'pw':1.5,'steps':5,'modes':['a','b'],'show':'event','ev':['binary_sensor.x','sensor.y']},{'e':'climate.all_opt','r':'living','n':'보일러','p':[1,5],'boiler':True,'modes':['heat','off']},{'e':'sensor.multi','r':'bedroom','n':'센서','p':[6,5],'any':{'a':'binary_sensor.q'},'map':{'on':'켜짐'},'tm':{'a':'b'},'onv':['on','open'],'txt':[['습도','sensor.hum']],'show':'off'},{'e':'lock.front','r':'living','n':'현관문','p':[0.5,3.2],'confirm':True},{'e':'cover.garage','r':'living','n':'차고','p':[0.6,3.4]},{'e':'camera.cam','r':'living','p':[4,4]},{'e':'humidifier.h','r':'bedroom','p':[6,6]},{'e':'vacuum.gone_entity','r':'living','p':[3,5],'n':'없는 기기'},{'e':'binary_sensor.door','r':'bath','p':[6,1]},{'e':'media_player.tv2','r':'bedroom','p':[7,5]},{'e':'fan.f2','r':'study','p':[8,1]},{'e':'switch.s2','r':'kitchen','p':[1,1]}]
    F=c['furniture']; ks=[]
    for it in items:
        f={'k':it[1].split('#')[0],**(it[3] or {})}; ks.append(f)
    RC=[(0.4,3.1,5.0,6.6,'living'),(0.4,0.4,5.0,2.7,'kitchen'),(5.5,3.8,8.6,6.6,'bedroom')]
    for i,f in enumerate(ks):
        x0,z0,x1,z1,r=RC[i%3]; n=i//3; f.update(x=round(x0+(n%23)*(x1-x0)/23,3),z=round(z0+(n//23%10)*(z1-z0)/10,3),r=(i*45)%360)
        if i%7==0: f['room']=r
        F.append(f)
    F[0].update(e='media_player.tv',w=1.2,d=0.5,h=0.8,H=0.4,y=0.1,gy=0.2,n=3,dr=2,sc=[1,1.2,1],dm=[1,1,1],nm='내 가구',c='#112233',fc='#445566',tn={'a':'red'},s={'q':[1,2,{'z':True}]},zzf=[1,'x',True],sill=0.3)
    F.append({'k':'glb','x':2,'z':4,'url':'/local/models/my chair.glb?v=2','sc':[1,1,1],'r':30,'y':0.1,'nm':'내 의자'}); F.append({'k':'photo','x':3,'z':3.0,'img':'/local/pic.png','w':0.6,'h':0.4,'y':1.4}); F.append({'k':'sofa','x':1,'z':5,'e':{'a':'switch.x','b':'sensor.y'}})
    c['info']={**c['info'],'out':{'h':'sensor.out_h','pm':'sensor.out_pm'},'jobs':[{'k':'plug','e':'switch.washer','n':'세탁기','i':'mdi:washing-machine','c':'#00aaff','p':[1,1,1],'w':'sensor.washer_w','est':90,'door':'binary_sensor.washer_door'},{'k':'lg','e':'sensor.dryer','n':'건조기','end':'sensor.dryer_end','done':['end','off']},{'k':'vac','e':'vacuum.rob','n':'로봇','bat':'sensor.rob_bat','dry':'sensor.rob_dry','cnt':['sensor.c1','sensor.c2']}],'check':{'skip':['abc','d e'],'off':['light.living_main'],'names':{'a':'b'},'pos':{'x':[1,2,3]},'parts':[{'e':'sensor.filter','n':'필터','s':'교체','i':'mdi:air-filter','p':[1,1,1]}],'flags':[{'e':'sensor.f','is':['on'],'n':'물통','s':'비움','v':'x','i':'mdi:water','p':[2,1,2]}]},'robot':{'map':'camera.rob_map','x':1,'z':2,'names':{'a':'거실'}},'alert':{'doors':[{'e':'binary_sensor.door','r':'bath','n':'욕실문','min':10,'i':'mdi:door'}],'night':[23,6]},'heat':{'living':{'on':'switch.boiler','t':'sensor.t','to':22,'go':{'a':30},'up':{'a':60}}},'with':{'living':['light.a','fan.b']},'idle':{'dev':'0123456789abcdef0123456789abcdef','n':'mobile_app_tablet','b':'sensor.tab_bright','x':'binary_sensor.tab_on','day':80,'night':5},'elec':{'now':'sensor.pw_now','day':'sensor.pw_day','devs':[{'e':'sensor.pw_tv','n':'TV'},{'e':'sensor.pw_x'}]},'tab':['wx','ppl','mart','elec','bat','idle','s1'],'wx':{'a':'sensor.wx_a'},'people':[{'e':'person.me','n':'나','k':'pct','s':'sensor.s','sz':'sensor.z','tp':'sensor.tp','to':'sensor.to'}],'mart':[{'e':'sensor.mart','n':'마트'}],'bat':{'hide':['sensor.b1']},'sys':[{'id':'s1','t':'시스템','i':'mdi:server','r':[{'e':'sensor.cpu','n':'CPU','k':'pct'},{'k':'upd','n':'업데이트'},{'e':'sensor.v','n':'버전','k':'ver'}]}],'zzi':{'unknown':1}}
    c['info']['air']['living'].update(pm='sensor.pm',co2='sensor.co2',ts='sensor.ts')
    c['theme']={'preset':'green','opacity':80,'bg':'#101010','panel':'#202020','chip':'#303030','ac':'#40ff40','on':'#ffcc00','tx':'#eeeeee'}
    return c
SET="""async(c)=>{out.length=0;ed.dg&&ed.shut();ed.c=null;ed.setConfig(structuredClone(c));ed.hass=H;await __h3d.wait(50);return JSON.stringify(ed.c)===JSON.stringify(c)}"""
OPEN="async()=>{await ed.open();await __h3d.wait(300);return !!ed.dg}"
def go(p,c,fn=None,end='done'):
    p.evaluate(SET,c); p.evaluate(OPEN)
    if fn: p.evaluate(fn)
    p.evaluate("(e)=>{window.confirm=()=>true;ed[e]()}",end); settle(p,300); return p.evaluate('out')
with sync_playwright() as pw:
    b,p=page(pw,1280,900,draw=False); p.set_default_timeout(60000)
    items=p.evaluate("async()=>(await import('/hacsfiles/home-dashboard-3d/home-dashboard-3d-assets.js')).ITEMS.map(r=>[r[0],r[1],r[2],r[3]])"); C=ALL(items); json.dump(C,open(TMP+'e41-all.json','w'),ensure_ascii=False)
    for v in C['devices']: p.evaluate("(v)=>{if(!/gone/.test(v.e))H.states[v.e]||={entity_id:v.e,state:'on',attributes:{friendly_name:v.n||v.e},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'}}",v)
    print('집: 방',len(C['rooms']),'창문',len(C['windows']),'가구',len(C['furniture']),'기기',len(C['devices']))
    # 1 편집 화면: 열었다 취소
    o=go(p,C,None,'quit'); ok('열었다 취소하면 아무것도 내보내지 않음',o==[],len(o))
    # 2 아무것도 안 바꾸고 완료
    o=go(p,C); ok('아무것도 안 바꾸고 완료하면 저장하지 않음',not o,len(o))
    # 3 방 이름 하나만
    o=go(p,C,"()=>ed.edit((d)=>{d.rooms[1].name='새 주방'})"); d=dd(C,o[-1]); ok('방 이름 하나만 바꾸면 그것만 바뀜',[x[0] for x in d]==['.rooms[1].name'],sh(d))
    # 4 가구 하나 옮기기
    o=go(p,C,"()=>ed.edit((d)=>{d.furniture[25].x+=0.1})"); d=dd(C,o[-1]); ok('가구 하나만 옮기면 그것만 바뀜',[x[0] for x in d]==['.furniture[25].x'],sh(d))
    # 5 기기 하나 더하기
    o=go(p,C,"()=>ed.edit((d)=>{d.devices.push({e:'light.bed',r:'bedroom',p:[6,5]})})"); d=dd(C,o[-1]); ok('기기 하나만 더하면 그것만 늘어남',[x[0] for x in d]==['.devices#개수'] and d[0][2]==len(C['devices'])+1,sh(d))
    # 6 바꿨다가 모두 되돌리기
    o=go(p,C,"()=>{ed.edit((d)=>{d.rooms[1].name='x'});ed.edit((d)=>{d.furniture.pop()});ed.edit((d)=>{d.rooms[0].rects[0][2]+=0.5},true);while(ed.und.length)ed.undo(ed.und,ed.red)}"); d=dd(C,o[-1]) if o else []; ok('바꾼 것을 모두 되돌리고 완료하면 원본과 똑같음',not d,sh(d))
    # ── 예전 버전(1.0.0~1.5.0)이 직접 만든 집: 예시, 자동 만들기 평면, 손으로 그린 집, 각 태그의 example.yaml·fixtures ──
    HOMES=os.environ.get('HOMES') or ROOT+'tests/fixtures/old/'; import glob
    L=sorted(f for f in glob.glob(HOMES+'v*.json')); nb=[]
    for f in L:
        c=json.load(open(f)); o=go(p,c)
        if o: nb.append((os.path.basename(f),'무변경인데 저장',sh(dd(c,o[-1]))[:3]))
        o=go(p,c,"()=>ed.edit((d)=>{d.rooms[0].name='새이름'})"); d=[x for x in dd(c,o[-1]) if x[0]!='.rooms[0].name'] if o else [('저장 안 됨',0,0)]
        if d: nb.append((os.path.basename(f),'이름만 바꿈',sh(d)[:4]))
    ok(f'예전 버전이 만든 집 {len(L)}개: 무변경은 저장 안 하고, 방 이름만 바꾸면 그것만 바뀜',L and not nb,nb[:4] if L else '집 파일이 없음: '+HOMES)
    # 처음부터 어긋나 있던 것(빈 방, 없는 방의 기기, 혼자인 group, 없는 방의 air, plan)은 다른 것을 고쳐도 남음
    for nm in ('odd','odd2'):
        if not os.path.exists(HOMES+nm+'.json'): ok('어긋난 집 파일 '+nm,False,HOMES); continue
        c=json.load(open(HOMES+nm+'.json')); o=go(p,c); ok(f'어긋난 집({nm})도 무변경이면 저장하지 않음',not o,len(o))
        o=go(p,c,"()=>ed.edit((d)=>{d.furniture[1].x=2})"); d=[x for x in dd(c,o[-1]) if x[0] not in ('.furniture[1].x','.walls','.rooms[1].name','.rooms[3].name')] if o else [('저장 안 됨',0,0)]
        ok(f'어긋난 집({nm})에서 가구 하나만 옮겨도 빈 방·없는 방의 기기·group·air·plan이 남음',not d and o[-1]['rooms'][1]['name']=='123',sh(d))
    # 방을 지워 문이 벽에서 떨어지면: 저장 전에 묻고, 아니요면 저장하지 않음
    c=json.load(open(ROOT+'tests/fixtures/auto.json')); DEL="()=>{ed.pick({t:'room',i:0,n:0});ed.del()}"
    p.evaluate(SET,c); p.evaluate(OPEN); p.evaluate(DEL); r=p.evaluate("()=>{window.Q=[];window.confirm=(t)=>{Q.push(t);return false};ed.done();return {q:Q,o:out.length,open:!!ed.dg,say:ed.say}}")
    ok('방을 지우면 함께 빠진 기기 수를 알려 줌','기기 3개' in (r['say'] or ''),r['say']); ok('문이 빠지게 되면 저장 전에 묻고, 아니요면 저장하지 않고 편집 화면에 남음',len(r['q'])==1 and '문 1개' in r['q'][0] and not r['o'] and r['open'],r)
    r=p.evaluate("()=>{window.confirm=()=>true;ed.done();return out.at(-1)}"); n=lambda k:len([f for f in k['furniture'] if f.get('o')])
    ok('예라고 하면 그 문 하나와 지운 방의 것만 빠짐',r and n(c)-n(r)==1 and len(c['windows'])==len(r['windows']) and len(c['rooms'])-len(r['rooms'])==1 and len(c['devices'])-len(r['devices'])==3,r and {k:(len(c[k]),len(r[k])) for k in ('rooms','windows','furniture','devices')})
    # 방을 모두 지우거나 항목이 없는 새 카드를 둔 채 완료하면 말없이 저장하지 않고 먼저 물음
    for nm,js,w in (('방을 모두 지우고','d.rooms=[];d.devices=[];d.furniture=[];d.windows=[];d.walls=[]','방이 하나도'),('빈 카드를 두고',"d.info={...d.info,sys:[...(d.info?.sys||[]),{id:'u9',t:'새 카드',r:[]}]}",'내 카드 1개')):
        p.evaluate(SET,c); p.evaluate(OPEN); r=p.evaluate("([j])=>{window.Q=[];window.confirm=(t)=>{Q.push(t);return false};ed.edit((d)=>{eval(j)});const n=out.length;ed.done();const a={q:[...Q],o:out.length-n,open:!!ed.dg};window.confirm=()=>true;ed.done();return {...a,o2:out.length-n}}",[js]); ok(nm+' 완료하면 먼저 묻고, 아니요면 저장하지 않음',len(r['q'])==1 and w in r['q'][0] and not r['o'] and r['open'] and r['o2']==1,r)
    E2=ERR[:]; ok('편집 화면 오류 없음',not E2,E2[:3]); ERR.clear(); b.close()
    # 7 카드로 보기만: 저장도 내보내기도 없음. 8 여러 뷰·여러 카드 대시보드에서 집 고치기 → 완료: 이 카드만, 그것도 그대로
    b,p=page(pw,1280,900,draw=False); p.set_default_timeout(60000); SV=[]; p.expose_function('pySave',lambda s:SV.append(json.loads(s)))
    LL={'title':'t','views':[{'title':'A','path':'a','cards':[{'type':'markdown','content':'keep'},C,{'type':'entities','entities':['light.living'],'zz':{'q':[1,2]}}]},{'title':'B','path':'b','badges':[{'entity':'sun.sun'}],'cards':[{'type':'markdown','content':'other'}]}]}
    p.evaluate("""(LL)=>{window.LL=LL;window.evs=0;document.body.innerHTML='';document.addEventListener('config-changed',()=>evs++);H.panels={};const W=H.callWS;H.callWS=async(q)=>{if(q.type==='lovelace/config')return structuredClone(window.LL);if(q.type==='lovelace/config/save'){window.LL=structuredClone(q.config);await pySave(JSON.stringify(q.config));return null}return W(q)};const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(structuredClone(LL.views[0].cards[1]));v.hass=H;document.body.append(v);window.card=v}""",LL)
    p.wait_for_function("card.v?.up",timeout=90000); settle(p,2500); ok('보기만 해서는 저장하지 않음',not SV and not p.evaluate('evs'),(len(SV),p.evaluate('evs')))
    p.evaluate("()=>{window.toasts=[];card.fix(t=>toasts.push(t))}"); p.wait_for_function("card.fE?.dg||toasts.length",timeout=150000); t=p.evaluate('toasts')
    if t: ok('집 고치기가 열림',False,t)
    else:
        DONE="()=>[...card.fE.dg.querySelectorAll('button')].find(b=>b.textContent.trim()==='완료').click()"
        p.evaluate(DONE); settle(p,1500); ok('집 고치기에서 아무것도 안 바꾸면 저장하지 않음',not SV,len(SV)); p.evaluate("()=>{card.fix(t=>toasts.push(t))}")
        try: p.wait_for_function("card.fE?.dg",timeout=150000); ok('닫은 뒤 다시 열 수 있음',True)
        except Exception as e: ok('닫은 뒤 다시 열 수 있음',False,p.evaluate('toasts'))
        p.evaluate("()=>card.fE.edit((d)=>{d.rooms[1].name='새 주방'})"); p.evaluate(DONE)
        for _ in range(60):
            if SV: break
            try: settle(p,100)
            except Exception: break
        if not SV: ok('집 고치기 → 완료가 저장됨',False)
        else:
            n=SV[-1]; d=dd(C,n['views'][0]['cards'][1]); ok('집 고치기 → 방 이름만 바꾸고 완료: 그것만 바뀜',[x[0] for x in d]==['.rooms[1].name'],sh(d)); n2=copy.deepcopy(n); n2['views'][0]['cards'][1]=C; ok('다른 카드와 다른 뷰는 그대로',n2==LL,sh(dd(LL,n2)))
    b.close()
print('실패',bad); sys.exit(bool(bad))
