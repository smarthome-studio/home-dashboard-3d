"""A3 감사(1.6.2): 상태를 모르는 기기도 끌 수 있음, 누르는 사이 끊기거나 뒤집히면 보내지 않음, 한쪽 전원만 되는 기기, 키보드로도 끄기,
열린 차고문은 확인에 넣고 움직임 센서는 문으로 세지 않음, 화씨, 정보 탭의 빈 값, 빈 집에 붙여 넣기"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:700]); c or bad.append(n)
T_='custom:home-dashboard-3d'; R=[{'id':'a','name':'거실','rects':[[0,0,5,4]]}]
st=lambda e,s,**a:{'entity_id':e,'state':s,'attributes':{'friendly_name':'이름 '+e.split('.')[1],**a},'last_changed':'2026-12-28T10:00:00Z','last_updated':'2026-12-28T10:00:00Z'}
MK="""([c,S])=>{for(const s of S)H.states[s.entity_id]=s;H.states={...H.states};window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig(structuredClone(c));window.SENT=[];const h={...H,callService:(d,s,x)=>{if(d!=='system_log')SENT.push([d,s,x]);return Promise.resolve()}};window.HW=h;v.hass=h;document.body.append(v)}"""
SET="(s)=>{HW={...HW,states:{...HW.states,[s.entity_id]:s}};cw.hass=HW}"
dv=lambda e,n='기기',**k:{'e':e,'r':'a','n':n,'p':[1,1],**k}
with sync_playwright() as pw:
    b,p=page(pw,1100,800,draw=False)
    def card(devs,S,**k):
        p.evaluate(MK,[{'type':T_,'rooms':R,'devices':devs,**k},S]); p.wait_for_function("cw.v?.up&&cw.v.devs"); settle(p,100)
    pop=lambda e:p.evaluate("(e)=>{cw.v.more(e);return !!cw.v.pop}",e)
    B=lambda:p.evaluate("[...cw.v.pop.el.querySelectorAll('.sgm button,.gb button,.pf button,footer button,.p2 button,button.mid')].filter((b,i,a)=>a.indexOf(b)===i&&b.offsetWidth).map(b=>[b.textContent.trim(),b.disabled])")
    def cl(t,hold=0,key=0):
        h=p.evaluate_handle("(t)=>[...cw.v.shadowRoot.querySelectorAll('button')].find(b=>b.offsetWidth&&b.textContent.trim()===t)",t).as_element()
        if not h: return False
        if key: h.focus(); p.keyboard.press('Enter'); p.wait_for_function("(t)=>performance.now()-t>800",arg=p.evaluate("performance.now()")); p.keyboard.press('Enter')
        elif hold:
            q=h.bounding_box(); p.mouse.move(q['x']+q['width']/2,q['y']+q['height']/2); p.mouse.down(); return True
        else: h.click()
        settle(p,100); return True
    sent=lambda:p.evaluate("SENT.map(x=>x[0]+'.'+x[1])")
    # 모르는 커튼, 리모컨 기기
    card([dv('cover.x'),dv('switch.rf'),dv('lock.rf')],[st('cover.x','unknown',supported_features=11),st('switch.rf','off',assumed_state=True),st('lock.rf','locked',assumed_state=True)])
    pop('cover.x'); r=dict(map(tuple,B())); ok('상태를 모르는 커튼도 열고 닫을 수 있음',r.get('닫기') is False and r.get('열기') is False,r); cl('닫기'); ok('닫기가 나감',sent()==['cover.close_cover'],sent())
    pop('switch.rf'); p.evaluate("SENT.length=0"); cl('끄기'); ok('꺼진 것으로 보여도 리모컨 기기는 끄기를 보냄',sent()==['switch.turn_off'],sent())
    pop('lock.rf'); r=dict(map(tuple,B())); ok('리모컨 도어락은 잠김으로 보여도 잠글 수 있음',r.get('잠그기') is False,r)
    # 종류가 늦게 온 차고문
    card([dv('cover.g')],[st('cover.g','closed',supported_features=3)]); pop('cover.g'); p.evaluate(SET,st('cover.g','closed',supported_features=3,device_class='garage')); settle(p,150); r=[x[0] for x in B()]; ok('차고문이라고 늦게 알려져도 길게 누르기로 바뀜','길게 눌러 열기' in r and '닫기' in r,r)
    # 지원하는 쪽만
    card([dv('cover.o'),dv('media_player.t'),dv('media_player.s')],[st('cover.o','open',supported_features=2),st('media_player.t','on',supported_features=256,assumed_state=True),st('media_player.s','playing',supported_features=20)],check=True)
    pop('cover.o'); r=[x[0] for x in B()]; ok('닫기만 되는 커튼에 열기가 없음','열기' not in r and '닫기' in r,r); pop('media_player.t'); r=[x[0] for x in B()]; ok('끄기만 되는 리모컨 TV에 켜기가 없음','켜기' not in r and '끄기' in r,r)
    ok('전원 명령이 없는 스피커는 길게 눌러도 켜고 끄지 않음',p.evaluate("[cw.v.guard(cw.v.devs[2])()||null,!!cw.v.guard(cw.v.devs[1])()]")==[None,True])
    # 냉난방: 끊긴 것과 모르는 것
    A={'hvac_modes':['off','cool','heat'],'supported_features':385,'temperature':24,'min_temp':18,'max_temp':30}
    card([dv('climate.c',confirm=True)],[st('climate.c','cool',**A)]); pop('climate.c'); T='길게 눌러 끄기'; q0=dict(map(tuple,B())).get(T); p.evaluate(SET,st('climate.c','unavailable')); settle(p,150); q1=dict(map(tuple,B())).get(T); p.evaluate(SET,st('climate.c','unknown',**A)); settle(p,150); q2=dict(map(tuple,B())).get(T); ok('끊긴 에어컨은 못 끄고 모르는 에어컨은 끌 수 있음',[q0,q1,q2]==[False,True,False],[q0,q1,q2])
    # 누르는 사이 바뀜
    for n,s in (('끊기면',st('switch.pc','unavailable')),('다른 사람이 끄면',st('switch.pc','off'))):
        card([dv('switch.pc',confirm=True)],[st('switch.pc','on')]); pop('switch.pc'); a=cl(T,hold=1); p.evaluate(SET,s); p.wait_for_function("(t)=>performance.now()-t>1700",arg=p.evaluate("performance.now()")); p.mouse.up(); settle(p,100); ok(f'누르는 사이 {n} 명령을 보내지 않음',a and sent()==[],sent())
    p.evaluate("""()=>{const v=cw.v,d=v.devs[0];let g=v.guard(d);window.FL=[]; const o={on:true};const b=document.createElement('button');b.style.cssText='position:fixed;left:0;top:0;width:90px;height:90px;z-index:99999';b.textContent='t';document.body.append(b);window.HB=b;v.hold(b,()=>{const f=()=>FL.push(1);f.on=o.on;return f});window.OO=o}"""); p.mouse.move(40,40); p.mouse.down(); p.evaluate("OO.on=false"); p.wait_for_function("(t)=>performance.now()-t>1700",arg=p.evaluate("performance.now()")); p.mouse.up(); r1=p.evaluate("FL.length"); p.mouse.down(); p.wait_for_function("FL.length>0",timeout=9000); p.mouse.up(); ok('누르는 사이 켜짐과 꺼짐이 뒤집히면 하지 않고, 그대로면 함',r1==0,r1); p.evaluate("HB.remove()")
    # 키보드
    card([dv('switch.pc',confirm=True)],[st('switch.pc','on')],check=True); pop('switch.pc'); a=cl(T,key=1); ok('길게 눌러 끄기를 키보드로도 할 수 있음',a and sent()==['switch.turn_off'],sent())
    p.evaluate("()=>{cw.v.popEnd();cw.v.pend={};SENT.length=0;cw.v.ckStart()}"); settle(p,200); a=cl(T,key=1); ok('하나씩 확인에서도 키보드로 끔',a and sent()==['switch.turn_off'],(a,sent()))
    # 외출 전 확인
    card([dv('cover.g','차고'),dv('binary_sensor.m','움직임'),dv('binary_sensor.d','현관문'),dv('media_player.s','스피커'),dv('cover.c','커튼')],[st('cover.g','open',supported_features=3,device_class='garage'),st('binary_sensor.m','on',device_class='motion'),st('binary_sensor.d','on',device_class='door'),st('media_player.s','playing',supported_features=20),st('cover.c','open',supported_features=3)],check=True)
    r=p.evaluate("cw.v.ckList().map(v=>v.n)"); ok('열린 차고문은 넣고 움직임 센서와 커튼은 넣지 않음',sorted(r)==sorted(['차고','현관문','스피커']),r)
    p.evaluate("cw.v.ckStart()"); settle(p,200); r=p.evaluate("()=>{const v=cw.v,o={};for(let i=0;i<v.ck.L.length;i++){v.ckGo(i);v.ckUpd();o[v.ck.L[i].n]=[v.ck.p.textContent,!!v.ck.b]}return o}"); ok('차고문은 직접 닫으라고, 스피커는 직접 끄라고 함','직접 닫아' in r['차고'][0] and not r['차고'][1] and '직접 꺼' in r['스피커'][0] and not r['스피커'][1],r)
    p.evaluate("cw.v.pick('a')"); settle(p,200); r=p.evaluate("[...cw.v.bd.querySelectorAll('.gc')].map(g=>g.querySelector('h3')?.textContent)"); ok('방의 문 칸이 움직임을 열린 문으로 세지 않음',any((x or '').startswith('문') and '1개 열림' in x for x in r),r)
    # 화씨, 빈 값
    p.evaluate("H.config={...H.config,unit_system:{...(H.config?.unit_system||{}),temperature:'°F'}}")
    card([dv('light.living')],[st('sensor.feel','68',unit_of_measurement='°F'),st('weather.h','sunny',temperature=50,temperature_unit='°F')],weather='weather.h',info={'wx':{'feel':'sensor.feel'}}); ok('화씨 68도를 폭염이라고 하지 않음',p.evaluate("cw.v.xt()")==0,p.evaluate("cw.v.xt()")); p.evaluate("H.config.unit_system.temperature='°C'")
    card([dv('light.living')],[st('sensor.t0','0',unit_of_measurement='°C'),st('sensor.co','500',unit_of_measurement='ppm'),st('sensor.pm','80'),st('weather.h','unavailable',temperature=9)],weather='weather.h',info={'air':{'a':{'t':'sensor.t0','co2':'sensor.co','pm':'sensor.pm'}}}); r=p.evaluate("()=>{cw.v.pick(null);cw.v.sync();return cw.v.bd.textContent}"); settle(p,200); r=p.evaluate("cw.v.bd.textContent"); ok('매우 나쁨 옆에 나쁘게 만든 먼지 수치를 보임','먼지 80' in r and 'CO₂ 500' not in r,r[:300]); ok('끊긴 날씨의 옛 온도를 보이지 않음','바깥' not in r,r[:300])
    card([dv('light.living')],[st('sensor.t0','unavailable'),st('sensor.h0','44',unit_of_measurement='%')],info={'air':{'a':{'t':'sensor.t0','h':'sensor.h0'}}}); settle(p,200); r=p.evaluate("cw.v.bd.textContent"); ok('온도가 모두 끊겨도 습도는 보임','44%' in r,r[:300])
    r=p.evaluate("""async()=>{const v=cw.v;let F=0;v.h={...v.h,callWS:async q=>{if(q.type==='energy/get_prefs')return {energy_sources:[],device_consumption:[{stat_consumption:'sensor.e1'}]};if(F)throw new Error('x');return {'sensor.e1':[{change:2}]}}};v.elT=0;await v.elLoad();const a=v.el.D;F=1;v.elT=0;await v.elLoad();return [a,v.el.D]}"""); ok('전력을 새로 받지 못해도 오늘 쓴 양이 남음',r[0]=={'sensor.e1':2} and r[1]==r[0],r)
    r=p.evaluate("""()=>{const v=cw.v,f=(g)=>{const o=v.elSrc({energy_sources:g,device_consumption:[]});return [o.now,o.day]};return [f([{type:'grid',flow_from:[{stat_energy_from:'sensor.a'},{stat_energy_from:'sensor.b'}],flow_to:[{stat_energy_to:'sensor.c'}],power:[{stat_rate:'sensor.p'}]}]),f([{type:'grid',stat_energy_from:'sensor.a',stat_energy_to:null,stat_rate:'sensor.p'}]),f([{type:'grid',flow_from:[{stat_energy_from:'sensor.a'}],flow_to:[]}])]}"""); ok('예전 HA(2026.2까지)의 에너지 설정에서도 집 전체 계량기를 읽음',r==[[['sensor.p'],[['sensor.a',1],['sensor.c',-1],['sensor.b',1]]],[['sensor.p'],[['sensor.a',1]]],[[],[['sensor.a',1]]]],r)
    r=p.evaluate("""()=>{const v=cw.v,n=[];v.brDev=()=>({n:'mobile_app_x',b:'sensor.b'});v.brNow=()=>80;v.brSend=(D,l)=>n.push(l);const s={el:document.createElement('i')};for(let i=0;i<4;i++)v.brDim(s);v.brP(null);clearTimeout(v.brT);return n}"""); ok('밤낮 밝기를 안 적어도 알림을 되풀이해 보내지 않음',r==[],r)
    r=p.evaluate("()=>{ed.dg&&ed.shut();ed.setConfig({type:'%s',rooms:[],devices:[],face:180});return [ed.less({type:'%s',rooms:[{id:'a',name:'거실',rects:[[0,0,4,4]]}]}),ed.less({type:'%s',rooms:[]})]}"%(T_,T_,T_)); ok('빈 집에 붙여 넣을 때 집의 방향이 없어졌다고 묻지 않음',r[0]==[],r)
    # 종류 × 상태를 모두 짝지어 봄: 모름이나 리모컨이면 막힌 단추가 없고, 끊겼으면 모두 막히고, 어느 요약도 꺼짐·닫힘이라고 하지 않음
    D={'light':{'supported_color_modes':['onoff']},'switch':{},'fan':{'supported_features':48},'humidifier':{},'climate':{'hvac_modes':['off','heat'],'supported_features':385,'temperature':20},'media_player':{'supported_features':384},'cover':{'supported_features':11},'lock':{}}
    PW="[...cw.v.pop.el.querySelectorAll('.sgm button,.gb button,.p2 button')].filter(b=>b.offsetWidth).map(b=>[b.textContent.trim(),b.disabled])"
    for d,A in D.items():
        e=d+'.z'; W=[]; off={'cover':'closed','lock':'locked'}.get(d,'off'); on={'cover':'open','lock':'unlocked','climate':'heat'}.get(d,'on')
        for s,x,want in (('unknown',{},False),('unavailable',{},True),(off,{'assumed_state':True},False),(on,{'assumed_state':True},False)):
            card([dv(e,'가')],[st(e,s,**({} if s=='unavailable' else {**A,**x}))],check=True); pop(e); settle(p,60); r=p.evaluate(PW); (len(r)>=2 or s=='unavailable') and all(b==want for _,b in r) or W.append((s,x,r))
            if s in ('unknown','unavailable'):
                q=p.evaluate("(e)=>{const v=cw.v;v.popEnd();const o=[v.no(v.devs[0]),v.on(v.devs[0])];v.pick('a');return [...o,[...v.bd.querySelectorAll('.gc h3 small')].map(x=>x.textContent).join('|')+'|'+(e.startsWith('light')?v.hS.textContent:'')]}",e); q[0] and not q[1] and not re.search('꺼짐|닫힘|닫혔',q[2]) or W.append((s,q))
        ok(f'{d}: 모름·끊김·리모컨 상태를 꺼짐으로 다루지 않음',not W,W)
    # agy 감사에서 더 찾은 것
    card([dv('light.k','등',confirm=True),dv('light.n','등2')],[st('light.k','on',supported_color_modes=['onoff']),st('light.n','on',supported_color_modes=['onoff'])]); r=p.evaluate("()=>{const v=cw.v,[a,b]=v.devs;const f=v.guard(a)();f&&f();const s=SENT.map(x=>x[1]);v.h.states[a.e]={...v.h.states[a.e],state:'off'};return [!!f,s,!!v.guard(b)(),!!v.guard(a)()]}"); ok('끌 때 확인하는 조명은 아이콘을 길게 눌러 끌 수 있음',r==[True,['turn_off'],False,False],r)
    r=p.evaluate("()=>{const c={rooms:[],devices:[{e:'light.a',r:'a',al:'b'},{e:'light.b',r:'b'}],furniture:[]};ed.constructor;SC.dropRooms(c,(i)=>i==='b');return c.devices}") if p.evaluate("typeof SC!=='undefined'") else json.loads(subprocess.run(['node','-e',"const vm=require('vm'),fs=require('fs');vm.runInThisContext(fs.readFileSync('../src/schema.js','utf8')+';globalThis.SC=SC');const c={rooms:[],devices:[{e:'light.a',r:'a',al:'b'},{e:'light.b',r:'b'}],furniture:[]};SC.dropRooms(c,(i)=>i==='b');console.log(JSON.stringify(c.devices))"],capture_output=True,text=True).stdout); ok('지운 방에도 함께 보이던 기기의 표시가 남지 않음',r==[{'e':'light.a','r':'a'}],r)
    r=p.evaluate("""async()=>{const v=cw.v;v.h={...v.h,callWS:async()=>{throw new Error('x')}};v.tr0={};await v.trendLoad('sensor.q');const a=`${v.trend('sensor.q','t','sensor.q')}`;v.tr0['sensor.q']={t:0,L:[[1,20],[2,21],[3,22]]};await v.trendLoad('sensor.q');return [a,v.tr0['sensor.q'].L.length]}"""); ok('기록을 못 받은 것을 기록이 없다고 하지 않고, 보던 그래프는 남김','불러오지 못했습니다' in r[0] and r[1]==3,r)
    import pathlib; q=pathlib.Path(tempfile.mkdtemp())/'b.yaml'; q.write_text('a0: &a0 [x,x,x,x,x,x,x,x,x,x]\n'+''.join(f'a{i}: &a{i} [{",".join([f"*a{i-1}"]*10)}]\n' for i in range(1,9))+"type: custom:home-dashboard-3d\nrooms: []\n"); r=subprocess.run(['node','../tools/check.mjs',str(q)],capture_output=True,text=True,timeout=60); ok('몇 줄로 수억 개가 되는 설정은 검사 도구가 멈춤',r.returncode==1 and '비정상적으로 크' in r.stdout,(r.returncode,r.stdout[:200],r.stderr[:200]))
    # A1 2차: 붙여 넣은 설정이 묻지 않고 바꾸는 길
    r=p.evaluate("""()=>{ed.dg&&ed.shut();const T='custom:home-dashboard-3d',R=[{id:'a',name:'거실',rects:[[0,0,4,4]]}],set=(d,i,k)=>ed.setConfig({type:T,rooms:structuredClone(R),devices:d,...(i&&{info:i}),...k}),ask=(d,i)=>{const o={type:T,rooms:structuredClone(R),devices:d,...(i&&{info:i})};const v=ed.vet(o);return [ed.asks(o,v),ed.less(o)]},D=(e,n,k)=>({e,r:'a',n,p:[1,1],...k});
      const S=H.states;S['lock.here']={entity_id:'lock.here',state:'locked',attributes:{friendly_name:'현관 도어락'}};S['switch.pc']={entity_id:'switch.pc',state:'on',attributes:{friendly_name:'컴퓨터'}};S['switch.b']={entity_id:'switch.b',state:'on',attributes:{friendly_name:'선풍기'}};ed.hass={...H};const o={};
      set([]);o.off=ask([D('lock.gone','거실 등')])[0];o.two=ask([D('lock.here','현관 도어락 1'),D('lock.here','거실 등')])[0];
      set([D('switch.pc','컴퓨터',{confirm:true}),D('switch.pc','컴퓨터')]);o.dup=ask([D('switch.pc','컴퓨터')])[0];
      set([D('switch.pc','컴퓨터',{confirm:true})]);o.swap=ask([D('switch.b','선풍기')])[1];o.same=ask([D('switch.pc','컴퓨터',{confirm:true})]);
      set([],{idle:{dev:'0'.repeat(32),n:'mobile_app_a',b:'sensor.b',day:40,night:5}});o.idle=ask([],{idle:{dev:'1'.repeat(32),n:'mobile_app_a',b:'sensor.b',day:90,night:90}})[0];
      ed.setConfig({type:T,rooms:[],devices:[],check:true});o.chk=ed.less({type:T,rooms:[],check:false});return o}""")
    ok('HA에 아직 없는 도어락도 적용 전에 물음','lock.gone' in r['off'],r['off']); ok('도어락을 두 이름으로 넣으면 둘 다 보임','거실 등' in r['two'] and '도어락 1' in r['two'],r['two']); ok('예전 설정에 두 번 있던 기기의 확인이 풀리는 것도 물음','한 번 더 확인하던' in r['dup'],r['dup']); ok('개수가 같아도 빠진 기기를 알림',any('컴퓨터' in x for x in r['swap']) and r['same']==['',[]],(r['swap'],r['same'])); ok('백업의 대기 화면 밝기가 다르면 물음','밝기 설정이 바뀝니다' in r['idle'],r['idle']); ok('켜 둔 것을 끄는 답도 알림',any('하나씩 확인' in x for x in r['chk']),r['chk'])
    # A2·A5: 그래픽과 목록
    r=p.evaluate("""()=>{const f=(k)=>{ed.d={type:'x',rooms:[{id:'a',name:'거실',rects:[[0,0,5,4]]}],walls:[],windows:[],furniture:[],devices:[],plan:{auto:true}};const q={k,x:.62,z:2,w:1,d:.8};ed.wallSnap(q,true);return q.x!==.62};return [f('bapsang'),f('futon'),f('ceilac'),f('shelf')]}"""); ok('밥상과 이불은 벽에 붙지 않고 책장은 붙음',r==[False,False,False,True],r)
    RQ=[]; p.on('request',lambda q:'/local/fam' in q.url and RQ.append(q.url)); R2=[{'id':'a','name':'긴 집','rects':[[0,0,3,40]]}]
    p.evaluate(MK,[{'type':T_,'rooms':R2,'devices':[],'furniture':[{'k':'photo','x':1,'z':1,'w':.6,'h':.4,'img':'/local/fam.png?v=2'}]},[]]); p.wait_for_function("cw.v?.up"); ok('주소 끝에 ?v=2를 붙인 사진도 받아 옴',any('v=2' in q for q in RQ),RQ)
    r=p.evaluate("()=>{const v=cw.v;v.aoD=true;v.contact();return [v.ao.A.width,v.ao.A.height]}"); ok('좁고 긴 집도 그림자 그림이 그래픽 한계 안',max(r)<=4096 and min(r)>=64,r)
    r=p.evaluate("()=>{const v=cw.v,q=v.pad;v.pad={...q,l:900,r:400};v.moved=false;v.frame();const a=v.goal.r;v.pad=q;v.frame();return [a,v.goal.r]}"); ok('패널이 화면보다 넓어도 거리가 정상',r[0]>0 and r[0]<1e4,r)
    r=p.evaluate("()=>{const v=cw.v,s=window.setTimeout,L=[];v.clT=Date.now();v.clN=5;const g=v.R0.getContext(),o=g.isContextLost;g.isContextLost=()=>true;window.setTimeout=(f,ms)=>{L.push(ms===7?7:Date.now()-v.clT+ms/* 처음 잃은 때부터 셈. 느린 컴퓨터에서는 여기까지 오는 데 몇 초 걸림 */);if(ms===7)f();return 0};v.reGl(7);window.setTimeout=s;g.isContextLost=o;v.rtT=0;return L}"); ok('그래픽을 여러 번 잃어도 10분 뒤 다시 만듦',r[0]==7 and 6e5<=r[-1]<=602e3,r)
    p.evaluate("()=>{const P=Object.getPrototypeOf(cw.v),o=P.lay;P.lay=function(...a){const r=o.apply(this,a);P.lay=o;window.LOST=this.R0;this.R0.getContext().getExtension('WEBGL_lose_context').loseContext();return r}}"); p.evaluate(MK,[{'type':T_,'rooms':R,'devices':[]},[]]); p.wait_for_function("window.LOST&&cw.v?.up&&cw.v.R0&&cw.v.R0!==LOST&&!cw.v.R0.getContext().isContextLost()",timeout=60000); ok('만드는 동안 그래픽을 잃어도 다시 만듦',True)
    r=subprocess.run(['node','-e',"const vm=require('vm'),fs=require('fs');vm.runInThisContext(fs.readFileSync('../src/poly.js','utf8')+';globalThis.X=[cutL,outl,areaP]');const [c,o,a]=X,q=[0,0,4,4,null,0,{nw:[3,1],ne:[3,1]}];console.log(JSON.stringify([c(q).map(e=>e.a),a(o(q)),c([0,0,4,4,null,0,{nw:[1,1],ne:[2,1]}]).map(e=>e.a)]))"],capture_output=True,text=True).stdout; ok('한 변보다 길게 자른 두 모서리는 비율대로 줄임',json.loads(r)==[[2,2],14,[1,2]],r)
    ok('오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
