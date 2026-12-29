"""시작 각도: 설정한 각도로 열리고, 돌려 본 뒤 다른 화면에 갔다 오면 시작 각도로 돌아옴"""
from et import *
import json,sys
c=json.load(open('/tmp/auto.json')); c=c[0] if isinstance(c,list) else c
bad=0
def ok(n,v,x=''):
    global bad
    if not v: bad+=1; print('실패',n,str(x)[:300])
    else: print('통과',n)
with sync_playwright() as pw:
    b,p=page(pw,1100,700)
    p.evaluate("c=>{const v=document.createElement('home-dashboard-3d');document.body.innerHTML='';v.style.cssText='display:block;width:100vw;height:100vh';window.card=v;v.setConfig(c);v.hass=H;document.body.append(v)}",{**c,'type':'custom:home-dashboard-3d','view':[-40,50]}); p.wait_for_function('card.v?.up',timeout=120000); p.wait_for_timeout(900)
    G=lambda:p.evaluate('[card.v.view.th,card.v.view.ph].map(q=>Math.round(q*57.29578))')
    ok('설정한 각도로 열림',G()==[-40,50],G())
    p.mouse.move(400,450); p.mouse.down(); p.mouse.move(520,430,steps=6); p.mouse.up(); p.wait_for_timeout(900); g=G(); ok('돌아감',g!=[-40,50],g)
    p.evaluate("()=>{window.K=card;card.remove()}"); p.wait_for_timeout(1100); p.evaluate("()=>document.body.append(K)"); p.wait_for_timeout(900); ok('갔다 오면 시작 각도',G()==[-40,50],G())
    b.close()
print('실패한 것',bad,'개'); sys.exit(bool(bad))
