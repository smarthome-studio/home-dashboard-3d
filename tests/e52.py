"""3차 감사(1.6.2): 정보 탭의 id 없는 카드, 높이를 안 적은 창문, 기울기만 되는 블라인드, 영하 온도 그래프, 기기 없는 집의 되돌려보기, 설정 검사 도구"""
import pathlib
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:800]); c or bad.append(n)
T_='custom:home-dashboard-3d'; R=[{'id':'a','name':'거실','rects':[[0,0,5,4]]}]; BASE={'type':T_,'rooms':R}
st=lambda e,s,**a:{'entity_id':e,'state':s,'attributes':{'friendly_name':'이름 '+e.split('.')[1],**a},'last_changed':'2026-12-28T10:00:00Z','last_updated':'2026-12-28T10:00:00Z'}
MK="""([c,S])=>{for(const s of S)H.states[s.entity_id]=s;H.states={...H.states};window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig(structuredClone(c));window.SENT=[];const h={...H,callService:(d,s,x)=>{if(d!=='system_log')SENT.push([d,s,x]);return Promise.resolve()}};v.hass=h;document.body.append(v)}"""
OPEN="async(c)=>{ed.dg&&ed.shut();ed.setConfig(c);ed.sp3=false;await ed.open();await __h3d.wait(100)}"
# 형식표만 따로
def sc(js,*a):
    r=subprocess.run(['node','-e',"const vm=require('vm'),fs=require('fs');vm.runInThisContext(fs.readFileSync('../src/schema.js','utf8')+';globalThis.SC=SC');const a=JSON.parse(process.argv[1]);console.log(JSON.stringify((()=>{"+js+"})()))",json.dumps(a)],capture_output=True,text=True); return json.loads(r.stdout) if r.returncode==0 else r.stderr
