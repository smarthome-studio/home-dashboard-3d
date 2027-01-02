"""가구 모두: 코드가 읽는 선택 속성을 소스에서 뽑아 하나씩 켜 보고, 오류·NaN·빈 모양·터무니없이 큰 모양이 없는지. 목록에 없는(직접 적어 쓰는) 종류와 속성까지"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:60000]); c or bad.append(n)
s=open(ROOT+'src/engine.js').read(); i=s.index('  furn(f, mesh) {'); F=s[i:]; M=[(m.start(),m[1]) for m in re.finditer(r"\n\s*case '([a-zA-Z0-9]+)':",F)]; end=F.index('\n  }\n',M[-1][0])
CASE={}
for n,(a,k) in enumerate(M):
    j=n
    while j+1<len(M) and not re.search(r'\bbreak;|\breturn\b',F[M[j][0]:M[j+1][0]]): j+=1 # 이어서 쓰는 case는 몸통을 함께
    CASE[k]=F[a:M[j+1][0] if j+1<len(M) else end]
# 꼭 있어야 하는 값이 있는(목록에 없는) 종류와, 숫자·글자가 아닌 목록을 받는 속성. 짐작으로 켤 수 없음
NEED={'closet','entry','qshelf','splash','tub2','seam','fan','glb','head'}; LIST={('counter','burn'),('counter','dw'),('counter','hob'),('counter','robot'),('counter','wp'),('fridge','lv'),('fridgecab','cut'),('fridgecab','sd'),('bicab','ni'),('sofa2','sm'),('table','skip'),('tvwall','tw'),('vase3','fl')}
SKIP={'k','x','z','r','w','d','h','H','y','gy','room','e','o','sc','dm','nm','tn','url','img','dh'}
MODS=[m for m in json.load(open(FX+'models.json'))['models'] if 'parts' in m]
ARR={'cols':[[0,.4,2],[.4,.8,1]],'size':[.5,.4],'sp':None}
def vals(p,b):
    """쓰인 모양으로 값의 종류를 짐작"""
    u=b; V=[]
    if re.search(r'f\.%s\[|f\.%s\.(map|length|forEach|reduce|slice)|of f\.%s\b'%(p,p,p),u): return []
    for m in re.finditer(r"f\.%s === '([^']+)'"%p,u): V.append(m[1])
    for m in re.finditer(r'f\.%s === (-?[\d.]+)'%p,u): V.append(float(m[1]) if '.' in m[1] else int(m[1]))
    if re.search(r"f\.%s (\|\||\?\?) '#"%p,u) or p in('c','fc','c2','dc'): V.append('#8a6f5a')
    m=re.search(r'f\.%s (?:\|\||\?\?) (-?[\d.]+)'%p,u)
    if m: q=float(m[1]); V+= [round(q*1.3,3) if q else 1,-1 if q in(1,-1) else round(q*.7,3) if q else .5]
    if not V: V=[True,1]
    return V[:5]
with sync_playwright() as pw:
    b,p=page(pw,900,700); p.set_default_timeout(120000); p.add_init_script('1'); K=sorted(set(CASE)-NEED); I=p.evaluate("async()=>Object.fromEntries((await import('/hacsfiles/home-dashboard-3d/home-dashboard-3d-assets.js')).ITEMS.map(i=>[i[1],i[3]]))"); BASE={}
    for k in K: BASE[k]=[]
    for n,o in I.items(): BASE.setdefault(n.split('#')[0],[]).append({k:v for k,v in (o or {}).items() if k not in('x','z')})
    J=[]; NP=0
    for k in K:
        ba=(BASE[k] or [{}])[0]; d={'w':1.2,'d':.5,'h':1.0,'y':.8,**ba}
        if k=='made': d['m']=MODS[0]['id'] # 직접 만든 모양은 models의 이름이 꼭 있어야 함
        if re.search(r'f\.o\b',CASE[k]): d['o']=[-.05,-.45,.05,.45]
        for w,v in (('a',1.4),('b',1.1)):
            if re.search(r'f\.%s\b'%w,CASE[k]) and w not in d: d[w]=v
        J.append((k,'',d)); P=sorted(set(re.findall(r'\bf\.([a-zA-Z]\w*)',CASE[k]))-SKIP); NP+=len(P)
        for q in P:
            if (k,q) in LIST: continue
            if k=='made' and q=='m': J+=[(k,'m='+m['id'],{**d,'m':m['id']}) for m in MODS]; continue
            for v in vals(q,CASE[k]): J.append((k,f'{q}={v}',{**d,q:v}))
        for e in ('on','off','unavailable'): re.search(r'f\.e\b',CASE[k]) and J.append((k,'e '+e,{**d,'e':'switch.'+e}))
        for o in BASE[k][1:]: J.append((k,json.dumps(o,ensure_ascii=False)[:60],{**d,**o}))
    print('종류',len(K),'속성',NP,'모양',len(J))
    p.evaluate("""()=>{const s=(e,v)=>({entity_id:e,state:v,attributes:{friendly_name:e},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'});for(const v of ['on','off','unavailable'])H.states['switch.'+v]=s('switch.'+v,v)}"""); R=[]
    p.evaluate("()=>{const v=document.createElement('home-dashboard-3d');v.setConfig({type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'방',rects:[[0,0,3,3]]}]});v.hass=H;document.body.append(v);window.cw=v}"); p.wait_for_function('()=>cw.v?.up'); p.evaluate("()=>{window.PR=Object.getPrototypeOf(cw.v);window.F0=PR.furn}")
    for a in range(0,len(J),120):
        Q=J[a:a+120]; fs=[{**o,'k':k,'x':(n%12)*5+2.5,'z':(n//12)*5+2.5,**({'o':[o['o'][0]+(n%12)*5+2.5,o['o'][1]+(n//12)*5+2.5,o['o'][2]+(n%12)*5+2.5,o['o'][3]+(n//12)*5+2.5]} if 'o' in o else {})} for n,(k,t,o) in enumerate(Q)]
        r=p.evaluate("""async([fs,ms0])=>{window.cw?.remove();const E=[],ce=console.warn,cr=console.error;console.warn=(...a)=>{E.push(a.map(x=>x?.message||x).join(' '));ce(...a)};console.error=(...a)=>{E.push(a.map(x=>x?.message||x).join(' '));cr(...a)};
          const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';window.cw=v;v.setConfig({type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'방',rects:[[0,0,60,50]]}],furniture:fs,models:ms0,devices:[]});
          const O=[];PR.furn=function(f,mesh){let er=null,r;const pr=[];const ms=function(g,m,...a){const o=mesh(g,m,...a);pr.push(o);return o};try{r=F0.call(this,f,ms)}catch(e){er=String(e.stack||e).slice(0,220)}O.push({i:this.c.furniture.indexOf(f),er,pr});return r};
          v.hass=H;document.body.append(v);for(let n=0;n<2400&&!v.v?.up;n++)await new Promise(r=>__h3d.N.st(r,50));
          const out=O.map(({i,er,pr})=>{let nan=0,lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9],n=0;const f=v.v.c.furniture[i];if(!f)return {i,er};for(const m of pr){if(!m?.geometry?.attributes?.position)continue;n++;m.updateWorldMatrix?.(true,false);const g=m.geometry;if([...m.matrixWorld.elements].some(x=>!Number.isFinite(x))){nan++;continue}g.computeBoundingBox();const B=g.boundingBox;if(![B.min.x,B.min.y,B.min.z,B.max.x,B.max.y,B.max.z].every(Number.isFinite)){nan++;continue}for(const x of [B.min.x,B.max.x])for(const y of [B.min.y,B.max.y])for(const z of [B.min.z,B.max.z]){const e=m.matrixWorld.elements,q=[e[0]*x+e[4]*y+e[8]*z+e[12],e[1]*x+e[5]*y+e[9]*z+e[13],e[2]*x+e[6]*y+e[10]*z+e[14]];for(let c=0;c<3;c++){lo[c]=Math.min(lo[c],q[c]);hi[c]=Math.max(hi[c],q[c])}}}return {i,er,nan,n,sz:hi.map((h,c)=>+(h-lo[c]).toFixed(2)),off:[+(lo[0]-f.x).toFixed(2),+(hi[0]-f.x).toFixed(2)],lo:+lo[1].toFixed(2),hi:+hi[1].toFixed(2)}});
          console.warn=ce;console.error=cr;return {up:!!v.v?.up,out,E,n:v.v.c.furniture.length}}""",[fs,MODS])
        if not r['up'] or r['n']!=len(Q): R.append(('집이 안 뜸',a,r['up'],r['n'],len(Q),r['E'][:3]))
        for o in r['out']:
            if not 0<=o['i']<len(Q): continue
            k,t,d=Q[o['i']]; w=[]
            if o.get('er'): w.append(o['er'])
            if o.get('nan'): w.append(f"NaN {o['nan']}")
            if not o.get('n') and not o['er'] and k!='glb': w.append('모양이 없음')
            if w: R.append((k,t,w))
        R+= [('경고','',[x[:200]]) for x in dict.fromkeys(r['E']) if not re.search('parallel|GPU|home3d 설정',x)][:6]
    ok('모든 가구와 속성: 오류, NaN, 빈 모양, 지나치게 큰 모양 없음',not R,'\n'+'\n'.join(str(x)[:330] for x in R)); print('걸린 것',len(R)); b.close()
print('실패',bad); sys.exit(bool(bad))
