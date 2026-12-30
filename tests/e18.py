import re
import json,os
os.environ['NEW']='1'
from et import *
import et
A={'a1':'거실','a2':'주방','a3':'안방','a4':'작은방','a5':'서재','a6':'욕실','a7':'안방 화장실','a8':'현관','a9':'베란다','b1':'드레스룸','b2':'집 전체'}
X=[]
def add(e,s,ar,n,**a): X.append((E(e,s,friendly_name=n,**a),ar))
for i,(k,n) in enumerate(A.items()):
    if k!='b2': add(f'light.l{i}','on' if i%2 else 'off',k,n+' 조명',supported_color_modes=['onoff'])
add('light.l99','on','a1','거실 스탠드',supported_color_modes=['brightness'],brightness=120)
add('media_player.tv1','off','a1','거실 TV',device_class='tv'); add('vacuum.r1','docked','a1','로봇청소기'); add('fan.c1','off','a1','거실 실링팬')
add('climate.c3','heat','a3','안방 보일러',hvac_modes=['off','heat'],current_temperature=22,temperature=23)
add('cover.k1','open','a1','거실 커튼',current_position=100); add('lock.d1','locked','a8','현관 도어락'); add('camera.c1','idle','a8','현관 카메라',entity_picture='/api/camera_proxy/camera.c1?token=x')
add('binary_sensor.f1','off','a8','현관문',device_class='door'); add('binary_sensor.w1','on','a1','거실 창문',device_class='window'); add('binary_sensor.d4','on','a4','작은방 문',device_class='door')
add('sensor.t1','23.1','a1','거실 온도',device_class='temperature'); add('sensor.h1','40','a1','거실 습도',device_class='humidity'); add('sensor.m1','2026-12-27','','이마트 의무휴업일')
H0=json.loads(json.dumps(HASS)); H0['areas']={k:{'name':v} for k,v in A.items()}
for s,a in X: H0['states'][s['entity_id']]=s; H0['entities'][s['entity_id']]={'entity_id':s['entity_id'],'area_id':a or None}
et.HASS.clear(); et.HASS.update(H0)
if __name__=='__main__':
  with sync_playwright() as pw:
    b,p=page(pw,1280,900); p.set_default_timeout(15000); p.evaluate("ed.setConfig({type:'custom:home-dashboard-3d',rooms:[],devices:[]});ed.small()"); p.screenshot(path='/tmp/a0.png')
    p.get_by_role('button',name='자동으로 만들기').click(); p.get_by_text('다른 구조 더 보기').click(); p.get_by_text('방 이름만 보고').click(); p.wait_for_timeout(200); p.screenshot(path='/tmp/a1.png'); print('기본 선택',p.evaluate("[...ed.box.querySelectorAll('input')].map(i=>i.checked)"))
    p.get_by_role('button',name=re.compile('집 만들기')).click(); p.wait_for_function('out.length>0'); c=p.evaluate('out.at(-1)'); json.dump(c,open('/tmp/auto.json','w'),ensure_ascii=False)
    print({r['name']:r['rects'][0] for r in c['rooms']}); print('창',len(c['windows']),'문',sum(1 for f in c['furniture'] if f.get('o')),'가구',[f['k'] for f in c['furniture'] if not f.get('o')]); print('기기',len(c['devices']),'벽',len(c['walls'])); print('센서',[f.get('e') for f in c['furniture'] if f.get('e')],[w[7] for w in c['windows'] if len(w)>7])
    print('검사',p.evaluate("ed.vet(structuredClone(ed.c))"))
    B(p,'집 고치기'); p.wait_for_timeout(700); p.screenshot(path='/tmp/a2.png'); print('나쁜 문',p.evaluate("ed.sync(),ed.bad.size"))
    # 여러 조합
    print(p.evaluate("""()=>{const N=['거실','주방','안방','작은방','서재','욕실','안방 화장실','현관','베란다','드레스룸','세탁실','복도','아이방','Kitchen','Bedroom 2','방3','발코니2'],R=[];let bad=0,n=0;ed.shut();
     for(let t=0;t<400;t++){const S=N.filter(()=>Math.random()<(t%10)/10+.08);if(!S.length)continue;const L=S.map((x,i)=>({id:'q'+i,name:x,k:null,dev:[],op:[],sen:{}}));
      const K=ed.arList().length&&((nm)=>{const o=ed.hs.areas;ed.hs.areas={z:{name:nm}};const k=ed.arList()[0].k;ed.hs.areas=o;return k});for(const l of L)l.k=K(l.name);
      let c;try{c=ed.arMake(L)}catch(e){R.push(S.join()+': '+e.stack.slice(0,200));continue}n++;
      const Q=c.rooms.map(r=>r.rects[0]);for(let i=0;i<Q.length;i++)for(let j=0;j<i;j++)if(Math.min(Q[i][2],Q[j][2])-Math.max(Q[i][0],Q[j][0])>.01&&Math.min(Q[i][3],Q[j][3])-Math.max(Q[i][1],Q[j][1])>.01){bad++}
      /* 모든 방이 문·통로·베란다 창으로 이어지는지 */
      const O=[...c.furniture.filter(f=>f.o).map(f=>f.o),...(c.plan.pass||[]),...c.windows],at=(x,z)=>c.rooms.findIndex(r=>{const q=r.rects[0];return x>q[0]&&x<q[2]&&z>q[1]&&z<q[3]}),G=c.rooms.map((_,i)=>i),f=(i)=>G[i]===i?i:f(G[i]);for(const o of O){const x=(o[0]+o[2])/2,z=(o[1]+o[3])/2;for(const[a,b]of[[.3,0],[0,.3]]){const i=at(x+a,z+b),j=at(x-a,z-b);if(i>=0&&j>=0)G[f(i)]=f(j)}}c.rooms.forEach((r,i)=>c.rooms.forEach((s,j)=>{if(r.group&&r.group===s.group)G[f(i)]=f(j)}));if(new Set(c.rooms.map((_,i)=>f(i))).size>1)R.push('끊김 '+S.join());
      const v=ed.vet(structuredClone(c));if(v.er.length)R.push(v.er.join())}return {n,bad,R:R.slice(0,6)}}"""))
    p.evaluate("""async()=>{document.getElementById('r').innerHTML='';document.body.style.margin=0;const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';v.setConfig({...out[0],type:'custom:home-dashboard-3d'});v.hass=H;document.body.append(v);window.card=v}"""); p.wait_for_function("card.v?.up",timeout=60000); p.wait_for_timeout(2500); p.screenshot(path='/tmp/a3.png')
    # 팝업
    f="n=>{const v=card.v,d=v.devs.find(x=>x.e===n);v.more(d.e,d)}"; Q="[...card.v.shadowRoot.querySelectorAll('.pp button')].map(b=>b.textContent+(b.disabled?'*':''))"
    p.evaluate(f,'lock.d1'); p.wait_for_timeout(400); print('도어락',p.evaluate(Q)); p.screenshot(path='/tmp/a4.png'); p.evaluate("calls.length=0"); L=lambda t:p.evaluate("t=>[...card.v.shadowRoot.querySelectorAll('.pp button')].find(b=>b.textContent.includes(t)).click()",t)
    BB=lambda:p.evaluate("()=>{const r=[...card.v.shadowRoot.querySelectorAll('.pp button')].find(b=>b.textContent.includes('열기')).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")
    U=lambda:[x for x in p.evaluate('calls') if x[0]=='lock']
    def press(ms,mv=0): p.evaluate('()=>{calls.length=0;HT.length=0}'); x,y=BB(); p.mouse.move(x,y); p.mouse.down(); p.wait_for_timeout(ms); mv and p.mouse.move(x+mv,y); mv and p.wait_for_timeout(1500); p.mouse.up(); p.wait_for_timeout(80); t=p.evaluate('HT'); return round(t[-1]-t[0]) if len(t)>1 else None,len(U())
    # 느린 컴퓨터는 정한 시간보다 오래 누르게 되므로, 실제로 누른 시간(ms)으로 판정함: 1.3초보다 짧으면 절대 열리지 않고, 넘으면 한 번만 열림
    p.evaluate("()=>{window.HT=[];for(const n of ['pointerdown','pointerup'])card.v.shadowRoot.addEventListener(n,e=>HT.push(e.timeStamp),true)}")
    R=[('톡 누름',press(50)),('0.8초',press(800)),('1.2초',press(1200)),('길게',press(2500))]; mv=press(400,40); print(R,'누르다 밀림',mv); p.screenshot(path='/tmp/a4b.png')
    for n,(t,c) in R:
        if t is None or c!=(1 if t>=1300 else 0): print('실패 도어락',n,'실제 누른 시간',t,'열린 횟수',c); bad18=True
    if mv[1]: print('실패 도어락을 누르다 손가락이 밀렸는데 열림',mv)
    assert R[0][1][1]==0 and R[-1][1][1]==1 and not mv[1] and 'bad18' not in globals()
    p.evaluate("card.v.popEnd()")
    p.evaluate("()=>{const v=card.v,d=v.devs.find(x=>x.e==='lock.d1');window.gd=v.guard(d)();calls.length=0;v.act(d)}"); print('길게 눌러도 안 열림',p.evaluate('gd===undefined&&calls.length===0')); p.evaluate("card.v.popEnd()")
    p.evaluate("()=>{const c=document.createElement('canvas');c.width=640;c.height=360;const x=c.getContext('2d');x.fillStyle='#456';x.fillRect(0,0,640,360);x.fillStyle='#fff';x.font='40px sans-serif';x.fillText('CAM',270,190);window.pic=c.toDataURL();window.loadCardHelpers=async()=>({createCardElement:(k)=>{window.cc=k;const e=document.createElement('div');e.innerHTML='<img style=width:100% src='+pic+'>';return e}})}")
    p.evaluate(f,'camera.c1'); p.wait_for_timeout(600); print('카메라',p.evaluate(Q),p.evaluate('cc')); p.screenshot(path='/tmp/a5.png'); p.evaluate("card.v.popEnd()"); print('닫으면 없앰',p.evaluate("!card.v.shadowRoot.querySelector('.cv0')"))
    p.evaluate("window.loadCardHelpers=undefined"); p.evaluate(f,'camera.c1'); p.wait_for_timeout(600); print('사진 실패',p.evaluate("card.v.shadowRoot.querySelector('.cv0').textContent")); p.evaluate("card.v.popEnd()")
    p.evaluate("window.S=(e,s)=>{H={...H,states:{...H.states,[e]:{...H.states[e],state:s}}};card.hass=H}"); D="()=>{const r={};card.v.sc.traverse(o=>{if(o.userData.open)r[o.userData.open]=o.visible});return r}"
    print('띠',p.evaluate(D)); p.evaluate("S('binary_sensor.w1','off');S('binary_sensor.f1','on')"); p.wait_for_timeout(500); print('바뀐 뒤',p.evaluate(D)); p.evaluate("S('binary_sensor.f1','unavailable')"); p.wait_for_timeout(200); print('끊기면',p.evaluate(D))
    print('하나씩 확인 숨김',p.evaluate("!card.v.shadowRoot.querySelector('.ckb')")); p.evaluate("card.v.goTab('info')"); p.wait_for_timeout(500); p.screenshot(path='/tmp/a6.png'); p.evaluate("card.v.shadowRoot.querySelector('[data-io]').click()"); p.wait_for_timeout(300); p.screenshot(path='/tmp/a7.png'); p.evaluate("card.v.shadowRoot.querySelector('[data-sl=\"3\"]').click()"); p.wait_for_timeout(300); print('대기 화면',p.evaluate("card.v.shadowRoot.querySelector('[data-id=idle]').textContent.slice(0,60)"))
    # 편집: 탭, 가구, 마트, 센서
    p.evaluate("document.body.innerHTML='<div id=r style=\"padding:16px;max-width:560px\"></div>';document.getElementById('r').append(ed);ed.hass=H"); B(p,'집 고치기'); p.wait_for_timeout(600); print('탭',p.evaluate("[...ed.tE.querySelectorAll('button span')].map(b=>b.textContent)"))
    T(p,'가구'); p.wait_for_timeout(300); print('처음 가구',p.evaluate("ed.sd.querySelectorAll('.as button').length")); p.screenshot(path='/tmp/a8.png'); p.get_by_role('button',name='더 보기').click(); p.wait_for_timeout(200); print('분류',p.evaluate("[...ed.sd.querySelectorAll('.wr button')].map(b=>b.textContent)")); p.get_by_label('가구 찾기').fill('피아노'); print('찾기',p.evaluate("ed.sd.querySelectorAll('.as button').length"))
    T(p,'문·창문'); p.evaluate("ed.pick({t:'win',i:0,n:0})"); p.wait_for_timeout(200); p.get_by_label('열림 센서').select_option('binary_sensor.d4'); print('창 센서',p.evaluate('ed.d.windows[0]')); p.get_by_label('열림 센서').select_option(''); print('뺌',p.evaluate('ed.d.windows[0]')); p.screenshot(path='/tmp/a9.png')
    i=p.evaluate("ed.d.furniture.findIndex(f=>f.e==='binary_sensor.f1')"); p.evaluate("i=>ed.pick({t:'door',i,n:0})",i); p.wait_for_timeout(200); print('도어락',p.get_by_label('도어락').input_value()); p.get_by_label('도어락').select_option(''); print('뺀 뒤',p.evaluate("ed.d.devices.filter(v=>v.e.startsWith('lock')).length")); p.get_by_label('도어락').select_option('lock.d1'); print('다시',p.evaluate("ed.d.devices.filter(v=>v.e.startsWith('lock'))"))
    T(p,'화면'); p.wait_for_timeout(300); p.get_by_role('button',name='정보 탭',exact=True).click(); p.wait_for_timeout(200); p.screenshot(path='/tmp/b1.png'); p.get_by_role('button',name='마트 휴무 카드 넣기').click(); p.wait_for_timeout(200); print('마트',p.evaluate('ed.d.info.mart')); p.get_by_role('button',name='빼기').click(); print('뺌',p.evaluate('[ed.d.info.mart,ed.d.info.tab]')); p.get_by_role('button',name='조작',exact=True).click(); p.locator('.ck').filter(has_text='하나씩 확인').click(); print('check',p.evaluate('ed.d.check'))
    p.get_by_role('button',name='완료').click(); p.wait_for_timeout(300)
    print('ERR',ERR); b.close()
    b,p=page(pw,390,780,True); p.set_default_timeout(20000); p.evaluate("ed.setConfig({type:'custom:home-dashboard-3d',rooms:[],devices:[]});ed.small()"); p.wait_for_timeout(200); p.screenshot(path='/tmp/m1.png'); p.get_by_role('button',name='자동으로 만들기').click(); p.get_by_text('다른 구조 더 보기').click(); p.get_by_text('방 이름만 보고').click(); p.get_by_role('button',name=re.compile('집 만들기')).click(); p.wait_for_function('out.length>0'); B(p,'집 고치기'); p.wait_for_timeout(500); T(p,'가구'); p.wait_for_timeout(300); p.screenshot(path='/tmp/m2.png')
    p.evaluate("async()=>{const c=out[0];ed.shut();document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';v.setConfig({...c,type:'custom:home-dashboard-3d'});v.hass=H;document.body.append(v);window.card=v}"); p.wait_for_function("card.v?.up",timeout=90000); p.evaluate(f,'lock.d1'); p.wait_for_timeout(700); p.screenshot(path='/tmp/m3.png'); b.close()
