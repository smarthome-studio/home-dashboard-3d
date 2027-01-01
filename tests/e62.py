"""길게 누르는 동안 손가락 위에 뜨는 말풍선: 손가락에 가려지지 않는 자리에서 차오르고, 끝까지 누르면 무엇이 되는지 적혀 있고, 떼거나 밀면 사라지며 아무 일도 없고, 짧게 누르면 뜨지 않음"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:600]); c or bad.append(n)
C={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]},{'id':'b','name':'침실','rects':[[5,0,9,4]]}],'devices':[{'e':'light.keep','r':'a','n':'어항등','p':[1,1],'confirm':True},{'e':'light.one','r':'a','n':'등','p':[3,1]},{'e':'fan.a','r':'b','n':'선풍기','p':[7,2]},{'e':'cover.a','r':'b','n':'커튼','p':[8,1]},{'e':'lock.a','r':'a','n':'도어락','p':[1,3]}]}
with sync_playwright() as pw:
    for W,Hh in ((393,852),(1180,760)):
        b,p=page(pw,W,Hh,True,draw=False); p.set_default_timeout(30000)
        p.evaluate("""(c)=>{const T='2026-12-28T10:00:00Z',s=(e,v,a={})=>({entity_id:e,state:v,attributes:{friendly_name:e,...a},last_changed:T,last_updated:T});H.states={...H.states,'light.keep':s('light.keep','on',{supported_color_modes:['onoff']}),'light.one':s('light.one','on',{supported_color_modes:['onoff']}),'fan.a':s('fan.a','off',{supported_features:49}),'cover.a':s('cover.a','closed',{supported_features:3}),'lock.a':s('lock.a','locked',{supported_features:0})};document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass={...H};document.body.append(v);window.card=v;
          window.N=()=>calls.filter(c=>!/forecast|system_log/.test(JSON.stringify(c))).length;window.HB=()=>{const S=card.v.S,n=S.querySelectorAll('.hbl'),q=n[0]?.getBoundingClientRect();return q?{수:n.length,글:n[0].textContent,찬:+n[0].style.getPropertyValue('--h'),끝:n[0].classList.contains('ok'),q:[q.left,q.top,q.right,q.bottom],S:[0,0,S.clientWidth,S.clientHeight]}:null}}""",C)
        p.wait_for_function("card.v?.up",timeout=60000); cd=p.context.new_cdp_session(p); ev=lambda k,P=(): cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':a,'y':q} for a,q in P]})
        def at(name): p.evaluate("()=>{card.v.popEnd?.(true);if(card.v.sel)card.v.pick(null);card.v.setLv?.(2)}"); settle(p,420); return p.evaluate("(n)=>{const t=[...card.v.bd.querySelectorAll('.tp')].find(e=>e.textContent.includes(n));t.scrollIntoView({block:'center'});const r=(t.querySelector('i')||t).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",name)
        def far(h,x,y): l,t,r,bt=h['q']; return (bt<=y-30 or t>=y+30 or r<=x-30 or l>=x+30) and l>=0 and t>=0 and r<=h['S'][2] and bt<=h['S'][3]
        p.evaluate("()=>card.v.segB.find(b=>b.k==='조명').click()"); settle(p,300)
        # 길게 눌러 끄기
        x,y=at('어항등'); n0=p.evaluate('N()'); ev('touchStart',[(x,y)]); p.wait_for_function("()=>HB()"); h=p.evaluate('HB()'); p.wait_for_function("(k)=>HB()?.찬>k",arg=h['찬']); ok(f'{W}: 누르는 동안 손가락에 가려지지 않는 자리에 떠서 차오름',h['수']==1 and h['글']=='끄기' and far(h,x,y),(h,x,y))
        p.wait_for_function("()=>HB()?.끝"); ok(f'{W}: 끝까지 누르면 체크 표시, 명령은 한 번',p.evaluate('N()')==n0+1,p.evaluate('N()')-n0); ev('touchEnd'); p.wait_for_function("()=>!HB()"); p.evaluate("()=>{card.v.hass={...H};card.hass={...H}}")
        # 도중에 떼기, 밀기
        for nm in ('떼면','밀면'):
            x,y=at('어항등'); n0=p.evaluate('N()'); ev('touchStart',[(x,y)]); p.wait_for_function("()=>HB()")
            if nm=='밀면': ev('touchMove',[(x+14,y)])
            else: ev('touchCancel')
            p.wait_for_function("()=>!HB()"); 
            if nm=='밀면': ev('touchEnd')
            settle(p,1400); ok(f'{W}: 도중에 {nm} 사라지고 아무 일도 없음',p.evaluate('N()')==n0 and not p.evaluate('!!card.v.pop'),p.evaluate('N()')-n0)
        # 보통 길게 누르기(창 열기)와 짧게 누르기
        x,y=at('등'); x,y=p.evaluate("()=>{const t=[...card.v.bd.querySelectorAll('.tp')].find(e=>!e.textContent.includes('어항등')&&/등/.test(e.textContent));const r=(t.querySelector('i')||t).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")
        p.evaluate("()=>{window.M=new Set();new MutationObserver(l=>l.forEach(m=>m.addedNodes.forEach(n=>n.classList?.contains('hbl')&&M.add(n.textContent)))).observe(card.v.S,{childList:true})}")
        ev('touchStart',[(x,y)]); p.wait_for_function("()=>card.v.pop"); ev('touchEnd'); settle(p,300); ok(f'{W}: 창을 여는 길게 누르기에도 뜸',p.evaluate('[...M]')==['창 열기'],p.evaluate('[...M]')); ok(f'{W}: 창이 뜬 뒤 말풍선이 남지 않음',p.evaluate("()=>new Promise(r=>setTimeout(()=>r(!HB()),600))"))
        x,y=at('어항등'); p.evaluate('M.clear()'); t=touch(p,x,y,ms=60); ok(f'{W}: 짧게 누르면 뜨지 않음',t['wall']>130 or not p.evaluate('M.size'),(t,p.evaluate('[...M]')))
        # 창 안의 길게 눌러야 하는 단추
        p.evaluate("()=>card.v.more('lock.a')"); settle(p,400); x,y=p.evaluate("()=>{const r=[...card.v.S.querySelectorAll('.pp button')].find(b=>/길게 눌러 열기/.test(b.textContent)).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}"); n0=p.evaluate('N()'); ev('touchStart',[(x,y)]); p.wait_for_function("()=>HB()"); h=p.evaluate('HB()'); ok(f'{W}: 창 안의 단추에도 창 위로 뜸',h['글']=='열기' and far(h,x,y) and p.evaluate("([x,y])=>{const h=card.v.S.querySelector('.hbl');h.style.pointerEvents='auto';const e=card.v.S.getRootNode().elementFromPoint(x,y);h.style.pointerEvents='';return h.contains(e)}",[(h['q'][0]+h['q'][2])/2,(h['q'][1]+h['q'][3])/2]),h); ev('touchCancel'); settle(p,1400); ok(f'{W}: 도중에 떼면 문이 열리지 않음',p.evaluate('N()')==n0)
        ok(f'{W}: 화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
