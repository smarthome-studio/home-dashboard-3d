"""AI로 만들기: 자료 받기·복사, 붙여 넣은 답 검사(틀린 것은 지금 집을 바꾸지 않음), 이름에 든 코드가 편집 화면과 카드에서 실행되지 않음"""
from et import *
EX=open(ROOT+'example.yaml').read()
XS='"><img src=x onerror=window.pwn=1><svg onload=window.pwn=2>'
bad_=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad_.append(n)
with sync_playwright() as pw:
    b,p=page(pw); p.set_default_timeout(9000); p.on('dialog',lambda d:d.accept()); p.context.grant_permissions(['clipboard-read','clipboard-write'])
    p.get_by_text('다른 방법으로 시작하기').click(); p.get_by_text('AI로 만들기').click(); st=lambda:p.evaluate("[...ed.shadowRoot.querySelectorAll('details [role=status]')].pop().textContent")
    with p.expect_download() as d: B(p,'자료 받기')
    t=open(d.value.path()).read(); ok('자료 파일에 안내, 예시, 사진 읽는 법이 들어 있음',d.value.suggested_filename.endswith('.md') and all(q in t for q in ('사진 읽는 법','# 예시 집 설정',EX.strip()[:200])),(d.value.suggested_filename,len(t)))
    L=t.split('# 이 집의 기기 목록')[-1]; ok('기기 목록은 엔티티 | 이름 | 방, 카드가 못 쓰는 것은 뺌','light.living | 거실 메인등 | 거실' in L and 'sun.sun' not in L and all(e+' |' in L for e in ('light.bed','climate.ac','sensor.hum','weather.home')),L[-900:]); ok('빈 집이면 지금 설정은 없음','# 지금 설정' not in t)
    B(p,'자료 복사'); p.wait_for_timeout(500); r=p.evaluate('navigator.clipboard.readText()'); ok('복사한 자료도 받은 것과 같음','복사했습니다' in st() and r.strip()==t.strip(),(st(),len(r),len(t)))
    def tr(n,s,fine,*W):
        if not p.get_by_text('AI로 만들기').is_visible(): p.get_by_text('다른 방법으로 시작하기').click()
        if not p.get_by_label('AI가 준 설정').is_visible(): p.get_by_text('AI로 만들기').click()
        k,c0=p.evaluate('[out.length,JSON.stringify(ed.c)]'); p.get_by_label('AI가 준 설정').fill(s); B(p,'붙여 넣은 설정 확인하고 적용'); p.wait_for_timeout(500); k1,c1=p.evaluate('[out.length,JSON.stringify(ed.c)]'); m=st(); w=[q for q in W if q not in m]
        ok(f"붙여넣기 {n}: {'적용' if fine else '막고 지금 집은 그대로'}",(k1==k+1 and m.startswith('적용했습니다') if fine else k1==k and c1==c0 and m.startswith('적용하지 않았습니다')) and not w,(k1-k,m,w)); return json.loads(c1)
    tr('빈칸','',0); tr('글만','안녕하세요 설정입니다',0); tr('탭 들여쓰기','rooms:\n\t- id: a',0); tr('대시보드 전체','views: []',0,'대시보드 전체'); tr('방 없음','type: custom:home-dashboard-3d',0,'rooms','전체 설정'); tr('숫자','42',0); tr('null 항목','rooms: [null]\nfurniture: [null]\ndevices: [null]',0,'1번째 방','1번째 가구','1번째 기기')
    tr('다른 방','rooms: [{id: a, name: A, rects: [[0,0,3,3]]}]\ndevices: [{e: light.x, r: zz}]',0,'light.x','zz'); c=tr('문자 숫자','rooms: [{id: a, name: A, rects: [["0",0,3,3]]}]',1,'벽'); ok('글자로 적힌 숫자는 숫자로, 없는 벽은 세워짐',c['rooms'][0]['rects']==[[0,0,3,3]] and len(c['walls'])>=4,c)
    c=tr('예시 YAML','설명입니다.\n```yaml\n'+EX+'\n```\n끝',1,'HA에 없는 기기'); import yaml; e=yaml.safe_load(EX); ok('예시 집의 방, 창문, 가구, 기기가 그대로',all(len(c[k])==len(e[k]) for k in('rooms','windows','furniture','devices')) and [r['name'] for r in c['rooms']]==[r['name'] for r in e['rooms']],{k:(len(c[k]),len(e[k])) for k in('rooms','windows','furniture','devices')})
    c=tr('JSON','```json\n{"rooms":[{"id":1,"name":"A","rects":[[0,0,3,3]]}],"devices":[{"e":"light.living","r":"1","p":[1,1]}]}\n```',1); ok('숫자로 적힌 방 id도 기기와 이어지고, 이름은 HA에서',c['rooms'][0]['id']=='1' and [(v['e'],v['r'],v['n'],v['p']) for v in c['devices']]==[('light.living','1','거실 메인등',[1,1])],c)
    Y='rooms: [{id: a, name: A, rects: [[0,0,3,3]]}]\nplan: x\nheight: abc\nweather: [1]\ninfo: {sys: 3, tab: x, people: [1], air: {a: 2}}\nfurniture: [%s{k: sofa, x: 1, z: 1, sc: 3, tn: 4, room: a}]'
    tr('가구 종류가 숫자',Y%'{k: [5], x: 1, z: 1},',0,'1번째 가구'); c=tr('이상한 부속',Y%'',1,'height','weather'); f=c['furniture'][0]; ok('틀린 부속만 빠지고 가구는 남음',(f['k'],f['x'],f['z'])==('sofa',1,1) and not {'sc','tn'}&set(f) and 'height' not in c and not isinstance(c.get('weather'),list),c)
    B(p,'집 고치기'); p.wait_for_timeout(800); B(p,'3D로 보기'); p.wait_for_function('ed.v3&&ed.v3.v&&ed.v3.v.up',timeout=60000); E_=[e for e in ERR if 'parallel' not in e]; ok('이상한 부속을 걸러낸 집이 오류 없이 3D로 뜸',not E_,E_); ERR.clear(); b.close()
    # 악성 이름
    bad={'type':'custom:home-dashboard-3d','rooms':[{'id':'a'+XS,'name':XS,'icon':XS,'color':XS,'rects':[[0,0,5,5]]}],'walls':[],'windows':[[1,5,2,5.2,.9,[.5]]],'devices':[{'e':e,'r':'a'+XS,'n':XS,'p':[2,2]} for e in ['light.living','light.stand','climate.living','climate.ac','fan.ceil','vacuum.rob','media_player.tv','switch.fridge']],'furniture':[{'k':'glb','url':'/local/'+XS+'.glb','nm':XS,'x':2,'z':2},{'k':XS,'x':1,'z':1}],'weather':'weather.home','info':{'home':[{'n':XS,'e':'sensor.hum'}],'people':[{'n':XS,'e':'sensor.hum'}],'sys':[{'id':'q','t':XS,'r':[{'n':XS,'e':'sensor.hum'}]}]}}
    b,p=page(pw); p.set_default_timeout(9000); p.on('dialog',lambda d:d.accept())
    p.evaluate("([c,x])=>{for(const s of Object.values(H.states)){s.attributes.friendly_name=x;s.attributes.source=x;s.attributes.media_title=x;s.attributes.fan_mode=x;s.attributes.fan_modes=[x,'b'];s.attributes.preset_modes=[x];s.attributes.unit_of_measurement&&(s.attributes.unit_of_measurement=x)};H.states['sensor.hum'].state=x;H.states['vacuum.rob'].state=x;H.areas.a1.name=x;ed.hass=H;ed.setConfig(c)}",[bad,XS])
    B(p,'집 고치기'); p.wait_for_timeout(800)
    for t in ['방','문·창문','기기','가구']: T(p,t); p.wait_for_timeout(200)
    TX="r=>{let t='';const F=r=>r.querySelectorAll('*').forEach(e=>{for(const n of e.childNodes)if(n.nodeType==3)t+=n.data;if(e.tagName=='INPUT')t+=e.value;e.shadowRoot&&F(e.shadowRoot)});F(eval(r));return t}"; seen=0
    for t,n in (('room',1),('dev',8),('fur',2),('win',1)):
        for i in range(n): p.evaluate("([t,i])=>{try{ed.pick({t,i,n:0})}catch(e){console.error(t+i+e)}}",[t,i]); p.wait_for_timeout(60); seen+=XS in p.evaluate(TX,'ed.shadowRoot')
    ok('편집 화면: 이름의 코드가 글자로 보이고 실행되지 않음',seen>=9 and p.evaluate('window.pwn') is None,(seen,p.evaluate('window.pwn'))); p.evaluate("ed.shut()")
    p.evaluate("async c=>{const e=document.createElement('home-dashboard-3d');e.setConfig(c);e.hass=H;document.body.innerHTML='<div id=q style=\"width:1200px;height:760px\"></div>';q.append(e);window.cd=e}",bad); p.wait_for_function('cd.v&&cd.v.up',timeout=60000); p.wait_for_timeout(500); s0=p.evaluate(TX,'cd.v.S')
    n=p.evaluate("""async()=>{const F=(r,o=[])=>{r.querySelectorAll('*').forEach(e=>{o.push(e);e.shadowRoot&&F(e.shadowRoot,o)});return o};let k=0;for(let R=0;R<4;R++)for(const e of F(cd).filter(e=>/BUTTON/.test(e.tagName)||e.getAttribute('role')=='button')){try{e.click();k++;await new Promise(r=>setTimeout(r,15))}catch{}}return k}"""); p.wait_for_timeout(1000); ok('카드: 단추를 다 눌러도 이름의 코드가 글자로만 보임',n>40 and XS in s0 and p.evaluate('window.pwn') is None,(n,XS in s0,p.evaluate('window.pwn'))); p.screenshot(path='/tmp/x1.png'); b.close()
E_=[e for e in dict.fromkeys(ERR) if 'parallel' not in e and not e.startswith('home3d 설정') and '3D 파일' not in e]; ok('걸러냈다는 안내 말고는 콘솔 오류 없음',not E_,E_[:4])
print('실패',bad_); sys.exit(bool(bad_))
