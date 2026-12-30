"""전력 카드: 에너지 대시보드의 집 전체, 계통과 태양광, 기기만, 설정 없음, 직접 고름. 두 번 세지 않는지"""
from et import *
bad=[]
def ok(n,c,x=''):
    print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
CARD="""async([P,D,extra,S2])=>{document.body.innerHTML='';window.Q=[];const S={...H.states},E={...H.entities},A=(e,s,u,k,x={},d)=>{S[e]={entity_id:e,state:String(s),attributes:{friendly_name:x.n||e,device_class:k,unit_of_measurement:u,...x},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};E[e]={entity_id:e,device_id:d}};
 A('sensor.house','1.5','kW','power');A('sensor.grid','900','W','power');A('sensor.pv','400','W','power');A('sensor.tv_p','120','W','power',{n:'TV 전력'},'d1');A('sensor.tv_e','50','kWh','energy',{state_class:'total_increasing'},'d1');A('sensor.pc_p','300','W','power',{n:'컴퓨터 전력'},'d2');A('sensor.strip_p','330','W','power',{n:'멀티탭 전력'},'d3');A('sensor.dead_p','unavailable','W','power',{n:'꺼진 플러그'},'d4');for(const [e,s] of Object.entries(S2||{}))S[e].state=s;
 const c={type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'거실'+(window.NN=(window.NN||0)+1),rects:[[0,0,4,4]]}],info:{tab:['elec'],...(extra?{elec:extra}:{})}};const h={...H,states:S,entities:E,config:{...H.config,time_zone:'Asia/Seoul'},callWS:async(q)=>{Q.push(q);if(q.type==='energy/get_prefs'){if(!P)throw {code:'not_found'};return P}if(q.type.startsWith('recorder'))return Object.fromEntries(q.statistic_ids.filter(i=>D[i]!=null).map(i=>[i,[{change:D[i]/2},{change:D[i]/2}]]));return {}}};
 const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:1280px;height:860px';v.setConfig(c);v.hass=h;document.body.append(v);window.card=v;}"""
def run(p,P=None,D={},E=None,S=None):
    p.evaluate(CARD,[P,D,E,S]); p.wait_for_function("card.v?.up",timeout=60000); p.evaluate("()=>card.v.goTab('info')"); settle(p,500)
    return p.evaluate("()=>card.v.icC.elec?.isConnected?card.v.icC.elec.innerText.replace(/\\s+/g,' '):''")
G={'type':'grid','stat_energy_from':'x:in','stat_energy_to':'x:out','stat_rate':'sensor.grid'}; PV={'type':'solar','stat_energy_from':'x:pv','stat_rate':'sensor.pv'}; DV=[{'stat_consumption':'x:strip','stat_rate':'sensor.strip_p','name':'멀티탭'},{'stat_consumption':'x:pc','stat_rate':'sensor.pc_p','name':'컴퓨터','included_in_stat':'x:strip'}]
with sync_playwright() as pw:
    b,p=page(pw,1300,900,draw=False)
    r=run(p,{'energy_sources':[{'type':'home','stat_energy_to':'x:home','stat_rate':'sensor.house'},G,PV],'device_consumption':DV},{'x:home':8.4,'x:strip':2,'x:pc':1.5}); ok('집 전체 계량기가 있으면 그것을 씀',all(x in r for x in ['집 전체','1.50 kW','오늘 8.40 kWh','멀티탭 오늘 2.00 kWh 330 W','컴퓨터 오늘 1.50 kWh 300 W','그 밖 따로 재지 않는 것 1.17 kW']),r)
    q=p.evaluate("Q.find(q=>q.type.startsWith('recorder'))"); import datetime; t=datetime.datetime.fromisoformat(q['start_time'].replace('Z','+00:00'))+datetime.timedelta(hours=9,seconds=1); ok('오늘은 집이 있는 곳의 자정부터',t.hour==0 and t.minute==0,q['start_time'])
    r=run(p,{'energy_sources':[G,PV],'device_consumption':[]},{'x:in':5,'x:out':1,'x:pv':3}); ok('태양광 집은 계통과 더하고 판 전기를 뺌','1.30 kW' in r and '오늘 7.00 kWh' in r,r)
    r=run(p,{'energy_sources':[G,{**PV,'stat_rate':None}],'device_consumption':DV},{'x:in':5,'x:pv':3,'x:strip':2,'x:pc':1.5}); ok('발전 전력을 모르면 집 전체라고 하지 않음','330 W' in r and '900 W' not in r,r)
    r=run(p,{'energy_sources':[],'device_consumption':DV},{'x:strip':2,'x:pc':1.5}); ok('기기만 있으면 더하되 멀티탭 안의 기기는 두 번 세지 않음','330 W지금' in r.replace(' 지금','지금') and '오늘 2.00 kWh' in r and '재는 기기만 더한 값' in r,r)
    r=run(p,None,{'sensor.tv_e':0.8}); ok('에너지 대시보드가 없으면 전력을 재는 기기를 모음',all(x in r for x in ['재는 기기 4개','TV 오늘 0.80 kWh 120 W','꺼진 플러그 정보 없음']) and 'sensor.house' not in r and 'sensor.pv' not in r,r)
    r=run(p,None,{'sensor.tv_e':0.8},{'now':'sensor.house','devs':[{'e':'sensor.tv_p','n':'거실 TV'}]}); ok('직접 고른 것이 먼저','1.50 kW' in r and '거실 TV' in r and '컴퓨터' not in r,r)
    r=run(p,{'energy_sources':[{'type':'home','stat_energy_to':'x:home','stat_rate':'sensor.house'}],'device_consumption':[]},{},None,{'sensor.house':'unavailable'}); ok('계량기가 끊기면 0이나 다른 값으로 보이지 않음','–' in r and '0 W' not in r.split('지금')[0],r)
    C0=CARD; CARD=C0.replace("info:{tab:['elec'],","info:{"); r=run(p,{'energy_sources':[G],'device_consumption':DV},{'x:in':5}); ok('고르지 않으면 안 나오고 HA에 묻지도 않음',r=='' and not p.evaluate("Q.some(q=>q.type.startsWith('energy'))"),r); b.close()
print('실패',bad); sys.exit(bool(bad))