import subprocess
row=[{'e':'sensor.p','n':'전력'}]; I={'sys':[{'t':'가','r':row},{'id':'s0','t':'나','r':row},{'t':'다','r':row}],'tab':['s2','bat']}
r=sc("const n=SC.norm(a[0]),m=SC.norm(n.c);return [n.c.info.sys.map(q=>q.id),n.c.info.tab,n.wa,JSON.stringify(n.c)===JSON.stringify(m.c)]",{**BASE,'info':I}); ok('id를 안 적은 내 카드도 정보 탭 순서에 남고, 다른 id와 겹치지 않으며, 다시 읽어도 그대로',isinstance(r,list) and len(set(r[0]))==3 and r[0][1:]==['s0','s2'] and r[1]==['s2','bat'] and r[2]==[] and r[3],r)
r=sc("return a[0].map(u=>SC.norm({...a[1],furniture:[{k:'photo',x:1,z:1,img:u}]}).c.furniture[0].img??null)",['/local/a.jpg?v=2','/local/a..b.jpg','/local/..?x=1','/local/..#a','/local/x/./a.jpg'],BASE); ok('사진 주소가 /local 밖을 가리키지 못함',r==['/local/a.jpg?v=2','/local/a..b.jpg',None,None,None],r)
with sync_playwright() as pw:
    b,p=page(pw,1100,800,draw=False)
    # 정보 탭: 앞의 카드를 지워도 고른 카드가 밀리지 않음
    p.evaluate(OPEN,{**BASE,'info':{'sys':[{'t':'가','r':row},{'t':'나','r':row},{'t':'다','r':row}],'tab':['s0','s2']}}); r=p.evaluate("()=>{ed.tab='view';ed.sv2='info';ed.io='s0';ed.pick(null);[...ed.sd.querySelectorAll('button')].find(b=>b.textContent.includes('이 카드 지우기')).click();const o=ed.out().info;return o.tab.map(k=>o.sys.find(q=>q.id===k)?.t)}"); ok('앞의 카드를 지워도 고른 카드는 그대로',r==['다'],r)
    # 창틀 높이를 안 적은 창문: 다른 것을 고쳐도 높이가 그대로
    W=[1,-0.1,2.5,0]; HT="()=>{const c=ed.out(),v=document.createElement('home-dashboard-3d');v.setConfig(structuredClone(c));return [c.windows[0][4]??null,(v.v?.c??v.c).windows[0][4]??0.06]}"
    def win(js): p.evaluate(OPEN,{**BASE,'windows':[W]}); p.evaluate("()=>{ed.tab='open';ed.pick({t:'win',i:0})}"); p.evaluate(js); settle(p,100); return p.evaluate(HT)
    fld="const f=(t)=>[...ed.sd.querySelectorAll('.f')].find(x=>x.querySelector('label')?.textContent.startsWith(t)).querySelector('input,select');"
    r=[win("()=>{%s const i=f('창틀 색');i.value='#112233';i.dispatchEvent(new Event('change'));}"%fld),win("()=>{%s const i=f('창짝 수');i.value='3';i.dispatchEvent(new Event('change'));}"%fld),win("()=>{ed.hs={...ed.hs,states:{...ed.hs.states,'binary_sensor.w1':{entity_id:'binary_sensor.w1',state:'off',attributes:{device_class:'window',friendly_name:'창'}}}};ed.pick({t:'win',i:0});%s const i=f('열림 센서');i.value='binary_sensor.w1';i.dispatchEvent(new Event('change'));}"%fld)]
    ok('높이를 안 적은 창문은 색·창짝·센서를 바꿔도 높이가 그대로',r==[[0.06,0.06]]*3,r); p.evaluate("ed.shut()")
    # 기울기만 되는 블라인드
    dv=lambda e,n='기기',**k:{'e':e,'r':'a','n':n,'p':[1,1],**k}
    def card(devs,S,**k): p.evaluate(MK,[{**BASE,'devices':devs,**k},S]); p.wait_for_function("cw.v?.up&&cw.v.devs"); settle(p,100)
    r=[]
    for t in (30,0,100):
        card([dv('cover.b','블라인드')],[st('cover.b','open',supported_features=112,current_tilt_position=t)]); p.evaluate("cw.v.more('cover.b')"); settle(p,150); r.append(p.evaluate("()=>[...cw.v.pop.el.querySelectorAll('button.tall')].filter(b=>b.offsetWidth).map(b=>b.disabled)"))
    ok('기울기만 되는 블라인드는 기울어진 만큼만 열린 것으로 보고 더 열 수 있음',r==[[False,False,False],[False,False,True],[True,False,False]],r)
    card([dv('cover.b','블라인드')],[st('cover.b','open',supported_features=112)]); p.evaluate("cw.v.more('cover.b')"); settle(p,150); r=p.evaluate("()=>Math.round(cw.v.cvAt('cover.b'))"); ok('기울기를 알려 주지 않으면 예전처럼 상태로 봄',r==100,r)
    # 영하에서 거의 안 변한 온도
    card([dv('climate.h','난방')],[st('climate.h','heat',temperature=20,min_temp=7,max_temp=30,hvac_modes=['off','heat'],supported_features=385),st('sensor.t','-9.5',device_class='temperature')],info={'air':{'a':{'t':'sensor.t','ts':'sensor.t'}}})
    r=p.evaluate("""async()=>{const v=cw.v,n=Date.now();v.trendLoad=async(id)=>{v.tr0[id]={t:n,L:[[n-7e7,-10],[n-4e7,-9.8],[n-1e6,-9.5]]}};v.more('climate.h');for(let i=0;i<40&&!v.pop.el.querySelector('path.g1');i++){v.pop.upd();await new Promise(r=>setTimeout(r,50))}const d=v.pop.el.querySelector('path.g1')?.getAttribute('d')||'';return [...d.matchAll(/[ML][\\d.]+ (-?[\\d.]+)/g)].map(q=>+q[1])}"""); ok('영하의 온도 그래프도 칸 안에 그려짐',len(r)==3 and all(0<=y<=100 for y in r),r)
    # 기기가 없고 공기 센서만 있는 집
    card([],[st('sensor.t','21',device_class='temperature')],info={'air':{'a':{'t':'sensor.t'}}})
    r=p.evaluate("""async()=>{const v=cw.v,Q=[];v.h={...v.h,callWS:async(q)=>{Q.push(q);if(q.type==='history/history_during_period'&&!q.entity_ids.length)throw new Error('entity_ids must be provided');return {}}};await v.rpOpen(0);const o=[!!v.rp,Q.some(q=>q.entity_ids&&!q.entity_ids.length),v.S.textContent.includes('기록이 HA에 없습니다')];v.rp&&v.rpClose();return o}"""); ok('기기 없이 온도 센서만 있는 집도 되돌려보기가 열림',r==[True,False,False],r)
    # HA가 막 켜져 기록을 못 받았을 때
    card([],[st('sensor.w','3')],info={'jobs':[{'k':'plug','e':'sensor.w','w':'sensor.w','n':'세탁기','est':60}]}); p.wait_for_function('cw.v.hist?.ok') # 카드가 뜨면서 스스로 부르는 첫 요청이 끝난 뒤에 셈
    r=p.evaluate("""async()=>{const v=cw.v,T=window.setTimeout;let n=0,W=[];v.paN=0;v.h={...v.h,callWS:async()=>{n++;throw new Error('x')}};window.setTimeout=(f,t,...a)=>t===6e4?(W.push(f),1):T(f,t,...a);try{await v.past();for(let i=0;i<9&&W.length;i++){W.shift()();await new Promise(r=>T(r,20))}const bad=n;n=0;v.paN=0;await v.past();v.h={...v.h,callWS:async()=>{n++;return {}}};W.shift()();await new Promise(r=>T(r,20));return [bad,n,W.length,v.paN]}finally{window.setTimeout=T}}"""); ok('기록을 못 받으면 1분 뒤 다시 받고, 계속 안 되면 5번에서 멈춤',r==[6,2,0,0],r)
    b.close()
