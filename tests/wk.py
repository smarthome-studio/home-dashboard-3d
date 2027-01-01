"""ENGINE=webkit: 같은 시험을 사파리 엔진(WebKit)으로. et.py가 부름. 시험 파일은 고치지 않음.
- 크롬을 여는 자리에서 WebKit을 엶. 손가락을 쓰는 폰 크기 화면은 아이폰, 넓은 화면은 아이패드라고 알림
- 크롬 전용 통로(CDP)의 손가락은 WebKit에 없어 페이지 안에서 흉내 냄(누른 자리의 요소가 끝까지 받음, 15px 안이면 click). 목록이 저절로 넘어가는 것은 흉내 내지 못함
- 리눅스의 WebKit이라 아이폰의 사파리와 똑같지는 않음. 진짜 손가락과 아이폰의 그래픽은 여기서 확인되지 않음"""
import playwright.sync_api._generated as g
UA='Mozilla/5.0 ({}; CPU {}OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 {}Safari/604.1'
IPHONE=UA.format('iPhone','iPhone ','Mobile/15E148 ');IPAD='Mozilla/5.0 (iPad; CPU OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
TOUCH=r'''(()=>{if(window.__tch)return;const S=new Map(),C=new Map(),E=Element.prototype,sc=E.setPointerCapture,rc=E.releasePointerCapture,hc=E.hasPointerCapture;
E.setPointerCapture=function(i){if(S.has(i)){C.set(i,this);return}return sc.call(this,i)};E.releasePointerCapture=function(i){if(S.has(i)){C.delete(i);return}return rc.call(this,i)};E.hasPointerCapture=function(i){return S.has(i)?C.get(i)===this:hc.call(this,i)};
const at=(x,y)=>{let e=document.elementFromPoint(x,y),n;while(e&&e.shadowRoot&&(n=e.shadowRoot.elementFromPoint(x,y))&&n!==e)e=n;return e||document.documentElement};
const pe=(o,n,x,y,b)=>{const t=C.get(o.id)||o.t;if(t.isConnected)t.dispatchEvent(new PointerEvent(n,{bubbles:true,cancelable:n!=='pointercancel',composed:true,pointerId:o.id,pointerType:'touch',isPrimary:o.p,clientX:x,clientY:y,screenX:x,screenY:y,button:n==='pointermove'?-1:0,buttons:b,width:20,height:20,pressure:b?.5:0}))};
const mk=(o)=>{const d={identifier:o.id,target:o.t,clientX:o.x,clientY:o.y,pageX:o.x+scrollX,pageY:o.y+scrollY,screenX:o.x,screenY:o.y};try{return new Touch(d)}catch(e){return d}};
const te=(n,o)=>{const L=[...S.values()].filter((q)=>!q.end),T=L.map(mk),c=[mk(o)];let e;try{e=new TouchEvent(n,{bubbles:true,cancelable:n!=='touchcancel',composed:true,touches:T,targetTouches:T.filter((q)=>q.target===o.t),changedTouches:c})}catch(x){e=new Event(n,{bubbles:true,cancelable:n!=='touchcancel',composed:true});for(const [k,v] of [['touches',T],['targetTouches',T],['changedTouches',c]])Object.defineProperty(e,k,{value:v})}if(o.t.isConnected)o.t.dispatchEvent(e);return e.defaultPrevented};
let id=100;window.__tch=(k,P)=>{const L=[...S.values()];
 if(k==='touchStart'){P.slice(L.length).forEach((q)=>{const t=at(q.x,q.y),o={id:++id,p:!S.size,t,x:q.x,y:q.y,x0:q.x,y0:q.y,far:false,pd:false};S.set(o.id,o);pe(o,'pointerover',o.x,o.y,0);pe(o,'pointerdown',o.x,o.y,1);o.pd=te('touchstart',o)});return}
 if(k==='touchMove'){L.forEach((o,i)=>{const q=P[i];if(!q||(q.x===o.x&&q.y===o.y))return;o.x=q.x;o.y=q.y;if(Math.hypot(q.x-o.x0,q.y-o.y0)>15)o.far=true;pe(o,'pointermove',o.x,o.y,1);te('touchmove',o)});return}
 const up=k==='touchEnd';L.slice(P.length).forEach((o)=>{pe(o,up?'pointerup':'pointercancel',o.x,o.y,0);o.end=true;const pd=te(up?'touchend':'touchcancel',o);pe(o,'pointerout',o.x,o.y,0);S.delete(o.id);C.delete(o.id);const e=at(o.x,o.y);if(up&&!o.far&&!pd&&!o.pd&&o.p&&o.t.isConnected)(e===o.t||o.t.contains(e)||e.contains(o.t)?o.t:e).dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,composed:true,detail:1,clientX:o.x,clientY:o.y}))})}})()'''
class CDP:
    def __init__(s,p): s.p=p
    def detach(s): pass
    def send(s,m,a=None):
        if m=='Input.dispatchTouchEvent': s.p.evaluate('([j,k,P])=>{if(!window.__tch)(0,eval)(j);window.__tch(k,P)}',[TOUCH,a['type'],[{'x':q['x'],'y':q['y']} for q in a['touchPoints']]]);return {}
        if m=='Performance.getMetrics': return {'metrics':[{'name':n,'value':s.p.evaluate("()=>{let n=0;const w=(r)=>r.querySelectorAll('*').forEach(e=>{n++;e.shadowRoot&&w(e.shadowRoot)});w(document);return n}") if n=='Nodes' else 0} for n in ('Nodes','JSEventListeners','JSHeapUsedSize','LayoutCount','RecalcStyleCount')]}
        return {}
def on():
    W=g.Mouse.wheel # 모바일 모드에는 휠이 없어 페이지 안에서 보냄. 마우스의 마지막 자리를 기억해 둠
    M=g.Mouse.move;last={}
    def move(s,x,y,**k): last[id(s)]=(x,y);return M(s,x,y,**k)
    g.Mouse.move=move
    def wheel(s,dx,dy):
        try: return W(s,dx,dy)
        except Exception as e:
            if 'not supported' not in str(e): raise
            x,y=last.get(id(s),(1,1));PG[-1].evaluate("([x,y,a,b])=>{let e=document.elementFromPoint(x,y),n;while(e&&e.shadowRoot&&(n=e.shadowRoot.elementFromPoint(x,y))&&n!==e)e=n;(e||document.body).dispatchEvent(new WheelEvent('wheel',{bubbles:true,cancelable:true,composed:true,clientX:x,clientY:y,deltaX:a,deltaY:b}))}",[x,y,dx,dy])
    g.Mouse.wheel=wheel;PG=[];NP=g.BrowserContext.new_page
    def np(s): p=NP(s);PG.append(p);return p
    g.BrowserContext.new_page=np
    g.Playwright.chromium=property(lambda s:s.webkit)
    L=g.BrowserType.launch
    def launch(s,**k): k.pop('args',None);k.pop('ignore_default_args',None);return L(s,**k)
    g.BrowserType.launch=launch
    N=g.Browser.new_context
    def ctx(s,**k):
        if k.get('has_touch') and not k.get('user_agent'): k['user_agent']=IPHONE if (k.get('viewport') or {}).get('width',0)<500 else IPAD
        return N(s,**k)
    G=g.BrowserContext.grant_permissions;g.BrowserContext.grant_permissions=lambda s,P,**k:G(s,[q for q in P if q!='clipboard-write'],**k)
    g.Browser.new_context=ctx;g.BrowserContext.new_cdp_session=lambda s,p:CDP(p)
