from et import *
EX=open(ROOT+'example.yaml').read()
XS='"><img src=x onerror=window.pwn=1><svg onload=window.pwn=2>'
with sync_playwright() as pw:
    b,p=page(pw); p.on('dialog',lambda d:d.accept())
    p.get_by_text('다른 방법으로 시작하기').click(); p.get_by_text('AI로 만들기').click(); st=lambda:p.evaluate("[...ed.shadowRoot.querySelectorAll('details [role=status]')].pop().textContent")
    with p.expect_download() as d: B(p,'자료 받기')
    t=open(d.value.path()).read(); print('자료',d.value.suggested_filename,len(t),'기기줄','light.living | 거실 메인등 | 거실' in t,'사진안내','사진 읽는 법' in t,'지금설정','# 지금 설정' in t)
    B(p,'자료 복사'); p.wait_for_timeout(500); print('복사',st())
    ta=p.get_by_label('AI가 준 설정')
    def tr(n,s):
        k=p.evaluate('out.length'); (p.get_by_text('다른 방법으로 시작하기').click() if p.get_by_text('다른 방법으로 시작하기').count() and not p.get_by_text('AI로 만들기').is_visible() else None); p.get_by_text('AI로 만들기').click() if not p.get_by_label('AI가 준 설정').is_visible() else None
        p.get_by_label('AI가 준 설정').fill(s); B(p,'붙여 넣은 설정 확인하고 적용'); p.wait_for_timeout(500); print(n,'| 적용' if p.evaluate('out.length')>k else '| 막음','|',st()[:230])
    tr('빈칸',''); tr('글만','안녕하세요 설정입니다'); tr('탭 들여쓰기','rooms:\n\t- id: a'); tr('대시보드 전체','views: []'); tr('방 없음','type: custom:home-dashboard-3d'); tr('숫자','42'); tr('null 항목','rooms: [null]\nfurniture: [null]\ndevices: [null]')
    tr('다른 방','rooms: [{id: a, name: A, rects: [[0,0,3,3]]}]\ndevices: [{e: light.x, r: zz}]'); tr('문자 숫자','rooms: [{id: a, name: A, rects: [["0",0,3,3]]}]')
    tr('예시 YAML','설명입니다.\n```yaml\n'+EX+'\n```\n끝'); 
    tr('JSON','```json\n{"rooms":[{"id":1,"name":"A","rects":[[0,0,3,3]]}],"devices":[{"e":"light.living","r":"1","p":[1,1]}]}\n```')
    tr('이상한 부속','rooms: [{id: a, name: A, rects: [[0,0,3,3]]}]\nplan: x\nheight: abc\nweather: [1]\ninfo: {sys: 3, tab: x, people: [1], air: {a: 2}}\nfurniture: [{k: 5, x: 1, z: 1},{k: sofa, x: 1, z: 1, sc: 3, tn: 4, room: a}]')
    B(p,'집 고치기'); p.wait_for_timeout(800); B(p,'3D로 보기'); p.wait_for_timeout(5000); print('이상한 부속 3D 뒤',ERR[-3:]); ERR.clear(); b.close()
    # 악성 이름
    bad={'type':'custom:home-dashboard-3d','rooms':[{'id':'a'+XS,'name':XS,'icon':XS,'color':XS,'rects':[[0,0,5,5]]}],'walls':[],'windows':[[1,5,2,5.2,.9,[.5]]],'devices':[{'e':e,'r':'a'+XS,'n':XS,'p':[2,2]} for e in ['light.living','light.stand','climate.living','climate.ac','fan.ceil','vacuum.rob','media_player.tv','switch.fridge']],'furniture':[{'k':'glb','url':'/local/'+XS+'.glb','nm':XS,'x':2,'z':2},{'k':XS,'x':1,'z':1}],'weather':'weather.home','info':{'home':[{'n':XS,'e':'sensor.hum'}],'net':[{'n':XS,'e':'sensor.hum'}]}}
    b,p=page(pw); p.on('dialog',lambda d:d.accept())
    p.evaluate("([c,x])=>{for(const s of Object.values(H.states)){s.attributes.friendly_name=x;s.attributes.source=x;s.attributes.media_title=x;s.attributes.fan_mode=x;s.attributes.fan_modes=[x,'b'];s.attributes.preset_modes=[x];s.attributes.unit_of_measurement&&(s.attributes.unit_of_measurement=x)};H.states['sensor.hum'].state=x;H.states['vacuum.rob'].state=x;H.areas.a1.name=x;ed.hass=H;ed.setConfig(c)}",[bad,XS])
    B(p,'집 고치기'); p.wait_for_timeout(800)
    for t in ['도면','방','문·창문','기기','가구']: T(p,t); p.wait_for_timeout(200)
    for t,n in (('room',1),('dev',8),('fur',2),('win',1)):
        for i in range(n): p.evaluate("([t,i])=>{try{ed.pick({t,i,n:0})}catch(e){console.error(t+i+e)}}",[t,i]); p.wait_for_timeout(60)
    print('편집기 pwn',p.evaluate('window.pwn')); p.evaluate("ed.shut()")
    p.evaluate("async c=>{const e=document.createElement('home-dashboard-3d');e.setConfig(c);e.hass=H;document.body.innerHTML='<div id=q style=\"width:1200px;height:760px\"></div>';q.append(e);window.cd=e}",bad); p.wait_for_timeout(7000)
    n=p.evaluate("""async()=>{const F=(r,o=[])=>{r.querySelectorAll('*').forEach(e=>{o.push(e);e.shadowRoot&&F(e.shadowRoot,o)});return o};let k=0;for(let R=0;R<4;R++)for(const e of F(cd.shadowRoot||cd).filter(e=>/BUTTON/.test(e.tagName)||e.getAttribute('role')=='button')){try{e.click();k++;await new Promise(r=>setTimeout(r,15))}catch{}}return [k,window.pwn]}"""); p.wait_for_timeout(1500); print('카드 누른 수, pwn',n,p.evaluate('window.pwn')); p.screenshot(path='/tmp/x1.png'); print('ERR',list(dict.fromkeys(ERR))[:12]); b.close()
