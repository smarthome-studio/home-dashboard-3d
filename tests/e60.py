"""이음매: 배경, 날씨, 꾸밈의 어느 층도 화면 중간에서 직선으로 끊겨 보이지 않음. 층 하나가 화면보다 작게 놓이면(구름 그림자가 폰에서 단추 줄 위까지만 있던 것) 그 끝이 가로줄로 보임. 사람이 축소한 그림으로 보면 놓치므로 점으로 찾음"""
from et import *
import base64
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:700]); c or bad.append(n)
MK="""([c,sea])=>{const S=H.states,T='2026-12-28T10:00:00Z',s=(e,v,a={})=>({entity_id:e,state:v,attributes:{friendly_name:'x',...a},last_changed:T,last_updated:T});H={...H,states:{...S,'weather.home':s('weather.home','sunny',{temperature:-2}),'sun.sun':s('sun.sun','above_horizon',{elevation:35,azimuth:200})}};const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig({...structuredClone(c),weather:'weather.home',...(sea?{season:{on:true}}:{})});v.hass=H;document.body.append(v)}"""
# 단추, 목록, 집은 감추고 배경과 날씨만. 집에는 벽과 창처럼 진짜 직선이 있음
BARE=r"""()=>{const v=cw.v,s=document.createElement('style');s.textContent='.pn,.seg,.nav,.lk,.ov,.ic,.na,.tt,.bn,.ld{visibility:hidden!important}';v.S.append(s);window.K=new Set([v.wxG]);window.bare=()=>{for(const o of v.sc.children)if(!o.isLight&&o!==v.wxG&&o!==v.sea?.GG)o.layers.disableAll(),o.traverse(q=>q.layers.disableAll());v.sea?.GG?.traverse(q=>q.layers.disableAll());v.kept=false;v.dirty()};
  /* 층마다: 끝이 화면 안쪽에 있으면 이음매가 될 수 있음. 그 끝이 마스크로 사라지거나(구름 그림자의 오른쪽), 작은 그림이면 테두리가 투명해야 함 */
  window.edges=()=>{const S=v.S.getBoundingClientRect(),O=[];for(const c of v.S.querySelectorAll(':scope>canvas')){const t=getComputedStyle(c);if(t.display==='none'||c.hidden||!c.width||!c.height||(c.classList.contains('px')&&t.opacity==='0'))continue;const r=c.getBoundingClientRect(),m=t.maskImage||'',cut={left:r.left>S.left+1.5,top:r.top>S.top+1.5,right:r.right<S.right-1.5&&!/90deg.*rgba\(0, 0, 0, 0\)\)$/.test(m),bottom:r.bottom<S.bottom-1.5};if(!Object.values(cut).some(Boolean))continue;
    const g=c.className?null:c.getContext('2d'),w=c.width,h=c.height,A=(x,y,a,b)=>{const d=g.getImageData(x,y,a,b).data;let q=0;for(let i=3;i<d.length;i+=4)q=Math.max(q,d[i]);return q};if(g&&Math.max(A(0,0,w,1),A(0,h-1,w,1),A(0,0,1,h),A(w-1,0,1,h))<6)continue;O.push([c.className||'이름 없는 층',Object.keys(cut).filter(k=>cut[k]).join(),[r.width|0,r.height|0]])}return O};
  window.W={clear:'sunny',cloud:'cloudy',wind:'windy',rain:'rainy',pour:'pouring',snow:'snowy',fog:'fog',after:'sunny'};window.go=(ev,wx,ss,el)=>{const S=H.states;H={...H,states:{...S,'weather.home':{...S['weather.home'],state:W[wx]},'sun.sun':{...S['sun.sun'],state:el>0?'above_horizon':'below_horizon',attributes:{elevation:el,azimuth:200}}}};if(v.sea||v.seX)v.seX={ev,season:ss,wx:wx==='fog'?'cloud':wx};cw.hass=H;v.seaGo();bare()};
  /* 이음매: 두 점 사이에 갑자기 달라지고(흐린 구름은 서서히), 그 차이가 양옆 여덟 점까지 이어지며(바람결은 가는 선이라 돌아옴), 화면 너비의 절반(여섯 칸 가운데 나란한 세 칸) 내내 같은 줄에 있음(달, 고리, 글씨는 그렇지 않음) */
  window.seam=async b64=>{const im=await createImageBitmap(await(await fetch('data:image/png;base64,'+b64)).blob()),c=new OffscreenCanvas(im.width,im.height),g=c.getContext('2d');g.drawImage(im,0,0);const r=v.S.getBoundingClientRect(),X=Math.round(r.x)+2,Y=Math.round(r.y)+2,w=Math.round(r.width)-4,h=Math.round(r.height)-4,d=g.getImageData(X,Y,w,h).data,L=(x,y)=>{const i=(y*w+x)*4;return (d[i]+d[i+1]+d[i+2])/3};let best=[0];for(const ax of [0,1]){const A=ax?w:h,B=ax?h:w,at=(b,a)=>ax?L(a,b):L(b,a),cum=Array.from({length:B},(_,b)=>{const q=new Float64Array(A+1);for(let a=0;a<A;a++)q[a+1]=q[a]+at(b,a);return q});const M=Array.from({length:6},(_,k)=>{const b0=B*k/6|0,b1=B*(k+1)/6|0,R=new Float64Array(A);for(let a=10;a<A-10;a++){const E=[];for(let b=b0;b<b1;b++){const q=cum[b],m=(i,n)=>(q[i+n]-q[i])/n,z=m(a,2)-m(a-2,2),far=m(a+1,8)-m(a-9,8);E.push(z*far>0?Math.sign(z)*Math.min(Math.abs(z),Math.abs(far)):0)}E.sort((x,y)=>x-y);const md=E[E.length>>1];if(E.filter(e=>e*md>0).length/E.length>.8)R[a]=md}return R});for(let a=10;a<A-10;a++)for(let k=0;k<4;k++){const q=[0,1,2].map(i=>M[k+i][a]),v=Math.min(...q.map(Math.abs));if(v>best[0]&&q.every(x=>x*q[0]>0))best=[+v.toFixed(2),ax?'세로줄':'가로줄',a,k]}}return best}}"""
