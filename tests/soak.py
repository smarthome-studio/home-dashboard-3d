"""하루 종일 켜 둔 벽 태블릿을 흉내 냄 (전체 시험에는 안 들어감, 오래 걸림)
   쓰는 법: python3 soak.py [무관한 기기 수=5000] [시간=24] [idle]
   idle: 대기 화면(천천히 도는 집)을 켜 둔 채로. 아침저녁으로 깨우고, 밤에는 시계만 보이는 모습으로. 없으면 대기 화면을 끈 채로 탭과 팝업을 오감
   브라우저 시계를 1분씩 넘기며 분당 100번 상태를 바꾸고, 탭·팝업·화면 이동·HA 끊김을 섞음. 전력 카드 포함, 3D도 실제로 그림"""
import sys, time
IDLE='idle' in sys.argv; sys.argv=[a for a in sys.argv if a!='idle']
from et import *
N=int(sys.argv[1]) if len(sys.argv)>1 else 5000; HR=int(sys.argv[2]) if len(sys.argv)>2 else 24
c=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/fixtures/auto.json')); bad=[]
def ok(n,v,x=''): print(('통과 ' if v else '실패 ')+n,x,flush=True); v or bad.append(n)
SET="""([c,N])=>{window.S={...H.states};window.R={...H.entities};window.iso=()=>new Date().toISOString();const A=(e,s,a,d)=>{S[e]={entity_id:e,state:String(s),attributes:{friendly_name:a.n||e,...a},last_changed:iso(),last_updated:iso()};R[e]={entity_id:e,device_id:d}};
 for(const v of c.devices)if(!S[v.e])A(v.e,v.d==='sensor'?'22':'on',{n:v.n});
 const K=['power','energy','battery','temperature','humidity',undefined,'signal_strength','voltage'],U=['W','kWh','%','°C','%','','dBm','V'];for(let i=0;i<N;i++)A((i%5?'sensor':'binary_sensor')+'.x'+i,i%100,{n:'기기 '+i,device_class:K[i%8],unit_of_measurement:U[i%8],state_class:i%8===1?'total_increasing':'measurement'},'d'+(i>>2));
 A('sensor.grid','900',{device_class:'power',unit_of_measurement:'W'});A('sensor.pv','400',{device_class:'power',unit_of_measurement:'W'});const DV=[];for(let i=0;i<40;i++){A('sensor.p'+i,50+i,{n:'플러그 '+i,device_class:'power',unit_of_measurement:'W'},'p'+i);A('sensor.e'+i,100+i,{n:'플러그 '+i,device_class:'energy',unit_of_measurement:'kWh',state_class:'total_increasing'},'p'+i);DV.push({stat_consumption:'sensor.e'+i,stat_rate:'sensor.p'+i,name:'플러그 '+i})}
 const P={energy_sources:[{type:'grid',stat_energy_from:'sensor.ge',stat_rate:'sensor.grid'},{type:'solar',stat_energy_from:'sensor.pe',stat_rate:'sensor.pv'}],device_consumption:DV};window.WS={};
 const callWS=async q=>{WS[q.type]=(WS[q.type]||0)+1;if(window.OFF)throw {code:3,message:'lost'};if(q.type==='energy/get_prefs')return P;if(q.type.startsWith('recorder'))return Object.fromEntries((q.statistic_ids||[]).map(i=>[i,[{change:1.2}]]));return {}};
 window.HB={...H,entities:R,config:{...H.config,time_zone:'Asia/Seoul'},callWS};window.KS=Object.keys(S);
 document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block;width:640px;height:420px';v.setConfig({...c,info:{...(c.info||{}),tab:['wx','ppl','elec','bat','idle'],alert:{doors:[{e:'binary_sensor.x0',n:'현관문',min:5}]}}});v.hass={...HB,states:S};document.body.append(v);window.card=v;window.mx=0;window.T=0;window.C=0}"""
