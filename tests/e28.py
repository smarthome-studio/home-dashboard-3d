"""배치: 스크롤바가 자리를 차지하는 컴퓨터 화면에서, 카드들의 양끝이 맞고 둥근 틀 밖으로 아무것도 나가지 않음. 상태는 HA의 번역을 씀"""
from et import *
import json,sys
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else x); c or bad.append(n)
CHK="""()=>{const r=card.v.shadowRoot,P=r.querySelector('.pn').getBoundingClientRect(),O=[],vis=e=>e.offsetParent&&e.getBoundingClientRect().height>2;
const X=[...r.querySelectorAll('.pn>.wxc,.bd>*')].filter(vis).filter(e=>!/^(H3|I)$/.test(e.tagName)).map(e=>[e.className||e.tagName,e.getBoundingClientRect()]).filter(([,b])=>b.width>P.width*.6);
const R=X.map(([,b])=>b.right),L=X.map(([,b])=>b.left);if(R.length&&Math.max(...R)-Math.min(...R)>1.5)O.push('오른쪽 끝 다름 '+X.map(([n,b])=>n+':'+b.right.toFixed(0)));if(L.length&&Math.max(...L)-Math.min(...L)>1.5)O.push('왼쪽 끝 다름 '+X.map(([n,b])=>n+':'+b.left.toFixed(0)));
const rr=parseFloat(getComputedStyle(r.querySelector('.pn')).borderBottomLeftRadius);if(rr>4)for(const [x,y] of [[P.left+3,P.bottom-3],[P.right-3,P.bottom-3]]){const e=r.elementFromPoint(x,y);if(e&&r.querySelector('.bd').contains(e))O.push('둥근 모서리 밖 '+(e.className||e.tagName))}
for(const e of r.querySelectorAll('.bd *')){const b=e.getBoundingClientRect();if(vis(e)&&b.width&&(b.right>P.right+1||b.left<P.left-1)&&!e.closest('.hs,svg,.cmg,.wxd')){O.push('옆으로 넘침 '+(e.className||e.tagName));break}}const w=document.createTreeWalker(r,4);for(let n;(n=w.nextNode());)if(!/STYLE|SCRIPT/.test(n.parentNode.tagName)&&/<\\/[a-z]|class="|<ha-icon/.test(n.data)){O.push('태그가 글자로 보임 '+n.data.slice(0,60));break}return O}"""
with sync_playwright() as pw:
    for W,H in ((1280,690),(1000,600),(420,820)):
        b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'],ignore_default_args=['--hide-scrollbars']); p=b.new_page(viewport={'width':W,'height':H}); watch(p,False); p.on('pageerror',lambda e:ERR.append('PAGE '+str(e)[:300])); p.goto(f'http://127.0.0.1:{PORT}/'); p.wait_for_function('window.up',timeout=20000)
        for n in ('auto','cfg'):
            c=json.load(open(FX+f'{n}.json')); c=c[0] if isinstance(c,list) else c
            p.evaluate("(c)=>{H.formatEntityState=s=>'HA:'+s.state;for(const e in H.states)if(/^(light|binary_sensor)/.test(e))H.states[e].state='on';{const F=c.devices.filter(d=>/^(fan|media_player|climate)/.test(d.e)&&d.p);for(const d of F.slice(0,2))H.states[d.e]={entity_id:d.e,attributes:{},...H.states[d.e],state:'unavailable'}}document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText=`display:block;width:100vw;height:100vh`;window.card=v;v.setConfig(c);v.hass=H;document.body.append(v)}",{**c,'type':'custom:home-dashboard-3d'}); p.wait_for_function('card.v?.up',timeout=120000); settle(p,700); O=[]
            for k in p.evaluate("card.v.segB.map(b=>b.k)"):
                p.evaluate("k=>card.v.segB.find(b=>b.k===k).click()",k); settle(p,350); O+=[k+' '+x for x in p.evaluate(CHK)]
                for s in p.evaluate("(card.v.sgB||[]).map(b=>b.k)"): p.evaluate("s=>card.v.sgB.find(b=>b.k===s)?.click()",s); settle(p,250); O+=[f'{k}/{s} {x}' for x in p.evaluate(CHK)]
            p.evaluate("card.v.segB[0].click()")
            for r in c['rooms']: p.evaluate("r=>card.v.pick(r)",r['id']); settle(p,200); O+=[str(r['id'])+' '+x for x in p.evaluate(CHK)]
            sb=p.evaluate("card.v.bd.offsetWidth-card.v.bd.clientWidth"); ok(f'{W}x{H} {n}: 끝이 맞고 틀 안에 있음 (스크롤바 {sb})',not O and (sb>0 or os.environ.get('ENGINE')=='webkit'),O[:5])
        if W==1280:
            r=p.evaluate("()=>{const v=card.v,f=s=>v.trS({state:s,attributes:{}});return [f('off'),f('drying'),v.btN('sensor.x')]}"); ok('우리 말이 없으면 HA 번역',r[:2]==['꺼짐','HA:drying'],r)
            r=p.evaluate("()=>{const v=card.v,h=v.h;v.h={...h,states:{...h.states,'sensor.b':{entity_id:'sensor.b',state:'1',attributes:{friendly_name:'0xa4c1381234567890 Battery'}}},entities:{'sensor.b':{device_id:'d'}},devices:{d:{model:'3구 스위치'}}};const n=v.btN('sensor.b');v.h=h;return n}"); ok('Zigbee 주소 대신 모델',r=='이름 없는 기기 (3구 스위치)',r)
        b.close()
ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:2]); print('실패',bad); sys.exit(bool(bad))
