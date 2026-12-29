from et import *
made=json.load(open('/tmp/made2.json')); XS='"><img src=x onerror=window.pwn=1>'
with sync_playwright() as pw:
    b,p=page(pw,1300,860); p.evaluate("""c=>{Object.assign(H.states,Object.fromEntries([['sensor.b1','12','battery','현관 도어 배터리','%'],['sensor.b2','80','battery','리모컨 배터리','%'],['sensor.pw','412','power','세탁기 전력','W'],['sensor.dust','42','pm25','거실 초미세먼지','µg/m³']].map(([e,s,d,n,u])=>[e,{entity_id:e,state:s,last_changed:'',attributes:{device_class:d,friendly_name:n,unit_of_measurement:u}}])),{'person.a':{entity_id:'person.a',state:'home',last_changed:new Date(0).toISOString(),attributes:{friendly_name:'아빠'}},'person.b':{entity_id:'person.b',state:'not_home',last_changed:new Date(0).toISOString(),attributes:{friendly_name:'언니'}},'lock.d':{entity_id:'lock.d',state:'locked',last_changed:'',attributes:{friendly_name:'현관 도어락'}}});ed.hass=H;ed.setConfig(c)}""",made)
    B(p,'집 고치기'); p.wait_for_timeout(700); t0=p.evaluate("JSON.stringify(ed.out())"); T(p,'정보'); p.wait_for_timeout(200)
    I=lambda:p.evaluate("ed.d.info"); print('열기만 하면 그대로',t0==p.evaluate("JSON.stringify(ed.out())"))
    p.get_by_label('배터리',exact=True).uncheck(); p.get_by_role('button',name='가족 위로').click(); print('끄기·순서',I())
    p.get_by_role('button',name='가족 내용 고르기').click(); p.get_by_label('언니',exact=True).uncheck(); w=p.get_by_label('보일 이름'); w.fill('나'); w.press('Enter'); print('가족',I()['people'])
    p.get_by_role('button',name='날씨 내용 고르기').click(); p.get_by_label('초미세먼지 (PM2.5)').select_option('sensor.dust'); print('날씨',I()['wx'])
    B(p,'내 카드 만들기'); w=p.get_by_label('카드 이름'); w.fill('세탁실'); w.press('Enter'); s=p.get_by_label('카드에 넣을 항목 찾기')
    for q,n in (('전력','세탁기 전력'),('도어락','현관 도어락'),('메인등','거실 메인등')):
        s=p.get_by_label('카드에 넣을 항목 찾기'); s.fill(q); p.locator('.ls button').filter(has_text=n).first.click(); p.wait_for_timeout(80)
    p.get_by_role('button',name='현관 도어락 위로').click(); print('내 카드',json.dumps(I(),ensure_ascii=False)); p.evaluate("ed.ig='';ed.side()"); p.screenshot(path='/tmp/n1.png')
    B(p,'정보 탭 미리보기'); p.wait_for_timeout(5000); print('화면',p.evaluate("[...ed.v3.v.ic.querySelectorAll('section')].map(s=>s.textContent.slice(0,110))")); p.screenshot(path='/tmp/n2.png')
    p.evaluate("ed.prev(false)"); B(p,'이 카드 지우기'); print('지움',I())
    for n in ['가족','날씨','대기 화면']: p.locator(".ifc>.ih .ck").filter(has_text=n).click()
    print('모두 끔',I()['tab']); p.evaluate("ed.prev(true)"); p.wait_for_timeout(2500); print('탭 버튼',p.evaluate("ed.v3.v.segB.map(b=>b.textContent)")); p.evaluate("ed.prev(false)")
    for i in range(6): p.keyboard.press('Control+z')
    # 악성 이름
    p.evaluate("x=>{ed.edit(d=>{d.info={sys:[{id:x,t:x,i:x,r:[{e:'sensor.pw',n:x},{n:x}]}],people:[{e:'person.a',n:x}]}});ed.io=x;ed.side();ed.prev(true);ed.v3.v.goTab('info')}",XS); p.wait_for_timeout(3000); print('pwn',p.evaluate('window.pwn'))
    b.close()
    b,p=page(pw,390,780,True); p.evaluate("c=>{ed.setConfig(c)}",made); B(p,'집 고치기'); p.wait_for_timeout(600); T(p,'정보'); p.wait_for_timeout(300); print('폰 넘침',p.evaluate("[ed.sd.scrollWidth,ed.sd.clientWidth,ed.tE.scrollWidth,ed.tE.clientWidth]")); p.screenshot(path='/tmp/n3.png'); b.close()
    print('ERR',[x for x in dict.fromkeys(ERR) if 'parallel' not in x][:6])
