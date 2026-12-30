"""정보 탭 고치기: 카드 끄기와 순서, 가족, 날씨에 넣을 센서, 내 카드, 미리보기, 모두 끄기, 되돌리기, 이름에 든 코드, 폰 폭"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
made=json.load(open('/tmp/made2.json')); XS='"><img src=x onerror=window.pwn=1>'
with sync_playwright() as pw:
    b,p=page(pw,1300,860); p.set_default_timeout(40000); p.evaluate("""c=>{Object.assign(H.states,Object.fromEntries([['sensor.b1','12','battery','현관 도어 배터리','%'],['sensor.b2','80','battery','리모컨 배터리','%'],['sensor.pw','412','power','세탁기 전력','W'],['sensor.dust','42','pm25','거실 초미세먼지','µg/m³']].map(([e,s,d,n,u])=>[e,{entity_id:e,state:s,last_changed:'',attributes:{device_class:d,friendly_name:n,unit_of_measurement:u}}])),{'person.a':{entity_id:'person.a',state:'home',last_changed:new Date(0).toISOString(),attributes:{friendly_name:'아빠'}},'person.b':{entity_id:'person.b',state:'not_home',last_changed:new Date(0).toISOString(),attributes:{friendly_name:'언니'}},'lock.d':{entity_id:'lock.d',state:'locked',last_changed:'',attributes:{friendly_name:'현관 도어락'}}});ed.hass=H;ed.setConfig(c)}""",made)
    B(p,'집 고치기'); p.wait_for_timeout(700); t0=p.evaluate("JSON.stringify(ed.out())"); T(p,'정보'); p.wait_for_timeout(200)
    I=lambda:p.evaluate("ed.d.info||{}"); ok('정보 탭을 열기만 하면 아무것도 안 바뀜',t0==p.evaluate("JSON.stringify(ed.out())"))
    C=lambda:p.evaluate("[...ed.sd.querySelectorAll('.ifc>.ih .ck')].map(e=>[e.textContent.trim(),e.querySelector('input').checked])"); c0=C(); ok('처음에는 날씨, 가족, 배터리, 대기 화면이 켜져 있고 전력은 꺼져 있음',{n:v for n,v in c0}=={'날씨':True,'가족':True,'배터리':True,'대기 화면':True,'전력':False},c0)
    p.get_by_label('배터리',exact=True).uncheck(); p.get_by_role('button',name='가족 위로').click(); ok('끈 카드는 빠지고, 위로 올린 카드가 앞으로',I().get('tab')==['ppl','wx','idle'],I())
    p.get_by_role('button',name='가족 내용 고르기').click(); p.get_by_label('언니',exact=True).uncheck(); w=p.get_by_label('보일 이름'); w.fill('나'); w.press('Enter'); ok('가족: 뺀 사람은 빠지고 바꾼 이름이 들어감',I().get('people')==[{'e':'person.a','n':'나'}],I())
    p.get_by_role('button',name='날씨 내용 고르기').click(); p.get_by_label('초미세먼지 (PM2.5)').select_option('sensor.dust'); ok('날씨에 초미세먼지 센서',I().get('wx')=={'pm25':'sensor.dust'},I())
    B(p,'내 카드 만들기'); w=p.get_by_label('카드 이름'); w.fill('세탁실'); w.press('Enter')
    for q,n in (('전력','세탁기 전력'),('도어락','현관 도어락'),('메인등','거실 메인등')): s=p.get_by_label('카드에 넣을 항목 찾기'); s.fill(q); p.locator('.ls button').filter(has_text=n).first.click(); p.wait_for_timeout(80)
    p.get_by_role('button',name='현관 도어락 위로').click(); i=I(); g=(i.get('sys') or [{}])[0]; ok('내 카드: 이름과 고른 항목, 바꾼 순서',len(i.get('sys',[]))==1 and g.get('t')=='세탁실' and [(r['e'],r['n']) for r in g.get('r',[])]==[('lock.d','현관 도어락'),('sensor.pw','세탁기 전력'),('light.living','거실 메인등')] and i['tab']==['ppl','wx','idle',g['id']],i); p.evaluate("ed.ig='';ed.side()"); p.screenshot(path='/tmp/n1.png')
    B(p,'정보 탭 미리보기'); p.wait_for_function('ed.v3&&ed.v3.v&&ed.v3.v.up',timeout=60000); p.wait_for_timeout(1200); r=p.evaluate("[...ed.v3.v.ic.querySelectorAll('section')].map(s=>s.textContent)"); p.screenshot(path='/tmp/n2.png')
    ok('미리보기에 고른 순서대로 네 장, 배터리는 없음',len(r)==4 and all(x.startswith(n) for x,n in zip(r,('가족','날씨','대기 화면','세탁실'))),r); r+=['']*4; ok('가족 카드에는 나만',('나' in r[0] and '집' in r[0]) and '언니' not in r[0] and '아빠' not in r[0],r[0]); ok('날씨 카드에 온도와 초미세먼지 등급(42는 나쁨)','3°' in r[1] and '초미세먼지' in r[1] and '나쁨' in r[1],r[1]); ok('내 카드에 항목과 값',all(w in r[3] for w in('현관 도어락','세탁기 전력','412W','거실 메인등')) and r[3].index('현관 도어락')<r[3].index('세탁기 전력'),r[3])
    p.evaluate("ed.prev(false)"); B(p,'이 카드 지우기'); i=I(); ok('내 카드를 지우면 순서에서도 빠짐',not i.get('sys') and i['tab']==['ppl','wx','idle'],i)
    for n in ['가족','날씨','대기 화면']: p.locator(".ifc>.ih .ck").filter(has_text=n).click()
    ok('모두 끔',I()['tab']==[],I()); p.evaluate("ed.prev(true)"); p.wait_for_function('ed.v3&&ed.v3.v&&ed.v3.v.up',timeout=60000); r=p.evaluate("ed.v3.v.segB.map(b=>b.textContent)"); ok('모두 끄면 정보 탭이 사라짐',r==['홈','조명','온도','기기'],r); p.evaluate("ed.prev(false)")
    for i in range(60):
        if not p.evaluate('ed.und.length'): break
        p.keyboard.press('Control+z')
    ok('끝까지 되돌리면 처음과 똑같음',p.evaluate("JSON.stringify(ed.out())")==t0 and i>5,i)
    # 악성 이름
    p.evaluate("x=>{ed.edit(d=>{d.info={sys:[{id:'u1',t:x,i:x,r:[{e:'sensor.pw',n:x},{n:x}]}],people:[{e:'person.a',n:x}]}});ed.io='u1';ed.side();ed.prev(true)}",XS); p.wait_for_function('ed.v3&&ed.v3.v&&ed.v3.v.up',timeout=60000); p.evaluate("ed.v3.v.goTab('info')"); p.wait_for_timeout(800); r=p.evaluate("[window.pwn,ed.v3.v.ic.textContent,ed.sd.textContent]"); ok('카드 이름의 코드는 글자로만 보임',r[0] is None and r[1].count(XS)>=3 and XS in r[2],r)
    b.close(); W=[e for e in ERR if 'parallel' not in e and '정보 탭' not in e]; ERR.clear()
    b,p=page(pw,390,780,True); p.set_default_timeout(40000); p.evaluate("c=>{ed.setConfig(c)}",made); B(p,'집 고치기'); p.wait_for_timeout(600); T(p,'정보'); p.wait_for_timeout(300); r=p.evaluate("[ed.sd.scrollWidth,ed.sd.clientWidth,ed.tE.scrollWidth,ed.tE.clientWidth]"); ok('폰에서 옆 칸과 탭 줄이 넘치지 않음',r[0]<=r[1] and r[2]<=r[3] and r[1]>300,r); p.screenshot(path='/tmp/n3.png'); b.close()
E_=W+[e for e in ERR if 'parallel' not in e]; ok('콘솔 오류 없음',not E_,E_[:4])
print('실패',bad); sys.exit(bool(bad))
