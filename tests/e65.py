"""정보가 모두 든 집에서 모든 탭과 줄을 열어 보고, 센서마다 이상한 값(모름, 끊김, 빈 글, 음수, 아주 큰 수, 글자)을 넣어도 화면에 undefined·NaN 같은 말이 나오지 않는지.
세탁기·건조기·로봇청소기의 진행 표시가 계산한 것과 같은지, 로봇이 실제 자리를 따라가는지, 지난 기록 보기"""
from et import *
import time,datetime
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:900]); c or bad.append(n)
iso=lambda m: datetime.datetime.fromtimestamp(time.time()+m*60,datetime.timezone.utc).isoformat()
S={'weather.home':('rainy',dict(temperature=7.4,humidity=71)),'sun.sun':('above_horizon',dict(elevation=30,azimuth=200)),
 'climate.a':('heat',dict(temperature=23,current_temperature=21.4,hvac_modes=['off','heat'],hvac_action='heating',min_temp=5,max_temp=35)),'sensor.h_a':('44.6',dict(device_class='humidity',unit_of_measurement='%')),'sensor.c_a':('1240',dict(device_class='carbon_dioxide',unit_of_measurement='ppm')),'sensor.p_a':('38',dict(device_class='pm25',unit_of_measurement='µg/m³')),
 'sensor.t_b':('25.2',dict(device_class='temperature',unit_of_measurement='°C')),'sensor.h_b':('28',dict(device_class='humidity')),'sensor.out_h':('80',{}),'sensor.out_pm':('80',{}),'sensor.feel':('3',{}),
 'switch.wash':('on',{}),'sensor.wash_w':('120',dict(device_class='power',unit_of_measurement='W')),'sensor.dry':('running',{}),'sensor.dry_end':(iso(43),dict(device_class='timestamp')),'binary_sensor.dry_door':('off',{}),
 'vacuum.r':('cleaning',dict(battery_level=63,cleaning_progress=42,supported_features=14332,vacuum_position={'x':500,'y':1000})),'camera.map':('idle',dict(vacuum_position={'x':500,'y':1000},entity_picture='/api/x')),'sensor.brush':('4',{}),'sensor.cnt1':('2',{}),'sensor.cnt2':('1',{}),
 'person.me':('home',{}),'person.you':('not_home',{}),'sensor.bat1':('8',dict(device_class='battery')),'sensor.bat2':('25',dict(device_class='battery')),'binary_sensor.door':('on',dict(device_class='door')),'binary_sensor.leak':('on',dict(device_class='moisture')),
 'sensor.pow':('812',dict(device_class='power',unit_of_measurement='W',state_class='measurement')),'sensor.en':('5.4',dict(device_class='energy',unit_of_measurement='kWh',state_class='total_increasing')),'sensor.disk':('71',{}),'sensor.up':(iso(-5000),dict(device_class='timestamp')),'update.x':('on',dict(title='허브',installed_version='1',latest_version='2')),
 'light.a':('on',dict(supported_color_modes=['onoff'])),'light.b':('off',dict(supported_color_modes=['onoff'])),'cover.c':('open',dict(current_position=30,supported_features=15)),'lock.l':('unlocked',{})}
C={'type':'custom:home-dashboard-3d','weather':'weather.home','rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]],'temp':'climate.a'},{'id':'b','name':'침실','rects':[[5,0,9,4]],'temp':'sensor.t_b'}],'furniture':[{'k':'washer','x':7,'z':1},{'k':'clock','x':2,'z':.1,'y':1.5},{'k':'robot','x':1,'z':3,'e':'vacuum.r'}],
 'devices':[{'e':'light.a','r':'a','n':'등','p':[1,1]},{'e':'light.b','r':'b','n':'등','p':[7,1]},{'e':'cover.c','r':'a','n':'커튼','p':[2,1]},{'e':'lock.l','r':'a','n':'도어락','p':[3,1]},{'e':'vacuum.r','r':'a','n':'로봇청소기','p':[1,3]},{'e':'climate.a','r':'a','n':'난방','p':[4,1],'boiler':True},{'e':'switch.wash','r':'b','n':'세탁기','p':[7,2]}],
 'info':{'tab':['wx','ppl','elec','u1','bat','idle'],'wx':{'pm25':'sensor.out_pm','feel':'sensor.feel'},'out':{'h':'sensor.out_h','pm':'sensor.out_pm'},'air':{'a':{'t':'climate.a','h':'sensor.h_a','co2':'sensor.c_a','pm':'sensor.p_a'},'b':{'t':'sensor.t_b','h':'sensor.h_b'}},'people':[{'e':'person.me','n':'나'},{'e':'person.you','n':'너'}],'elec':{'now':'sensor.pow','day':'sensor.en','devs':[{'e':'sensor.wash_w','n':'세탁기'}]},
  'jobs':[{'k':'plug','e':'switch.wash','w':'sensor.wash_w','est':50,'n':'세탁기','i':'mdi:washing-machine','p':[7,.9,1]},{'k':'lg','e':'sensor.dry','end':'sensor.dry_end','done':['end'],'door':'binary_sensor.dry_door','n':'건조기','i':'mdi:tumble-dryer','p':[8,.9,1]},{'k':'vac','e':'vacuum.r','n':'로봇청소기','i':'mdi:robot-vacuum','cnt':['sensor.cnt1','sensor.cnt2']}],
  'robot':{'map':'camera.map','x':1,'z':3},'alert':{'doors':[{'e':'binary_sensor.door','n':'현관문','min':0}],'night':[23,6]},'check':{'parts':[{'e':'sensor.brush','n':'메인 브러시','s':'교체 시기'}]},'sys':[{'id':'u1','t':'서버','i':'mdi:server','r':[{'e':'sensor.disk','n':'저장 공간','k':'pct'},{'e':'sensor.up','n':'켜진 지','k':'up'},{'e':'update.x','n':'업데이트'}]}]}}
