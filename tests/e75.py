"""기괴한 입력: 기기 통합이 틀린 꼴의 속성을 보내도(글자로 온 숫자, 목록이 아닌 목록, 숫자인 이름) 카드와 편집 화면이 멈추지 않고, 이상한 말이 안 보이고, 저절로 명령이 나가지 않음.
기기 하나의 오류가 다른 기기로 번지지 않음. HA의 연결·저장소·시계·화면 크기가 이상해도 뜸. 문(src/gate.js)의 표는 gate.mjs가 봄"""
from et import *
s=open('e65.py').read(); exec(s[:s.index('\nwith sync_playwright()')]); C5,S5=C,S; s3=open('e63.py').read(); exec(s3[s3.index("T='2026"):s3.index('SIM=r')]); bad=[]
S={**S5,**D}; EX=[e for e in S if e not in S5]; C={**C5,'devices':C5['devices']+[{'e':e,'r':'a' if i%2 else 'b','n':e.split('.')[1],'p':[(.5 if i%2 else 5.5)+(i%6)*.6,.5+(i//6)*.8]} for i,e in enumerate(EX)]}
NASTY=['abc',{},'Infinity',[None],True,-1e9,123]; F=[]
WD=r'''()=>{const B=/undefined|\bNaN\b|\[object|Infinity|function ?\(/,L=[],w=document.createTreeWalker(card.v.S,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode())if(!/STYLE|SCRIPT/.test(n.parentNode.tagName)&&B.test(n.textContent))L.push(n.textContent.trim().slice(0,90));for(const e of card.v.S.querySelectorAll('*'))for(const a of e.attributes)if(/^(style|aria-label|title|d|x|y|width|height|transform|points|value)$/.test(a.name)&&B.test(a.value))L.push(a.name+'='+a.value.slice(0,90));return L}'''
quick=lambda p,ms=10: p.evaluate('(ms)=>new Promise(r=>__h3d.N.st(()=>__h3d.N.raf(()=>__h3d.N.raf(r)),ms))',ms)
with sync_playwright() as pw:
    b,p=page(pw,393,852,True,draw=False); p.set_default_timeout(60000); p.evaluate("()=>{window.BODY=[...document.body.childNodes]}")
    def fresh(): p.evaluate(MK,[C,S]); p.wait_for_function("()=>card.v?.up"); settle(p,500); p.evaluate("()=>{window.CALLS=[];H.callService=async(d,s,x)=>{CALLS.push([d,s,x]);return {}};H={...H};card.hass=H}")
    def go(k,js,a=None):
        try: p.evaluate(js,a)
        except Exception as x: F.append((k,'던짐',str(x).split('\n')[0][15:160]))
        quick(p); F.extend((k,'글',q) for q in p.evaluate(WD)); F.extend((k,'오류',e[:200]) for e in ERR if not e.startswith('home3d 기록 {code: x')); ERR.clear(); F.extend((k,'저절로 명령',q) for q in p.evaluate("()=>CALLS.splice(0).filter(c=>c[0]!=='system_log')"))
        if not p.evaluate("()=>!!card.v?.up"): F.append((k,'꺼짐')); fresh()
    fresh(); ERR.clear(); X="([e,a,v])=>{card.v.popEnd?.(true);SET({[e]:{a:{...BASE[e].attributes,[a]:v}}});if(card.v.devs.some(d=>d.e===e))card.v.more(e)}"
    N=0
    for e in [d['e'] for d in C['devices']]+['weather.home','person.me','sun.sun']:
        for a in dict.fromkeys([*S[e][1],'friendly_name','device_class','supported_features']):
            for v in NASTY:
                if v=='Infinity' and a in ('friendly_name','source'): continue # 글자로 된 이름은 그대로 보이는 것이 맞음
                go(f'{e} {a}={v!r}',X,[e,a,v]); N+=1
        go(f'{e} 속성이 하나도 없음',"(e)=>{card.v.popEnd?.(true);SET({[e]:{a:{}}});if(card.v.devs.some(d=>d.e===e))card.v.more(e)}",e); p.evaluate("(e)=>{card.v.popEnd?.(true);SET({[e]:{}})}",e)
    ok(f'속성 {N}가지: 멈추지 않고 이상한 말이 없음',not F and N>900,F[:6]); F=[]
    # 그래도 어느 한 기기에서 오류가 나면 나머지는 계속
    p.evaluate("()=>{card.v.segB.find(b=>b.k==='조명').click();SET({'light.a':{s:'on'},'light.b':{s:'off'}})}"); quick(p); r=p.evaluate("()=>{const v=card.v,c=v.ctls,i=c.findIndex(q=>q.v&&q.v.e!=='light.b'),u=c[i].upd;c[i].upd=()=>{throw new Error('한 기기의 오류')};const tx=()=>c.find(q=>q.v?.e==='light.b').el.innerText;const a=tx();SET({'light.b':{s:'on'}});const r=[i>=0&&i<c.findIndex(q=>q.v&&q.v.e==='light.b'),a!==tx()];c[i].upd=u;return r}"); ok('기기 하나의 오류로 나머지 화면이 멈추지 않음',r==[True,True],r); ERR.clear()
    # HA와 브라우저가 이상할 때
    ENV={'hass가 비었다가 돌아옴':"()=>{card.hass=null;card.hass=undefined;card.hass=H}",**{k:"()=>{H={...H,%s};card.hass=H;for(const b of card.v.segB)b.click()}"%o for k,o in {'언어 없음':'language:undefined,locale:undefined','모르는 시간대':"config:{...H.config,time_zone:'Mars/X'}",'config 없음':'config:undefined','등록부 없음':'entities:undefined,devices:undefined,areas:undefined','사용자 없음':'user:undefined','기기 없음':'states:{}','요청을 모두 거절':"callWS:async()=>{throw {code:'x',message:'no'}}",'요청이 안 돌아옴':'callWS:()=>new Promise(()=>{})','답이 비었음':'callWS:async()=>[]'}.items()},
     '화면 1x1':"async()=>{const s=card.style.cssText;card.style.cssText='position:fixed;left:0;top:0;display:block;width:1px;height:1px';await __h3d.wait(300);card.style.cssText=s;await __h3d.wait(300)}",'붙였다 떼기 30번':"async()=>{const q=card;for(let i=0;i<30;i++){q.remove();if(i%3)await new Promise(r=>__h3d.N.st(r,7));document.body.append(q)}await __h3d.wait(1200)}",'시계가 10년 튐':"async()=>{const D=Date,o=3650*864e5;window.Date=class extends D{constructor(...a){a.length?super(...a):super(D.now()+o)}static now(){return D.now()+o}};H={...H,states:{...H.states}};card.hass=H;for(const b of card.v.segB)b.click();await __h3d.wait(300);window.Date=D}",
     '화면 그림을 저장하지 못함':"async()=>{const P=IDBObjectStore.prototype,u=P.put,E=[],f=(e)=>E.push(e.message||String(e.reason));let n=0;P.put=()=>{n++;throw new DOMException('no','DataCloneError')};addEventListener('error',f);addEventListener('unhandledrejection',f);card.v.segB[0].click();card.v.snK=null;card.v.snT=0;card.v.snap();for(let i=0;i<150&&!n;i++)await new Promise(r=>__h3d.N.st(r,100));await new Promise(r=>__h3d.N.st(r,200));P.put=u;removeEventListener('error',f);removeEventListener('unhandledrejection',f);if(E.length||!n)throw new Error('저장 '+n+'번, 밖으로 샌 오류 '+E)}",
     '저장소가 막힘':"async()=>{const P=Storage.prototype,g=P.getItem,s=P.setItem;P.getItem=P.setItem=()=>{throw new DOMException('denied','SecurityError')};const c=card.v.c;card.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;for(let i=0;i<200&&!v.v?.up;i++)await new Promise(r=>__h3d.N.st(r,100));P.getItem=g;P.setItem=s}"}
    for k,js in ENV.items(): go(k,js); fresh(); ERR.clear()
    ok(f'HA·브라우저가 이상한 {len(ENV)}가지: 멈추지 않음',not F,F[:6]); F=[]
    b.close()
    # 편집 화면: 기기 탭과 고르기, 자동 만들기
    b,p=page(pw,1280,900,draw=False); p.set_default_timeout(60000); n=0
    for at,v in [('*',x) for x in NASTY if x!='Infinity']+[('friendly_name',123),('state',None),('none',None)]:
        try:
            p.evaluate("([S,C,v,at])=>{const Q={};for(const [e,[s,a]] of Object.entries(S)){const x={friendly_name:e,...a};for(const k of Object.keys(x))if(at==='*'||k===at)x[k]=v;Q[e]={entity_id:e,state:at==='state'?v:s,attributes:at==='none'?undefined:x}}ed.dg&&ed.shut();ed.hass={...H,states:Q};ed.setConfig(C);ed.sp3=false;return ed.open()}",[S,C,v,at]); p.wait_for_function("()=>ed.dg&&ed.d"); quick(p,50)
            for t in ('room','dev','fur'): p.evaluate("t=>{ed.tab=t;ed.sel=null;ed.all()}",t); n+=1
            for i in range(0,len(C['devices']),3): p.evaluate("i=>{ed.tab='dev';ed.sel={t:'dev',i,n:0};ed.all()}",i); n+=1
            p.evaluate("()=>Object.keys(ed.hs.states).forEach(e=>ed.aiE(e))")
        except Exception as x: F.append((at,v,str(x).split('\n')[0][:200]))
        for q in p.evaluate("()=>{const L=[],w=document.createTreeWalker(ed.shadowRoot,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode())if(!/STYLE|SCRIPT/.test(n.parentNode.tagName)&&/undefined|\\bNaN\\b|\\[object|Infinity/.test(n.textContent))L.push(n.textContent.trim().slice(0,90));return L}"): F.append((at,v,q))
    ok('편집 화면도 이상한 상태에서 열리고 고를 수 있음',not F and n>80,(n,F[:5])); b.close()
print('실패',bad); sys.exit(bool(bad))
