"""1.6.0에서 찾은 것: 정보 탭은 무관한 변화에 1초에 한 번만 다시 그림, 에너지 설정을 잠깐 못 읽어도 값이 바뀌지 않음, 멈춘 청소기 알림이 어느 집에서나 맞게 열림"""
from et import *
bad=[]
def ok(n,c,x=''):
    print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:400]); c or bad.append(n)
MK="""async([info,extra,ws])=>{window.K=(window.K||0)+1;document.body.innerHTML='';const S={...H.states};for(const [e,s,a] of extra)S[e]={entity_id:e,state:s,attributes:a||{},last_changed:new Date(Date.now()-36e5).toISOString(),last_updated:'2026-12-28T10:00:00Z'};window.W=ws;const h={...H,states:S,callWS:async(q)=>{if(q.type==='energy/get_prefs'){if(W==='err')throw {code:'unknown_error'};if(!W)throw {code:'not_found'};return W}return {}}};
 const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:1280px;height:800px';v.setConfig({type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'집'+K,rects:[[0,0,4,4]]}],info});v.hass=h;document.body.append(v);window.card=v;}"""
def mk(p,info,extra=[],ws=None): p.evaluate(MK,[info,extra,ws]); p.wait_for_function("card.v?.up",timeout=60000); p.wait_for_timeout(300)
with sync_playwright() as pw:
    b,p=page(pw,1300,850)
    mk(p,{'tab':['wx','bat','idle']},[['sensor.far','1']]); p.evaluate("()=>card.v.goTab('info')"); p.wait_for_timeout(1300)
    n=p.evaluate("""async()=>{let n=0;const v=card.v,o=v.icUpd.bind(v);v.icUpd=()=>{n++;o()};for(let i=0;i<60;i++){const h=card.hass;card.hass={...h,states:{...h.states,'sensor.far':{...h.states['sensor.far'],state:String(i)}}};await new Promise(r=>setTimeout(r,20))}const a=n;await new Promise(r=>setTimeout(r,1200));return [a,n]}"""); ok('무관한 변화 60번에 몇 번만 다시 그리고, 마지막 값도 반영',n[0]<=4 and n[1]>=1 and n[1]<=5,n)
    P={'energy_sources':[{'type':'home','stat_rate':'sensor.house','stat_energy_to':'x:h'}],'device_consumption':[]}; X=[['sensor.house','900',{'device_class':'power','unit_of_measurement':'W','friendly_name':'계량기'}],['sensor.tv_p','50',{'device_class':'power','unit_of_measurement':'W','friendly_name':'TV 전력'}]]
    mk(p,{'tab':['elec']},X,P); p.evaluate("()=>card.v.goTab('info')"); p.wait_for_timeout(400); g="()=>card.v.icC.elec?.innerText.replace(/\\s+/g,' ')||''"; a=p.evaluate(g); p.evaluate("async()=>{W='err';card.v.elT=0;await card.v.elLoad();card.v.icUpd()}"); p.wait_for_timeout(200); c=p.evaluate(g); ok('에너지 설정을 잠깐 못 읽어도 집 전체 값 그대로','집 전체' in a and a==c,(a,c)); ok('1분 뒤에 다시 읽음',p.evaluate("()=>{const q=3e5-(Date.now()-card.v.elT);return q>5e4&&q<=6e4+500}"))
    mk(p,{'jobs':[{'k':'vac','e':'vacuum.r','n':'로보락'}],'alert':{'doors':[{'e':'binary_sensor.d','n':'창고','min':5}]}},[['vacuum.r','error',{'friendly_name':'로보락'}]]); p.wait_for_timeout(300)
    t=p.evaluate("()=>card.v.bnE?.innerText||''"); ok('청소기 알림의 조사가 맞음','로보락이 멈췄습니다' in t,t); p.evaluate("()=>{window.MI=[];card.addEventListener('hass-more-info',e=>MI.push(e.detail.entityId));card.v.bnE.querySelector('.go').click()}"); p.wait_for_timeout(300); r=p.evaluate("()=>[MI[0],card.v.sel??null,!!card.v.bnE]"); ok('방을 모르면 그 기기의 창이 열리고 알림은 닫힘',r==['vacuum.r',None,False],r)
    # 코드 전체 정독에서 나온 것
    CF="async([c,S2,ms])=>{document.body.innerHTML='';window.SE='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:1280px;height:800px';try{v.setConfig({type:'custom:home-dashboard-3d',...c})}catch(e){SE=e.message}const S={...H.states};for(const [e,s,a] of S2)S[e]={entity_id:e,state:s,attributes:a||{},last_changed:new Date().toISOString(),last_updated:new Date().toISOString()};v.hass={...H,states:S};document.body.append(v);window.card=v;await new Promise(r=>setTimeout(r,ms))}"
    p.evaluate(CF,[{'rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4]],'temp':'sensor.t'},{'id':'b','name':'안방','rects':[[4,0,8,4]],'temp':'climate.c'}],'devices':[{'e':'light.living','r':'a','n':'등','p':[2,2]}]},[['sensor.t','21.37',{'device_class':'temperature'}],['climate.c','heat',{'current_temperature':22}]],100]); p.wait_for_function("card.v?.up",timeout=60000); p.wait_for_timeout(300); t=p.evaluate("()=>card.v.S.innerText"); ok('방 온도를 센서로 골라도 이름표에 나옴','21.4°' in t and '22°' in t,t[:300])
    for nm,c in (('네모가 틀린 방',{'rooms':[{'id':'a','rects':[[0,0,0,0]]}]}),('id 없는 방',{'rooms':[{'name':'거실','rects':[[0,0,4,4]]}]}),('빈 방 값',{'rooms':[None]})):
        p.evaluate(CF,[c,[],300]); t=p.evaluate("()=>[SE,card.innerText]"); ok(nm+': 죽지 않고 안내',t[0]=='' and ('방이 없습니다' in t[1] or '그린 집이' in t[1]),t)
    ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR); b.close()
print('실패',bad); sys.exit(bool(bad))