MK="""([c,S])=>{const T=new Date(Date.now()-3e6).toISOString();const Q={};for(const [e,[s,a]] of Object.entries(S))Q[e]={entity_id:e,state:s,attributes:{friendly_name:e,...a},last_changed:T,last_updated:T};window.BASE=Q;H.states={...Q};H.config={...H.config,time_zone:'Asia/Seoul'};
 H.formatEntityState=(s,x)=>String(x??s.state)+(s.attributes.unit_of_measurement?' '+s.attributes.unit_of_measurement:'');H.formatEntityAttributeValue=(s,a,x)=>String(x??s.attributes[a]);
 window.HQ=[];H.callWS=async q=>{if(/^history/.test(q.type||''))HQ.push([Date.parse(q.start_time),q.end_time?Date.parse(q.end_time):null,(q.entity_ids||[]).length]);if(/^(history)/.test(q.type||'')){const ids=q.entity_ids||[],r={},n=Date.now()/1000;for(const e of ids){const v=H.states[e]?.state,num=parseFloat(v);r[e]=Array.from({length:30},(_,i)=>({s:Number.isFinite(num)?String(num+(i%5)):i%3?v:'off',a:{},lu:n-86400+i*2880}))}return r}if(/^recorder/.test(q.type||''))(window.RQ||=[]).push(q.statistic_ids);if(/^recorder\\/stat/.test(q.type||'')){const r={},n=Date.now();for(const e of q.statistic_ids||[])r[e]=Array.from({length:40},(_,i)=>({start:n-864e5+i*216e4,end:n-864e5+(i+1)*216e4,mean:20+i%6,sum:i,change:.1,state:i}));return r}return {value:[]}};
 document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;
 window.SET=(o)=>{const n={...H.states};for(const [e,x] of Object.entries(o)){if(x===null)delete n[e];else n[e]={...BASE[e],state:x.s??BASE[e].state,attributes:x.a??BASE[e].attributes,last_updated:new Date().toISOString()}}H={...H,states:n};card.hass=H};
 window.TXT=()=>{const w=document.createTreeWalker(card.v.S,NodeFilter.SHOW_TEXT),L=[];let n;while(n=w.nextNode())if(!/STYLE|SCRIPT/.test(n.parentNode.tagName)&&n.textContent.trim())L.push(n.textContent.trim());for(const e of card.v.S.querySelectorAll('[aria-label],[title],[style]'))L.push(e.getAttribute('aria-label')||'',e.title||'',(e.getAttribute('style')||'').replace(/url\\([^)]*\\)/g,''));for(const e of card.v.S.querySelectorAll('svg path,svg rect'))L.push(e.getAttribute('d')||'',e.getAttribute('width')||'');return L.filter(t=>/undefined|NaN|\\bnull\\b|\\[object|Invalid|Infinity/.test(t)).slice(0,4)}}"""