PUSH="""(n)=>{for(let k=0;k<n;k++){const own=k%5===0,e=own?card.v.devs[(Math.random()*card.v.devs.length)|0].e:k%5===1?'sensor.p'+((Math.random()*40)|0):KS[(Math.random()*KS.length)|0],o=S[e];if(!o)continue;let s=o.state;s=['on','off'].includes(s)?(Math.random()<.5?'on':'off'):isNaN(s)?s:String(+(Math.random()*100).toFixed(1));S={...S,[e]:{...o,state:s,last_updated:iso(),...(s!==o.state?{last_changed:iso()}:{})}};const t=RP();card.hass={...HB,states:S};const d=RP()-t;T+=d;C++;mx=Math.max(mx,d)}}"""
with sync_playwright() as pw:
    b,p=page(pw,640,420); p.evaluate("()=>{const q=performance.now.bind(performance);window.RP=q}")
    p.evaluate(SET,[c,N]); p.wait_for_function("card.v?.up",timeout=120000); settle(p,1500)
    # 시계는 직접 넘김: Date만 앞으로 밀고, 카드가 거는 긴 타이머는 짧게 줄임. 실제 그리기와 rAF는 그대로 둠
    p.evaluate("()=>{const D0=Date.now.bind(Date),OD=Date;window.off=0;window.Date=class extends OD{constructor(...a){a.length?super(...a):super(D0()+off)}static now(){return D0()+off}}}")
    cd=p.context.new_cdp_session(p); cd.send('Performance.enable'); cd.send('HeapProfiler.enable')
    def mem():
        for _ in range(2): cd.send('HeapProfiler.collectGarbage')
        m={x['name']:x['value'] for x in cd.send('Performance.getMetrics')['metrics']}; g=p.evaluate("()=>{const i=card.v.R?.info;return i?[i.memory.geometries,i.memory.textures,i.programs.length]:[0,0,0]}")
        return [round(m['JSHeapUsedSize']/1e6,1),int(m['Nodes']),int(m['JSEventListeners'])]+g
    TB=[('room',''),('조명',''),('온도','t'),('etc',''),('info','')]; L=[]; FR=[]; t0=time.time()
    for h in range(HR):
        p.evaluate("()=>{T=0;C=0;mx=0}")
        for m in range(60):
            p.evaluate("()=>{off+=6e4;card.v.pulse?.();card.v.clk?.()}"); p.evaluate(PUSH,100)
            if IDLE:
                if m==0: p.evaluate("(h)=>{card.v.wake();card.v.sleep()}",h)  # 밤(23~6시)에는 카드가 스스로 검은 화면으로
                p.evaluate("()=>new Promise(r=>setTimeout(r,120))")  # 실제로 도는 동안
                if m==30: FR.append(p.evaluate("async()=>{const i=card.v.R.info.render,a=i.frame,t=RP();await new Promise(r=>setTimeout(r,1500));return [card.v.slp?card.v.slp.bk?'밤':'도는 중':'깨어남',Math.round((i.frame-a)/(RP()-t)*1000)]}"))
                if m in(40,42): p.evaluate("(on)=>{if(!on){window.S1=S;const u={...S};for(const d of card.v.devs)u[d.e]={...u[d.e],state:'unavailable'};S=u}else S=S1;card.hass={...HB,states:S,connected:on}}",m==42)
                continue
            if m%6==0: p.evaluate("(t)=>card.v.goTab(t[0],t[1])",list(TB[(m//6)%5]))
            if m%15==7: p.evaluate("(i)=>{const d=card.v.devs[i%card.v.devs.length];card.v.more(d.e)}",h*4+m//15)
            if m%15==9: p.evaluate("()=>card.v.popEnd(true)")
            if m==30: p.evaluate("()=>{const q=card;q.remove();document.body.append(q)}")          # 다른 화면에 갔다 옴
            if m==40: p.evaluate("()=>{window.OFF=true;const u={...S};for(const d of card.v.devs)u[d.e]={...u[d.e],state:'unavailable'};window.S1=S;S=u;card.hass={...HB,states:S,connected:false}}")
            if m==42: p.evaluate("()=>{window.OFF=false;S=S1;card.hass={...HB,states:S}}")          # HA 재시작
            if m%10==0: settle(p,60)
        if h%8==7: p.evaluate("()=>{card.v.teardown();card.v.start()}"); p.wait_for_function("card.v.up",timeout=120000)   # 오래 떠났다 다시 옴
        if IDLE: p.evaluate('()=>card.v.wake()')
        p.evaluate("()=>card.v.goTab('room','')"); settle(p,500); x=mem(); r=p.evaluate("()=>[+(T/C).toFixed(2),+mx.toFixed(1)]"); L.append(x); print(f'{h+1:2}시간  메모리 {x[0]}MB  DOM {x[1]}  리스너 {x[2]}  모양 {x[3]} 그림 {x[4]} 셰이더 {x[5]}  갱신 평균 {r[0]}ms 최대 {r[1]}ms',flush=True)
    a,z=L[min(2,len(L)-1)],L[-1]; print('걸린 시간',int(time.time()-t0),'초, HA에 물은 횟수',p.evaluate('WS'))
    ok('메모리가 늘지 않음',z[0]<a[0]*1.15+1,(a[0],z[0])); ok('화면 요소·리스너가 늘지 않음',z[1]<a[1]*1.2+200 and z[2]<a[2]*1.2+100,(a[1:3],z[1:3])); ok('그래픽 자원이 늘지 않음',z[3]<=a[3]*1.05+5 and z[4]<=a[4]+5,(a[3:],z[3:]))
    ok('에너지 설정은 5분에 한 번을 넘지 않게 물음',p.evaluate("WS['energy/get_prefs']||0")<=HR*13+5); p.evaluate("()=>card.v.goTab('info')"); settle(p,1500); t=p.evaluate("card.v.icC.elec?.innerText.replace(/\\s+/g,' ')||''"); ok('하루 뒤에도 전력 카드가 보임','W' in t,t[:120])
    if IDLE: n=[f for k,f in FR if k=='밤']; d=[f for k,f in FR if k=='도는 중']; print('   1초에 그린 장수: 도는 중',d,'밤',n); ok('대기 화면 동안 집이 돌고, 밤에는 3D를 거의 안 그림',(not d or min(d)>0) and (not n or max(n)<=2),FR)
    else: p.evaluate("()=>{const u={...S};for(const d of card.v.devs)if(u[d.e]&&d.e.startsWith('fan.'))u[d.e]={...u[d.e],state:'off'};S=u;card.hass={...HB,states:S};card.v.goTab('room','')}"); p.wait_for_function('card.v.qd',timeout=180000) # 버전마다 한 번 하는 속도 재기(60장쯤 그림)는 바쁘면 미뤄지다가 가만히 둔 이때 시작하기도 함. 끝난 뒤에 셈
    if not IDLE: settle(p,1500); f=p.evaluate('async()=>{const i=card.v.R.info.render,a=i.frame;await new Promise(r=>setTimeout(r,3000));return i.frame-a}'); ok('대기 화면을 끄고 팬도 멈춘 채 가만히 두면 다시 그리지 않음',f<=2,f)
    ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