LIM=6 # 255 가운데. 눈에 띄던 끊김은 7~10. 집을 숨겨 드러난 젖은 땅과 쌓인 눈의 윤곽이 5.5까지 나옴. 작은 끊김은 edges가 잡음
with sync_playwright() as pw:
    c=json.load(open(FX+'auto.json')); SS={'kids':'spring','parents':'spring','buddha':'spring','memorial':'summer','holiday':'summer','trip':'summer','nation':'summer','party':'summer','chuseok':'autumn','hallow':'autumn'}
    for nm,W,Hh,T in (('폰',393,852,True),('PC',1100,760,False)):
        b,p=page(pw,W,Hh,T); p.set_default_timeout(120000)
        see=lambda:p.evaluate("seam",base64.b64encode(p.screenshot()).decode())
        def twice(): # 이음매는 늘 같은 줄에 남고, 우연히 줄지은 눈송이와 빗방울은 흩어짐
            r=see()
            if r[0]>LIM: real(p,400,'눈송이와 빗방울이 자리를 옮기는 시간'); q=see(); r=q if q[0]<=LIM else r
            return r
        def look(k,*a): p.evaluate("(a)=>go(...a)",list(a)); real(p,500,'바뀐 배경이 그려지고 장식이 자리 잡는 시간'); r=twice(); e=p.evaluate('()=>edges()'); return (e or r,k) if e or r[0]>LIM else None
        p.evaluate(MK,[c,False]); p.wait_for_function("()=>cw.v?.up"); p.evaluate(BARE); p.evaluate("()=>go('','clear','',35)"); settle(p,800); R=[look((wx,el),'',wx,'',el) for wx in ('clear','cloud','wind','rain','pour','snow','fog') for el in (35,-20)]; R=[r for r in R if r]; ok(f'{nm}: 꾸밈을 안 켠 집의 날씨 일곱 가지, 낮과 밤',not R,R[:4])
        p.evaluate("()=>{cw.v.S.lastChild.remove();cw.remove()}"); p.evaluate(MK,[c,True]); p.wait_for_function("()=>cw.v?.up&&cw.v.sea"); p.evaluate(BARE); R=[look((wx,ss,el),'',wx,ss,el) for wx in ('clear','cloud','wind','rain','pour','snow','after','fog') for ss,el in (('spring',35),('summer',2),('autumn',35),('winter',-20))]; R=[r for r in R if r]; ok(f'{nm}: 켠 집의 날씨와 계절',not R,R[:4])
        R=[look((ev,el),ev,'clear',SS.get(ev,'winter'),el) for ev in p.evaluate("()=>Object.keys(cw.v.seM.EVENTS)") for el in (35,-20)]; R=[r for r in R if r]; ok(f'{nm}: 모든 이벤트, 낮과 밤',not R,R[:6])
        if T: # 폰: 목록 카드를 내리고 올려도
            for lv in (0,2,1): p.evaluate("(l)=>{cw.v.setLv(l)}",lv); settle(p,500); p.evaluate("()=>bare()"); real(p,300,'다시 그리는 시간'); r=see(); e=p.evaluate('()=>edges()'); ok(f'{nm}: 목록 카드 자리 {lv}',r[0]<=LIM and not e,(r,e))
        if T: a=p.evaluate("()=>getComputedStyle(cw.v.segE).backgroundColor"); ok(f'{nm}: 아래 탭 줄 뒤로 목록의 글자와 눈이 비치지 않음',a.startswith('rgb('),a)
        ok(f'{nm}: 화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
