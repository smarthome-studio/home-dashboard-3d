"""집의 무게: 큰 집도 가볍게 도는지를 시간이 아니라 그리는 양으로 봄. 도는 동안은 가벼운 모델(한 장이 오래 걸려도), 멈추면 원래 모델, 방 하나를 볼 때 안 보이는 쪽은 안 그림, 눈 오는 화면에서 매번 그리는 조각이 적음, 가벼운 모델이 눈에 띄지 않음"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:600]); c or bad.append(n)
# 시험용 집(auto.json)을 옆으로 이어 붙여 n배 큰 집을 만듦
MK=r"""([c,n])=>{const C=structuredClone(c);for(const k of ['furniture','devices','rooms','windows'])C[k]=[];for(let i=0;i<n;i++){const X=(i%3)*14,Z=(i/3|0)*12,q=s=>s+(i?'_'+i:'');
  for(const r of c.rooms)C.rooms.push({...r,id:q(r.id),name:r.name+(i||''),rects:r.rects.map(a=>[a[0]+X,a[1]+Z,a[2]+X,a[3]+Z,...a.slice(4)])});for(const w of c.windows||[])C.windows.push([w[0]+X,w[1]+Z,w[2]+X,w[3]+Z,...w.slice(4)]);
  for(const f of c.furniture)C.furniture.push({...f,x:f.x+X,z:f.z+Z,...(f.room?{room:q(f.room)}:{}),...(f.e?{e:q(f.e)}:{})});
  for(const d of c.devices){const e=q(d.e);H.states[e]||={entity_id:e,state:d.d==='sensor'?'22':'on',attributes:{friendly_name:d.n},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};C.devices.push({...d,e,r:q(d.r),...(d.p?{p:[d.p[0]+X,d.p[1]+Z,...d.p.slice(2)]}:{}),...(d.pts?{pts:d.pts.map(p=>[p[0]+X,p[1]+Z,...p.slice(2)])}:{})})}}
  window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:700px;height:560px;display:block';window.cw=v;v.setConfig(C);v.hass=H;document.body.append(v)}"""
SPY=r"""()=>{const V=cw.v,R=V.R,r0=R.render;window.F=[];R.render=function(s,c){r0.call(this,s,c);if(s===V.sc&&!s.overrideMaterial){const I=this.info.render;c.layers.mask&1?F.push({tri:I.triangles,call:I.calls,mv:0}):F.length&&(F[F.length-1].mv=I.calls)}};
  window.L=()=>V.bkd.filter(m=>m.userData.lo);window.HI=()=>L().every(m=>m.geometry===m.userData.hi);window.LO=()=>L().filter(m=>m.geometry!==m.userData.hi).length;
  window.PIC=()=>{const c=document.createElement('canvas');c.width=V.cv.width;c.height=V.cv.height;const g=c.getContext('2d');g.drawImage(V.cv,0,0);return g.getImageData(0,0,c.width,c.height).data}}"""
def back(p):
    # 이 집의 카메라가 계속 그림을 다시 청하므로 settle 대신 모델이 돌아오는 것을 기다림
    try: p.wait_for_function("()=>!cw.v.mvg&&HI()",timeout=30000); return True
    except Exception: return False
with sync_playwright() as pw:
    b,p=page(pw,760,620); p.set_default_timeout(120000); c=json.load(open(FX+'auto.json')); base=None
    for n in (1,6):
        p.evaluate(MK,[c,n]); p.wait_for_function("()=>cw.v?.up"); p.wait_for_function("()=>{const V=cw.v;return V.lgK===null&&V.bkd.some(m=>m.userData.lo)&&!V.mvg}"); p.evaluate(SPY); t=f'{n}배 집:'
        # 1. 멈춘 화면과 도는 화면. 한 장마다 일부러 160ms를 더 써서 느린 기기로 만듦
        rest=p.evaluate("()=>{const V=cw.v;V.fuT=-1e9;V.draw(1);return {hi:HI(),n:L().length,...F.at(-1)}}"); ok(t+' 멈춘 화면은 원래 모델',rest['hi'] and rest['n']>5,rest)
        mv=p.evaluate("""async()=>{const V=cw.v,d=V.draw,O=[];V.draw=function(...a){const t=performance.now(),r=d.apply(this,a);O.push({lo:LO(),mvg:!!V.mvg,...F.at(-1)});while(performance.now()-t<160);return r};V.goal.th+=.9;V.dirty();while(O.length<5)await new Promise(r=>setTimeout(r,50));V.draw=d;return O}""")
        ok(t+' 한 장이 오래 걸려도 도는 동안은 가벼운 모델',all(q['lo']>=rest['n']*.9 for q in mv if q['mvg']) and sum(q['mvg'] for q in mv)>=3,mv)
        ok(t+' 도는 동안 면이 절반 아래',max(q['tri'] for q in mv if q['mvg'])<rest['tri']*.5,(rest['tri'],[q['tri'] for q in mv]))
        ok(t+' 멈추면 원래 모델로 돌아옴',back(p),p.evaluate("()=>LO()"))
        if n==1: base=mv[1]
        else: ok('6배 집이 돌 때 면은 작은 집의 4배 아래',mv[1]['tri']<base['tri']*4,(base,mv[1]))
        # 2. 가벼운 모델이 눈에 띄지 않음: 같은 자리의 두 그림
        d=p.evaluate("""()=>{const V=cw.v;V.calm=true;const g=f=>{V.mvg=f;V.fuT=-1e9;V.draw(1);return PIC()},a=g(false),b=g(true);V.mvg=false;let n=0;for(let i=0;i<a.length;i+=4)if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>72)n++;return n/(a.length/4)}"""); ok(t+' 가벼운 모델과 원래 모델의 그림이 같음(다른 점 0.4% 아래)',d<.004,d)
        # 3. 방 하나를 크게 볼 때
        z=p.evaluate("""()=>{const V=cw.v,s={...V.view};Object.assign(V.view,{r:V.view.r*(%d>1?.12:.3),x:3,z:3});V.fuT=-1e9;V.draw(1);const q=F.at(-1);Object.assign(V.view,s);return q}"""%n)
        if n>1: ok(t+' 방 하나를 볼 때 안 보이는 쪽은 그리지 않음',z['tri']<rest['tri']*.4,(rest['tri'],z))
        # 4. 눈·비가 올 때 매번 그리는 것
        ok(t+' 매번 그리는 움직이는 조각이 집마다 20개 아래',rest['mv']<20*n,rest); print('   ',t,{'멈춤':rest,'돎':mv[2],'방':z,'다른 점':round(d,5)})
    ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
