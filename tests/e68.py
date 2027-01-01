"""화면 상태마다(알림 띠, 하나씩 확인, 되돌려보기, 창, 끊김, 느린 기기, 아이콘 숨김, 테마, 계절) 보이는 단추가 모두 실제로 눌리는 자리에 있는지, 화면 밖으로 나가거나 글자가 잘린 단추가 없는지.
한 상태의 모양(CSS)이 다른 것을 덮거나 못 누르게 만드는 사고를 종류째로 잡음"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:900]); c or bad.append(n)
import importlib.util
src=open(ROOT+'tests/e65.py').read(); ns={}; exec(src[:src.index('TABS=')],ns); C=ns['C']; S=ns['S']; MK=ns['MK']
HIT="""()=>{const S=card.v.S,R=S.getRootNode(),B=S.getBoundingClientRect(),O=[],pop=S.querySelector('.pp');for(const b of S.querySelectorAll('button,input,[role=slider],[role=button]')){if(b.disabled||(pop&&!pop.contains(b)))continue;const g=getComputedStyle(b);if(g.visibility==='hidden'||+g.opacity===0)continue;let r=b.getBoundingClientRect();if(r.width<2||r.height<2)continue;
 /* 넘겨 보는 목록 안에서 지금 보이는 부분만 */let x0=Math.max(r.left,B.left),y0=Math.max(r.top,B.top),x1=Math.min(r.right,B.right),y1=Math.min(r.bottom,B.bottom);for(let p=b.parentElement;p&&p!==S;p=p.parentElement){const q=getComputedStyle(p);if(/auto|scroll|hidden|clip/.test(q.overflow+q.overflowX+q.overflowY)){const t=p.getBoundingClientRect();x0=Math.max(x0,t.left);y0=Math.max(y0,t.top);x1=Math.min(x1,t.right);y1=Math.min(y1,t.bottom)}}
 if(x1-x0<r.width*.6||y1-y0<r.height*.6)continue;const e=R.elementFromPoint((x0+x1)/2,(y0+y1)/2);if(e===b||b.contains(e)||e?.contains?.(b)&&e.closest('button')===b)continue;
 /* 3D 위의 아이콘끼리 겹치거나 목록 카드 뒤에 있는 것은 정상 */if(b.closest('.ov')&&e&&(e.closest('.ov')||e.closest('.pn,.nav,.seg,.bn,.na,.lk,.hd')))continue;
 O.push([(b.getAttribute('aria-label')||b.textContent||b.className).trim().slice(0,24),(e?.className?.baseVal??e?.className)||e?.tagName||'없음'])}return O}"""
ST={'보통':"1",'알림 띠':"SET({'binary_sensor.leak':{s:'on'},'binary_sensor.door':{s:'on'}})",'하나씩 확인':"card.v.ckStart()",'창':"card.v.more('climate.a')",'도어락 창':"card.v.more('lock.l')",'끊김':"(H={...H,connected:false},card.hass=H)",'느린 기기':"card.v.S.classList.add('slow')",'아이콘 숨김':"card.v.S.querySelector('.lk')?.click()",'밝은 테마':"card.v.setTheme({preset:'light'})",'방을 고름':"card.v.pick('a')"}
with sync_playwright() as pw:
    for nm,W,Hh,T in (('폰',393,852,True),('눕힌 폰',844,390,True),('태블릿',1024,768,True),('세로 태블릿',820,1180,True),('PC',1400,850,False)):
        b,p=page(pw,W,Hh,T,draw=False); p.set_default_timeout(60000); F=[]; n=0
        for st,js in ST.items():
            c=json.loads(json.dumps(C)); c['info']['alert']['doors'][0]['min']=5; c['tap']={}; c.pop('tap'); c['info']['leave']=True
            p.evaluate(MK,[c,S]); p.wait_for_function("()=>card.v?.up"); settle(p,1200); p.evaluate("(j)=>{(0,eval)(j)}",js); settle(p,900)
            for k in (p.evaluate("()=>card.v.segB.map(b=>b.k)") if st not in('창','도어락 창','하나씩 확인') else [None]):
                if k is not None: p.evaluate("k=>card.v.segB.find(b=>b.k===k).click()",k); settle(p,350)
                q=p.evaluate(HIT); n+=1
                if q: F.append((st,k,q[:4]))
            if st=='알림 띠': on=p.evaluate("()=>card.v.S.classList.contains('hb')"); on or F.append(('알림 띠가 안 뜸',p.evaluate("()=>JSON.stringify((card.v.alL||[]).map(x=>[x.id,x.b]))")))
        ok(f'{nm}: {n}화면에서 보이는 단추가 모두 눌리는 자리에 있음',not F,F[:8]); ok(f'{nm}: 화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); ERR.clear(); b.close()
print('실패',bad); sys.exit(bool(bad))