TABS="()=>card.v.segB.map(b=>b.k)"
def tour(p,deep=False):
    O=[]
    for k in p.evaluate(TABS):
        p.evaluate("k=>{card.v.popEnd?.(true);if(card.v.sel)card.v.pick(null);card.v.segB.find(b=>b.k===k).click()}",k); settle(p,60); O+=[(k,x) for x in p.evaluate('TXT()')]
        for s in p.evaluate("()=>(card.v.sgB||[]).map(b=>b.k)"):
            p.evaluate("s=>card.v.sgB.find(b=>b.k===s)?.click()",s); settle(p,60); O+=[(k,s,x) for x in p.evaluate('TXT()')]
            if deep:
                for g in p.evaluate("()=>[...card.v.S.querySelectorAll('.bd [data-g]')].map(e=>e.dataset.g)")[:6]: p.evaluate("g=>card.v.S.querySelector(`.bd [data-g='${g}']`)?.click()",g); settle(p,250); O+=[(k,s,'펼침 '+g,x) for x in p.evaluate('TXT()')]
    for r in ('a','b'): p.evaluate("r=>{card.v.segB[0].click();card.v.pick(r)}",r); settle(p,60); O+=[('방 '+r,x) for x in p.evaluate('TXT()')]
    return O
with sync_playwright() as pw:
    b,p=page(pw,393,852,True,draw=False); p.set_default_timeout(60000); p.evaluate(MK,[C,S]); p.wait_for_function("()=>card.v?.up"); settle(p,4000)
    O=tour(p,True); ok('보통 값: 모든 탭과 줄에 이상한 말이 없음',not O,O[:6])
    J=lambda i:p.evaluate("(i)=>{const o=card.v.job(card.v.c.info.jobs[i]);return {act:o.act,done:o.done,val:o.val,sub:o.sub,pct:o.pct,un:!!o.un}}",i)
    # 전력으로 아는 세탁기: 15분 넘게 돈 것만 끝난 것으로 침(잠깐 쓴 것은 아님), 4분 안 끊김은 아직 도는 것
    r=p.evaluate("""()=>{const v=card.v,j=v.c.info.jobs[0],w=j.w,S=v.h.states[w],W=v.wl[w],m=6e4,n=Date.now(),R=[];for(const [st,a,b] of [['0',40,10],['0',12,6],['0',40,2],['unavailable',40,10],['120',40,0]]){v.h.states[w]={...S,state:st};v.wl[w]={start:n-a*m,last:n-b*m};v.dn&&(v.dn={...v.dn});const o=v.job(j);R.push([!!o.act,!!o.done])}v.h.states[w]=S;v.wl[w]=W;return R}"""); ok('세탁기: 30분 돈 뒤 꺼지면 끝남, 6분만 돌았으면 아님, 2분 쉬면 아직 도는 중',r[0]==[False,True] and r[1]==[False,False] and r[2][0] and r[4][0],r)
    j=J(1); left=p.evaluate("()=>Math.round((Date.parse(H.states['sensor.dry_end'].state)-Date.now())/6e4)"); ok('건조기: 끝나는 시각까지 남은 시간',j['act'] and re.match(r'\d+분',j['val']) and abs(int(re.match(r'\d+',j['val'])[0])-left)<=1,(j,left)); j=J(2); ok('로봇청소기: 진행률과 오늘 횟수',j['act'] and j['val']=='42%' and '진공 2회, 물걸레 1회' in j['sub'],j)
    p.evaluate("()=>SET({'sensor.dry':{s:'end'}})"); settle(p,300); j=J(1); ok('건조가 끝나고 문을 안 열었으면 끝남, 아직 꺼내지 않음',j['done'] and '꺼내지' in j['sub'],j); p.evaluate("()=>SET({'sensor.dry':{s:'end'},'binary_sensor.dry_door':{s:'on'}})"); settle(p,300); ok('문을 열면 끝남 표시가 사라짐',not J(1)['done'],J(1))
    j=J(0); ok('플러그로 아는 세탁기: 작동 중',j['act'],j); p.evaluate("()=>SET({'sensor.wash_w':{s:'0.4'}})"); settle(p,300); p.evaluate("()=>SET({})")
    # 로봇이 실제 자리를 따라감
    p.evaluate("()=>SET({'vacuum.r':{s:'cleaning'}})"); A=p.evaluate("()=>{const o=card.v.rb?.Q;if(!o)return null;o.updateWorldMatrix(true,false);const e=o.matrixWorld.elements;return [e[12],e[14]]}"); p.evaluate("()=>SET({'camera.map':{a:{...BASE['camera.map'].attributes,vacuum_position:{x:0,y:2500}}}})"); exec('try: p.wait_for_function("()=>{const o=card.v.rb?.Q;o.updateWorldMatrix(true,false);const e=o.matrixWorld.elements;return Math.hypot(e[12]-3.5,e[14]-3)<.3}",timeout=90000)\nexcept Exception: pass'); Z=p.evaluate("()=>{const o=card.v.rb?.Q;if(!o)return null;o.updateWorldMatrix(true,false);const e=o.matrixWorld.elements;return [e[12],e[14]]}"); ok('로봇청소기가 지도에 나온 자리로 움직임',Z and abs(Z[0]-3.5)+abs(Z[1]-3)<.8,(A,Z))
    for s in ('returning','docked','error','paused','unavailable','cleaning'): p.evaluate("(s)=>SET({'vacuum.r':{s}})",s); real(p,300,'로봇 상태가 바뀐 뒤'); q=p.evaluate("()=>card.v.rb.Q.position.toArray()"); (all(-20<v<20 for v in q)) or bad.append('로봇 자리 '+s)
    # 센서마다 이상한 값
    F=[]
    for e in S:
        for s in ('unknown','unavailable','','-5','99999999','abc',None):
            p.evaluate("([e,s])=>SET({[e]:s===null?null:{s,a:s==='unavailable'?{}:undefined}})",[e,s]); settle(p,20); x=p.evaluate('TXT()'); F+=[(e,s,q) for q in x]
        p.evaluate("(e)=>SET({[e]:{}})",e)
    ok('센서 하나씩 이상한 값(보던 탭)',not F,F[:8])
    for s in ('unknown','unavailable','','-5','99999999','abc',None):
        p.evaluate("(s)=>{const o={};for(const e in BASE)o[e]=s===null?null:{s,a:s==='unavailable'?{}:undefined};SET(o)}",s); settle(p,100); O=tour(p); ok(f'모든 센서가 {s!r}: 모든 탭에 이상한 말이 없음',not O,O[:6])
    p.evaluate("()=>{const o={};for(const e in BASE)o[e]={};SET(o)}"); O=tour(p); ok('되돌아오면 다시 보통',not O,O[:4])
    # 지난 기록 보기
    p.evaluate("()=>{card.v.segB[0].click();card.v.setLv(1)}"); settle(p,400); p.get_by_role('button',name='지난 하루 되돌려보기').click(); settle(p,1500); rp=p.evaluate("()=>!!card.v.rp"); ok('되돌려보기가 열림',rp)
    if rp:
        t0=p.evaluate("()=>card.v.rp.t"); p.evaluate("()=>{const k=[...card.v.S.querySelectorAll('.rp [tabindex],.rpb [tabindex],[role=slider]')].find(e=>e.offsetParent&&e.onkeydown);window.RK=k;k?.focus()}")
        if p.evaluate("()=>!!window.RK"): p.keyboard.press('ArrowLeft'); p.keyboard.press('ArrowLeft'); settle(p,300); t1=p.evaluate("()=>card.v.rp.t"); ok('왼쪽 화살표로 5분씩 앞으로',abs((t0-t1)-6e5)<2000,(t0-t1)); O=tour(p); ok('되돌려보는 동안에도 이상한 말이 없음',not O,O[:5])
    # 어느 날을 묻고 보여 주는지
    if rp:
        p.evaluate('()=>{card.v.rpClose();card.v.segB[0].click();if(card.v.sel)card.v.pick(null);card.v.rpOpen(0)}'); settle(p,1200)
        for off,nm in ((1,'하루 전'),(2,'하루 전'),(1,'하루 뒤')):
            p.evaluate('HQ.length=0'); p.get_by_role('button',name=nm,exact=True).click(); settle(p,900); r=p.evaluate("()=>({q:HQ.slice(),n:Date.now(),t0:card.v.rp?.t0,t1:card.v.rp?.t1,t:card.v.rp?.t})"); D=864e5; near=lambda a,b2:abs(a-b2)<9e5
            ok(f'{nm} → {off}일 전의 하루를 보여 줌',near(r['t1'],r['n']-off*D) and near(r['t0'],r['n']-(off+1)*D) and r['t0']<=r['t']<=r['t1'] and all(q[0]<=r['t0']+6e4 and (q[1] is None or q[1]>=r['t1']-6e4) for q in r['q']),r)
        p.get_by_role('button',name='실시간으로',exact=True).click(); settle(p,400); ok('실시간으로 돌아옴',not p.evaluate('!!card.v.rp'))
    # 추세를 접었다 펴도 5분 안에는 다시 묻지 않음
    p.evaluate("()=>{card.v.tr0={};card.v.gr=null;window.RQ=[];card.v.segB.find(b=>b.k==='온도').click()}"); settle(p,300); g=p.evaluate("()=>card.v.S.querySelector('.bd [data-g]')?.dataset.g")
    if g:
        tg=lambda:(p.evaluate("g=>card.v.S.querySelector(`.bd [data-g='${g}']`).click()",g),settle(p,500)); tg(); n1=p.evaluate('RQ.length'); tg(); tg(); ok('추세는 펼 때 한 번만 묻고, 접었다 펴도 바로 다시 묻지 않음',n1==1 and p.evaluate('RQ.length')==1,(n1,p.evaluate('RQ')))
    ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:4]); b.close()
print('실패',bad); sys.exit(bool(bad))
