"""이름에 태그를 넣은 집에서 편집 화면과 카드를 다 눌러 보며, 이름이 태그로 화면에 들어가는 자리가 한 곳도 없는지 (innerHTML을 지켜봄)"""
from et import *
XS='"><img src=x onerror=pw(1)><svg onload=pw(2)>'
bad_=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad_.append(n)
with sync_playwright() as pw:
    bad={'type':'custom:home-dashboard-3d','rooms':[{'id':'a'+XS,'name':XS,'icon':XS,'color':XS,'rects':[[0,0,5,5]]}],'walls':[],'windows':[[1,5,2,5.2,.9,[.5]]],'devices':[{'e':e,'r':'a'+XS,'n':XS,'p':[2,2]} for e in ['light.living','light.stand','climate.living','climate.ac','fan.ceil','vacuum.rob','media_player.tv','switch.fridge']],'furniture':[{'k':'glb','url':'/local/'+XS+'.glb','nm':XS,'x':2,'z':2},{'k':'sofa','nm':XS,'c':XS,'x':1,'z':1}],'weather':'weather.home','info':{'people':[{'n':XS,'e':'sensor.hum'}],'sys':[{'id':'q','t':XS,'i':XS,'r':[{'n':XS,'e':'sensor.hum'}]}]}}
    b,p=page(pw); p.on('dialog',lambda d:d.accept())
    # 지켜보기: 편집 화면을 열기 전에 걸어야 편집 화면도 봄
    p.evaluate("()=>{window.HIT=[];window.SAW=0;window.pw=(n)=>{window.pwn=n};const d=Object.getOwnPropertyDescriptor(Element.prototype,'innerHTML');const rec=(v,w)=>{if(v.includes('onerror=pw'))SAW++;if(/<img src=x|<svg onload=pw/.test(v)){const s=new Error().stack.split('\\n').slice(3,6).map(x=>x.trim().replace(/http.*?dashboard-3d/,'')).join(' < ');const j=v.search(/<img src=x|<svg onload=pw/);HIT.push(w+' '+s+' :: '+v.slice(Math.max(0,j-110),j+10))}};Object.defineProperty(Element.prototype,'innerHTML',{...d,set(v){rec(String(v),'in');d.set.call(this,v)}});const ia=Element.prototype.insertAdjacentHTML;Element.prototype.insertAdjacentHTML=function(a,v){rec(String(v),'adj');return ia.call(this,a,v)}}")
    p.evaluate("(x)=>{const d=document.createElement('div');d.innerHTML=x}",XS); p.wait_for_timeout(300); r=p.evaluate("(()=>{const r=[HIT.length,window.pwn];HIT.length=0;SAW=0;delete window.pwn;return r})()"); ok('지켜보기가 듣는지: 일부러 넣은 코드는 잡힘',r[0]==1 and r[1] in(1,2),r)
    p.evaluate("([c,x])=>{for(const s of Object.values(H.states)){s.attributes.friendly_name=x;s.attributes.source=x;s.attributes.media_title=x;s.attributes.fan_mode=x;s.attributes.fan_modes=[x,'b'];s.attributes.preset_modes=[x];s.attributes.unit_of_measurement&&(s.attributes.unit_of_measurement=x)};H.states['sensor.hum'].state=x;H.states['vacuum.rob'].state=x;H.areas.a1.name=x;ed.hass=H;ed.setConfig(c)}",[bad,XS])
    B(p,'집 고치기'); p.wait_for_timeout(800)
    for t in ['방','문·창문','기기','가구','정보']: T(p,t); p.wait_for_timeout(200)
    for t,n in (('room',1),('dev',8),('fur',2),('win',1)):
        for i in range(n):
            p.evaluate("t=>{ed.tab={room:'room',dev:'dev',fur:'fur',win:'open'}[t]}",t)
            for v in ('','ob','el'): p.evaluate("([t,i,v])=>{ed.vw=v;try{ed.pick({t,i,n:0})}catch(e){console.error(t+i+e)}}",[t,i,v]); p.wait_for_timeout(40)
    r=p.evaluate('[SAW,HIT,window.pwn]'); ok('편집 화면: 이름이 태그로 들어간 곳 없음',r[0]>0 and not r[1] and r[2] is None,r); p.evaluate("HIT.length=SAW=0;ed.shut()")
    p.evaluate("async c=>{const e=document.createElement('home-dashboard-3d');e.setConfig(c);e.hass=H;document.body.innerHTML='<div id=q style=\"width:1200px;height:760px\"></div>';q.append(e);window.cd=e}",bad); p.wait_for_function('cd.v&&cd.v.up',timeout=60000); p.wait_for_timeout(500)
    n=p.evaluate("""async()=>{const F=(r,o=[])=>{r.querySelectorAll('*').forEach(e=>{o.push(e);e.shadowRoot&&F(e.shadowRoot,o)});return o};let k=0;for(let R=0;R<4;R++)for(const e of F(cd).filter(e=>/BUTTON/.test(e.tagName)||e.getAttribute('role')=='button')){try{e.click();k++;await new Promise(r=>setTimeout(r,15))}catch{}}for(const d of cd.v.devs){cd.v.more(d.e,d);await new Promise(r=>setTimeout(r,60));cd.v.popEnd()}return k}"""); p.wait_for_timeout(1000)
    r=p.evaluate('[SAW,[...new Set(HIT)].sort(),window.pwn]'); ok('카드: 단추와 기기 창을 다 열어도 이름이 태그로 들어간 곳 없음',n>40 and r[0]>0 and not r[1] and r[2] is None,(n,r)); p.screenshot(path='/tmp/x1.png'); b.close()
E_=[e for e in dict.fromkeys(ERR) if 'parallel' not in e and not e.startswith('home3d 설정') and '3D 파일' not in e and 'Unknown color' not in e]; ok('걸러냈다는 안내 말고는 콘솔 오류 없음',not E_,E_[:4])
print('실패',bad_); sys.exit(bool(bad_))
