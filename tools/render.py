# 가구 모델을 하나씩 그려 크기·색·그림을 뽑는 도구
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'tests'))
from et import *
import base64,io,sys
from PIL import Image
ref={}
js=open(K+'home-dashboard-3d.js').read();i=js.index('  furn(f, mesh) {');cases=list(dict.fromkeys(re.findall(r"case '([a-zA-Z0-9]+)'",js[i:])))
EX=json.load(open('defs.json')) if os.path.exists('defs.json') else {}
L=[]
for k in cases:
    if k in EX: f=dict(EX[k])
    elif k in ref: f={q:v for q,v in ref[k].items() if q not in('x','z','r','room','e','t','y','gy','o','burn','nm','sill')}
    else: f={'w':1,'d':.6,'h':.8}
    L.append({**f,'k':k})
json.dump(L,open('/tmp/kinds.json','w'),ensure_ascii=False)
def run():
    out={}
    with sync_playwright() as pw:
        b,p=page(pw,600,500)
        p.evaluate("()=>{document.getElementById('r').remove();window.k=document.createElement('home-dashboard-3d');document.body.append(k);k.setConfig({face:180,rooms:[{id:'a',name:'a',rects:[[-3,-3,3,3]]}],walls:[],devices:[]});k.hass=H}"); p.wait_for_function('k.v&&k.v.up',timeout=120000); p.wait_for_timeout(500)
        p.evaluate("""()=>{const v=window.V=k.v;v.tick=()=>{};cancelAnimationFrame(v.raf);const any=[];v.sc.traverse(o=>any.push(o));const Mesh=any.find(o=>o.type==='Mesh').constructor,Scene=v.sc.constructor;window.T3={Mesh,Scene};v.R.setPixelRatio(1);v.R.setSize(200,200,false);v.R.setClearColor(0x2a3040,1);
        window.shot=(f)=>{const s=new Scene();s.add(v.hemi.clone());const l=v.fill.clone();l.intensity=2.4;l.position.set(3,6,5);l.castShadow=false;s.add(l);const h=s.children[0];h.intensity=1.6;const old=v.sc;v.sc=s;const cols={};const mt=v.mat;v.mat=function(g,c,o={}){const m=mt.call(this,g,c,o);m.userData.c0=c;return m};
          try{v.furn({...f,x:0,z:0,r:0},(g,m,x=0,y=0,z=0,p=s)=>{const o=new Mesh(g,m);o.position.set(x,y,z);p.add(o);return o})}catch(e){v.sc=old;v.mat=mt;return {err:String(e).slice(0,120)}}
          v.sc=old;v.mat=mt;s.updateMatrixWorld(true);let B=null;s.traverse(o=>{if(!o.isMesh||!o.geometry.attributes.position)return;o.geometry.computeBoundingBox();const b=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);if(!isFinite(b.min.x))return;B?B.union(b):B=b;const z=b.max.clone().sub(b.min),a=z.x*z.y+z.y*z.z+z.x*z.z;for(const m of [].concat(o.material)){const c=m.userData.c0;if(typeof c==='string'&&!m.map&&!m.vertexColors)cols[c]=(cols[c]||0)+a}});if(!B)return {err:'빈 모양'};
          const c=B.min.clone().add(B.max).multiplyScalar(.5),z=B.max.clone().sub(B.min),R=Math.max(z.length()/2,.02),C=v.cam;C.clearViewOffset();C.aspect=1;C.fov=24;const D=R/Math.sin(12*Math.PI/180)*.92;C.near=Math.max(D-R*2,.005);C.far=D+R*4;const up=/^(ac4|ceilac|linel|track|downl|dryceil|ceill|smoke|himpel|erv|hoodc)$/.test(f.k)?-.42:.42;C.position.set(c.x+D*.48,c.y+D*up,c.z+D*.77);C.lookAt(c.x,c.y,c.z);C.layers.enableAll();C.updateProjectionMatrix();C.updateMatrixWorld(true);const pr=(f._||'').includes('|');if(!pr){v.R.setRenderTarget(null);v.R.render(s,C)}return {b:[B.min.x,B.min.y,B.min.z,B.max.x,B.max.y,B.max.z].map(q=>+q.toFixed(3)),c:Object.entries(cols).sort((a,b)=>b[1]-a[1]).slice(0,5).map(([q,a])=>[q,+a.toFixed(3)]),u:pr?'':v.R.domElement.toDataURL('image/jpeg',.92)}}}""")
        for f in L:
            r=p.evaluate('f=>shot(f)',f); out[f['k']]=r
        b.close()
    return out
if __name__=='__main__':
    o=run(); ims=[]
    for f in L:
        r=o[f['k']]
        if 'err' in r: print('안 됨',f['k'],r['err']); continue
        ims.append((f['k'],Image.open(io.BytesIO(base64.b64decode(r.pop('u').split(',')[1])))))
    json.dump({f['k']:{'f':f,**o[f['k']]} for f in L if 'err' not in o[f['k']]},open('/tmp/cat.json','w'),ensure_ascii=False)
    from PIL import ImageDraw,ImageFont
    n=12;s=Image.new('RGB',(n*150,(len(ims)+n-1)//n*165),'white');g=ImageDraw.Draw(s)
    for i,(k,m) in enumerate(ims): s.paste(m.resize((146,146)),(i%n*150,i//n*165)); g.text((i%n*150+4,i//n*165+148),k+' '+'x'.join(str(round(o[k]['b'][j+3]-o[k]['b'][j],2)) for j in(0,2,1)),fill='black')
    s.save('/tmp/cat.png'); print(len(ims)); print([e for e in ERR if 'parallel' not in e][:5])
