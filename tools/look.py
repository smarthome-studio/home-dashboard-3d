"""가구 목록 전체를 실제 화면과 같은 방식으로 그려 한 장으로 모음. python3 tools/look.py 이름표 [종류 ...]"""
import sys,os; T_=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'tests'); sys.path.insert(0,T_)
from et import *
from PIL import Image,ImageDraw,ImageFont
import glob,math
tag=sys.argv[1]; want=sys.argv[2:]; s=open(K+'home-dashboard-3d-assets.js').read(); IT=[json.loads(l.rstrip(',')) for l in s[s.index('ITEMS = [')+9:s.index('\n];')].strip().split('\n')]; IT=[i for i in IT if not want or i[1] in want or i[1].split('#')[0] in want]
F=ImageFont.truetype(([*glob.glob('/usr/share/fonts/**/NotoSansCJK-Regular*',recursive=True)]+[*glob.glob('/usr/share/fonts/**/Nanum*.ttf',recursive=True)])[0],15)
PX=int(os.environ.get('PX','260')); N=int(os.environ.get('N','7')); per=24; out=[]
with sync_playwright() as pw:
    b,p=page(pw,900,900)
    for g in range(0,len(IT),per):
        L=IT[g:g+per]; fu=[]
        for i,(gr,k,n,d,bb,*_) in enumerate(L):
            x,z=(i%6)*4+2,(i//6)*4+2; f={**d,'k':k.split('#')[0],'x':x,'z':z}; fu.append(f)
        C={'type':'custom:home-dashboard-3d','floor':'none','face':180,'rooms':[{'id':'a','name':'a','rects':[[0,0,24,16]],'color':'#b9b4ab'}],'walls':[],'windows':[],'devices':[],'furniture':fu}
        p.evaluate("async(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;v.v.probe=async()=>{}}",C); p.wait_for_function("card.v?.up",timeout=180000); p.wait_for_timeout(500)
        p.evaluate("()=>{const v=card.v;v.tick=()=>{};cancelAnimationFrame(v.raf);v.R.setPixelRatio(1);v.R.setSize(%d,%d,false);v.sc.background=null;v.sun.visible=false;v.fill.intensity*=1.9;v.R.setClearColor(0xb9b4ab,1)}"%(PX*2,PX*2))
        for i,(gr,k,n,d,bb,*_) in enumerate(L):
            x,z=(i%6)*4+2,(i//6)*4+2; u=p.evaluate("""([x,z,b])=>{const v=card.v,C=v.cam,cx=x+(b[0]+b[3])/2,cy=(b[1]+b[4])/2,cz=z+(b[2]+b[5])/2,R=Math.max(Math.hypot(b[3]-b[0],b[4]-b[1],b[5]-b[2])/2,.03),D=R/Math.sin(12*Math.PI/180)*.95;C.clearViewOffset();C.fov=24;C.aspect=1;C.near=Math.max(D-R*3,.01);C.far=D+R*8+3;C.position.set(cx+D*.45,cy+D*.5,cz+D*.74);C.lookAt(cx,cy,cz);C.updateProjectionMatrix();C.updateMatrixWorld(true);v.R.setRenderTarget(null);v.R.render(v.sc,C);return v.R.domElement.toDataURL('image/jpeg',.93)}""",[x,z,bb]); import base64,io; out.append((k,n,Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB').resize((PX,PX),Image.LANCZOS)))
    b.close()
json.dump([[k,n] for k,n,_ in out],open(f'/tmp/look_{tag}.json','w')); os.makedirs(f'/tmp/look_{tag}',exist_ok=True)
for k,n,m in out: m.save(f'/tmp/look_{tag}/{k}.png')
R=int(os.environ.get('ROWS','5')); 
for q in range(0,len(out),N*R):
    P=out[q:q+N*R]; S=Image.new('RGB',(N*PX,math.ceil(len(P)/N)*(PX+20)),'white'); D=ImageDraw.Draw(S)
    for i,(k,n,m) in enumerate(P): S.paste(m,(i%N*PX,i//N*(PX+20))); D.text((i%N*PX+4,i//N*(PX+20)+PX),f'{k} {n}',font=F,fill='black')
    S.save(f'/tmp/look_{tag}_{q//(N*R)}.png')
print(len(out),'종',[e for e in ERR if 'parallel' not in e][:4])