# 설정 검사 도구: 편집 화면이 묻는 것을 여기서도 알림
d=pathlib.Path(tempfile.mkdtemp()); D=[{'e':'switch.a','r':'a','n':'이름 a','p':[1,1]}]; INF={'alert':{'doors':[{'e':'binary_sensor.d%d'%i,'n':'문%d'%i} for i in range(4)]},'idle':{'n':'mobile_app_a','day':80,'night':10}}
S=[st('switch.a','on'),*[st('binary_sensor.d%d'%i,'off') for i in range(4)]]; (d/'s.json').write_text(json.dumps(S))
def chk(new,old=None):
    (d/'n.json').write_text(json.dumps(new)); (d/'o.json').write_text(json.dumps(old or {**BASE,'devices':D,'info':INF})); r=subprocess.run(['node','../tools/check.mjs',str(d/'n.json'),'--prev',str(d/'o.json'),'--states',str(d/'s.json')],capture_output=True,text=True); return r.returncode,r.stdout
G={**BASE,'devices':D,'info':INF}
r=chk(G); ok('검사 도구: 그대로면 아무 말도 없음',r[0]==0 and '문제 없음' in r[1],r)
for n,c,code,w in (('누르기 방식',{**G,'tap':'toggle'},0,'tap: toggle'),('스위치 이름',{**G,'devices':[{**D[0],'n':'거실 등'}]},0,'이름 "거실 등"'),('HA에 없는 도어락',{**G,'devices':[*D,{'e':'lock.x','r':'a','n':'현관','p':[1,1]}]},1,'lock.x'),('밝기 설정',{**G,'info':{**INF,'idle':{**INF['idle'],'night':100}}},0,'info.idle'),('알림 앱',{**G,'info':{**INF,'idle':{**INF['idle'],'n':'mobile_app_b'}}},1,'알림을 보낼 앱'),('문 알림 줄어듦',{**G,'info':{**INF,'alert':{'doors':INF['alert']['doors'][:1]}}},0,'info.alert의 내용이 줄었')):
    r=chk(c); ok('검사 도구: '+n+' 바뀐 것을 알림',r[0]==code and w in r[1],r)
print('실패',bad); sys.exit(1 if bad else 0)
