from et import *
EX=open(ROOT+'example.yaml').read()
XS='"><img src=x onerror=pw(1)><svg onload=pw(2)>'
with sync_playwright() as pw:
    # 악성 이름
    bad={'type':'custom:home-dashboard-3d','rooms':[{'id':'a'+XS,'name':XS,'icon':XS,'color':XS,'rects':[[0,0,5,5]]}],'walls':[],'windows':[[1,5,2,5.2,.9,[.5]]],'devices':[{'e':e,'r':'a'+XS,'n':XS,'p':[2,2]} for e in ['light.living','light.stand','climate.living','climate.ac','fan.ceil','vacuum.rob','media_player.tv','switch.fridge']],'furniture':[{'k':'glb','url':'/local/'+XS+'.glb','nm':XS,'x':2,'z':2},{'k':XS,'x':1,'z':1}],'weather':'weather.home','info':{'home':[{'n':XS,'e':'sensor.hum'}],'net':[{'n':XS,'e':'sensor.hum'}]}}
    b,p=page(pw); p.on('dialog',lambda d:d.accept())
    p.evaluate("([c,x])=>{for(const s of Object.values(H.states)){s.attributes.friendly_name=x;s.attributes.source=x;s.attributes.media_title=x;s.attributes.fan_mode=x;s.attributes.fan_modes=[x,'b'];s.attributes.preset_modes=[x];s.attributes.unit_of_measurement&&(s.attributes.unit_of_measurement=x)};H.states['sensor.hum'].state=x;H.states['vacuum.rob'].state=x;H.areas.a1.name=x;ed.hass=H;ed.setConfig(c)}",[bad,XS])
    B(p,'집 고치기'); p.wait_for_timeout(800)
    for t in ['도면','방','문·창문','기기','가구']: T(p,t); p.wait_for_timeout(200)
    for t,n in (('room',1),('dev',8),('fur',2),('win',1)):
        for i in range(n): p.evaluate("([t,i])=>{try{ed.pick({t,i,n:0})}catch(e){console.error(t+i+e)}}",[t,i]); p.wait_for_timeout(60)
    print('편집기 pwn',p.evaluate('window.pwn')); p.evaluate("ed.shut()")
    p.evaluate("()=>{window.HIT=[];const d=Object.getOwnPropertyDescriptor(Element.prototype,'innerHTML');const rec=(el,v,w)=>{if(/<img src=x|<svg onload=pw/.test(v)){const s=new Error().stack.split('\\n').slice(3,6).map(x=>x.trim().replace(/http.*?dashboard-3d/,'')).join(' < ');const j=v.search(/<img src=x|<svg onload=pw/);HIT.push(w+' '+s+' :: '+v.slice(Math.max(0,j-110),j+10))}};Object.defineProperty(Element.prototype,'innerHTML',{...d,set(v){rec(this,String(v),'in');d.set.call(this,v)}});const ia=Element.prototype.insertAdjacentHTML;Element.prototype.insertAdjacentHTML=function(a,v){rec(this,String(v),'adj');return ia.call(this,a,v)};window.pw=(n)=>{window.pwn=n}}")
    p.evaluate("async c=>{const e=document.createElement('home-dashboard-3d');e.setConfig(c);e.hass=H;document.body.innerHTML='<div id=q style=\"width:1200px;height:760px\"></div>';q.append(e);window.cd=e}",bad); p.wait_for_timeout(7000)
    n=p.evaluate("""async()=>{const F=(r,o=[])=>{r.querySelectorAll('*').forEach(e=>{o.push(e);e.shadowRoot&&F(e.shadowRoot,o)});return o};let k=0;for(let R=0;R<4;R++)for(const e of F(cd.shadowRoot||cd).filter(e=>/BUTTON/.test(e.tagName)||e.getAttribute('role')=='button')){try{e.click();k++;await new Promise(r=>setTimeout(r,15))}catch{}}return [k,window.pwn]}"""); p.wait_for_timeout(1500); print('카드 누른 수, pwn',n,p.evaluate('window.pwn')); p.screenshot(path='/tmp/x1.png'); print('\n'.join(sorted(set(p.evaluate('HIT'))))); print('ERR',list(dict.fromkeys(ERR))[:12]); b.close()
