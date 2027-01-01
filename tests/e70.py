"""3D 그림이 기준과 같은지. 가구 전체(앞뒤 두 방향)와 집의 여러 장면(낮밤, 조명, 날씨, 계절, 방)을 작게 그려 golden/pic.png와 비교함.
기계가 고른 버그를 심어 보니, 모양과 색을 틀리게 하는 것을 다른 시험은 거의 못 잡았음(도는지만 보고 생김새는 안 봐서).
일부러 바꿨을 때: SAVE=1 python3 e70.py 뒤에 golden/pic.png를 열어 눈으로 확인. 다르면 /tmp/h3d-pic에 기준과 지금을 나란히 둠"""
from et import *
import io, base64, math, gzip
from PIL import Image, ImageChops, ImageStat
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); GOLD=os.path.join(HERE,'golden','pic.png'); KEYS=os.path.join(HERE,'golden','pic.json')
FP=40; HW,HH=192,128; COL=16; Q5=lambda i:i.point(lambda v:(v>>3<<3)+4) # 색을 32단계로: 기준 파일이 작아짐
RND="()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647}" # 눈송이, 얼룩이 늘 같은 자리에
def img(u): return Image.open(io.BytesIO(base64.b64decode(u.split(',')[-1]))).convert('RGB')
def furn(p):
    s=open(K+'home-dashboard-3d-assets.js').read(); IT=[json.loads(l.rstrip(',')) for l in s[s.index('ITEMS = [')+9:s.index('\n];')].strip().split('\n')]; per=24
    for g in range(0,len(IT),per):
        L=IT[g:g+per]; fu=[{**d,'k':k.split('#')[0],'x':(i%6)*4+2,'z':(i//6)*4+2} for i,(gr,k,n,d,bb,*_) in enumerate(L)]
        C={'type':'custom:home-dashboard-3d','floor':'none','face':180,'rooms':[{'id':'a','name':'a','rects':[[0,0,24,16]],'color':'#b9b4ab'}],'walls':[],'windows':[],'devices':[],'furniture':fu}
        p.evaluate("async(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;v.v.probe=async()=>{}}",C); p.wait_for_function("card.v?.up",timeout=180000); settle(p,500)
        p.evaluate("()=>{const v=card.v;v.tick=()=>{};cancelAnimationFrame(v.raf);v.slw=false;v.det(true);/* 느린 컴퓨터는 가벼운 모델로 그림. 여기서는 늘 원래 모델 */v.R.setPixelRatio(1);v.R.setSize(192,192,false);v.sc.background=null;v.sun.visible=false;v.fill.intensity*=1.9;v.R.setClearColor(0xb9b4ab,1)}")
        for i,(gr,k,n,d,bb,*_) in enumerate(L):
            for a,(dx,dy,dz) in (('앞',(.45,.5,.74)),('뒤',(-.6,.25,-.76))):
                yield f'가구 {k} {a}',img(p.evaluate("""([x,z,b,dx,dy,dz])=>{const v=card.v,C=v.cam,cx=x+(b[0]+b[3])/2,cy=(b[1]+b[4])/2,cz=z+(b[2]+b[5])/2,R=Math.max(Math.hypot(b[3]-b[0],b[4]-b[1],b[5]-b[2])/2,.03),D=R/Math.sin(12*Math.PI/180)*.95;C.clearViewOffset();C.fov=24;C.aspect=1;C.near=Math.max(D-R*3,.01);C.far=D+R*8+3;C.position.set(cx+D*dx,cy+D*dy,cz+D*dz);C.lookAt(cx,cy,cz);C.updateProjectionMatrix();C.updateMatrixWorld(true);v.R.setRenderTarget(null);v.R.render(v.sc,C);return v.R.domElement.toDataURL('image/png')}""",[(i%6)*4+2,(i//6)*4+2,bb,dx,dy,dz])).resize((FP,FP),Image.BOX)
def house(p):
    import dom; L=dom.homes()
    HIDE=".pn,.seg,.nav,.lk,.ov,.ic,.na,.tt,.bn,.ld,.hd{visibility:hidden!important}"
    for n in ('auto','made','example'):
        c=L[n]; c['weather']='weather.home'; S=p.evaluate(dom.ST,c); [q.update(state='off') for e,q in S.items() if e.startswith('fan.')] # 도는 날개의 각도는 그린 때에 따라 다름
        p.evaluate(dom.CARD,[c,S]); p.wait_for_function("card.v?.up",timeout=180000); settle(p,900)
        p.evaluate("(s)=>{const q=document.createElement('style');q.textContent=s;card.v.S.append(q);{const v=card.v,f=v.fxTick,cs=v.csD;v.csD=function(){const n=performance.now;performance.now=()=>4e4;try{cs.call(this)}finally{performance.now=n}};for(const k of ['r1','r2','snow'])v.wxL[k].traverse(q=>q.layers.disableAll());v.fxTick=function(){this.fxT=3;f.call(this,0);return false}};card.v.probe=async()=>{};window.SW=(f)=>{const S=structuredClone(HH.states);f(S);card.hass={...HH,states:S}}}",HIDE)
        def shot(k): settle(p,700); return f'집 {n} {k}',Image.open(io.BytesIO(p.screenshot())).convert('RGB').resize((HW,HH),Image.BOX)
        # 눈송이와 빗방울은 자리가 그때그때 달라 뺌. 흐르는 구름 그림자는 한 시각에 멈춤(둘 다 e57 e60이 봄). 여기서는 쌓인 눈, 젖은 땅, 빛을 봄
        sw=lambda wx,el,on: p.evaluate("([w,e,on])=>SW(S=>{S['weather.home']&&(S['weather.home'].state=w);S['sun.sun'].state=e>0?'above_horizon':'below_horizon';S['sun.sun'].attributes={elevation:e,azimuth:200};for(const k in S)if(/^(light|switch|cover|climate)/.test(k))S[k].state=k.startsWith('cover')?(on?'open':'closed'):on?(k.startsWith('climate')?'heat':'on'):'off'})",[wx,el,on])
        sw('sunny',40,False); yield shot('낮 끔'); sw('sunny',40,True); yield shot('낮 켬'); sw('sunny',-20,True); yield shot('밤 켬'); sw('cloudy',-20,False); yield shot('밤 끔')
        if n=='auto':
            for w,e in (('rainy',30),('snowy',30),('sunny',3)): sw(w,e,True); yield shot(f'{w} {e}')
        sw('sunny',-20,True); N=p.evaluate("card.v.segB.map(b=>b.k)")
        for k in N[1:5]: p.evaluate("(k)=>card.v.segB.find(b=>b.k===k).click()",k); yield shot('탭 '+k)
        p.evaluate("card.v.segB[0].click()"); R=c['rooms']
        for r in R[:3]: p.evaluate("(r)=>card.v.pick(r)",r['id']); yield shot('방 '+str(r['id']))
        p.evaluate("card.v.pick(null)")
def tiles(x): return [x.crop((a,b,a+8,b+8)) for b in range(0,x.height,8) for a in range(0,x.width,8)]
def far(a,b):
    a,b=Q5(a),Q5(b)
    d=ImageChops.difference(a,b); m=sum(ImageStat.Stat(d).mean)/3; t=max(sum(ImageStat.Stat(q).mean)/3 for q in tiles(d)); return round(m,2),round(t,1)
def run(only=None):
    O={}
    with sync_playwright() as pw:
        for nm,f,w,h in (('가구',furn,900,900),('집',house,960,640)):
            if only and only!=nm: continue
            b,p=page(pw,w,h); p.set_default_timeout(180000); fixed_time(p,'2026-12-29T03:00:00Z'); p.evaluate(RND)
            for k,i in f(p): O[k]=i
            b.close()
    return O
def sheet(O):
    pos={}; x=y=rh=0; W=COL*FP*2; P=[]
    for k,i in O.items():
        if x+i.width>W or (rh and i.height!=rh): x=0; y+=rh
        rh=i.height; pos[k]=[x,y,i.width,i.height]; P.append((i,(x,y))); x+=i.width
    S=Image.new('RGB',(W,y+rh),'white')
    for i,q in P: S.paste(i,q)
    return S,pos
LIM=(.9,6.5) # 255 가운데: 그림 전체 평균, 8x8칸 하나의 평균. 크롬 판이 달라도 99%는 이 안. 글꼴, 난방 아지랑이, 얇은 테두리처럼 컴퓨터마다 달라지는 그림만 pic.json의 다섯째 값으로 더 봐줌
if __name__=='__main__':
    if os.environ.get('ENGINE','chromium')!='chromium': print('건너뜀: 기준 그림은 크롬으로 그린 것'); print('실패 []'); sys.exit()
    O=run(os.environ.get('ONLY'))
    if os.environ.get('SAVE'): S,pos=sheet(O); old=json.load(open(KEYS)) if os.path.exists(KEYS) else {}; pos={k:v+old[k][4:] if k in old else v for k,v in pos.items()}; S=Q5(S); S.save(GOLD,optimize=True); json.dump(pos,open(KEYS,'w'),ensure_ascii=False,separators=(',',':')); print('기록',len(O),os.path.getsize(GOLD)); sys.exit()
    G=Image.open(GOLD).convert('RGB'); P=json.load(open(KEYS)); bad=[]; top=[]
    for k in O.keys()|({q for q in P if not os.environ.get('ONLY') or q.startswith(os.environ['ONLY'])}):
        if k not in O or k not in P: bad.append((k,'기준에 없음' if k in O else '그려지지 않음')); continue
        x,y,w,h=P[k][:4]; g=G.crop((x,y,x+w,y+h)); d=far(g,O[k]); top.append((d[1],d[0],k))
        m=P[k][4] if len(P[k])>4 else LIM
        if d[0]>m[0] or d[1]>m[1]:
            os.makedirs('/tmp/h3d-pic',exist_ok=True); q=Image.new('RGB',(w*2+4,h),'red'); q.paste(g,(0,0)); q.paste(O[k],(w+4,0)); q.resize((q.width*3,q.height*3)).save('/tmp/h3d-pic/'+re.sub(r'[^\w가-힣]+','_',k)+'.png'); bad.append((k,d))
    print('가장 많이 다른 것',sorted(top,reverse=True)[:5]); E=[e for e in ERR if 'PAGE' in e]
    for q in bad[:20]: print('실패 그림이 다름',q)
    print(len(O),'그림, 다른 것',len(bad),E[:2]); print('실패',[str(q) for q in bad[:20]]); sys.exit(bool(bad or E))
