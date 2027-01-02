"""예전 버전에서 올리기: 공개했던 버전(git 태그)의 배포 파일로 집을 열어 고쳐 저장하고, 같은 브라우저에서 이 버전으로 바꿔 열어 하나도 안 없어졌는지 견줌
   보는 것: 설정(형식 검사, 열고 완료, 하나만 고침), 카드가 뜨는지, 브라우저에 저장된 화면 설정과 도면 사진
   쓰는 법: python3 tests/upgrade.py [v1.3.2 ...]   (태그가 있어야 함: git fetch --tags. 버전 하나에 20초쯤)"""
import sys,os,glob,copy,json,re,subprocess as sp
import et; from et import *
import yaml
# 사용자가 /config/www에 넣어 둔 3D 파일 (삼각형 하나)
def my_glb():
    import struct; B=struct.pack('<9f',0,0,0,1,0,0,0,1,0); j=json.dumps({'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],'meshes':[{'primitives':[{'attributes':{'POSITION':0}}]}],'buffers':[{'byteLength':len(B)}],'bufferViews':[{'buffer':0,'byteLength':len(B)}],'accessors':[{'bufferView':0,'componentType':5126,'count':3,'type':'VEC3','min':[0,0,0],'max':[1,1,0]}]}).encode(); j+=b' '*(-len(j)%4)
    open(LOCAL+'my-sofa.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+B)
my_glb()
NEW=et.K; REL=TMP+'rel/'; bad=[]
for t in sp.run(['git','-C',ROOT,'tag','-l','v*'],capture_output=True,text=True).stdout.split():
    if not sys.argv[1:] or t in sys.argv[1:]: os.makedirs(REL+t); sp.run(f'git -C {ROOT} archive {t} dist | tar -x -C {REL}{t}',shell=True,check=True)
if not os.path.isdir(REL): print('공개한 버전의 태그가 없습니다. git fetch --tags 를 먼저 하세요'); sys.exit(2)
def ok(n,c,x=''): (c or bad.append(n)); (c and not os.environ.get('V')) or print('통과' if c else '실패',n,'' if c else str(x)[:900],flush=True)
def dd(a,b,p=''):
    num=lambda v:isinstance(v,(int,float)) and not isinstance(v,bool)
    if num(a) and num(b): return [] if a==b else [(p,a,b)]
    if type(a)!=type(b): return [(p,a,b)]
    if isinstance(a,dict): return [x for k in {**a,**b} for x in ([(p+'.'+k,a[k],'없어짐')] if k not in b else [(p+'.'+k,'없었음',b[k])] if k not in a else dd(a[k],b[k],p+'.'+k))]
    if isinstance(a,list): return ([(p+'#',len(a),len(b))] if len(a)!=len(b) else [])+[x for i in range(min(len(a),len(b))) for x in dd(a[i],b[i],f'{p}[{i}]')]
    return [] if a==b else [(p,a,b)]
key=lambda v:[int(x) for x in re.findall(r'\d+',v)]
def houses(v):
    H={}
    for f in sorted(glob.glob(ROOT+'tests/fixtures/old/*.json')):
        n=os.path.basename(f)[:-5]
        if n.startswith('v') and key(n.split('-')[0])==key(v): H[n]=json.load(open(f))
    y=sp.run(['git','-C',ROOT,'show',v+':example.yaml'],capture_output=True,text=True).stdout
    if y: H['예시 yaml']={'type':'custom:home-dashboard-3d',**(yaml.safe_load(y) or {})}
    H['시험용']=json.load(open(ROOT+'tests/fixtures/cfg.json'))
    return H
SET="async(c)=>{out.length=0;ed.dg&&ed.shut&&ed.shut();ed.c=null;ed.setConfig(structuredClone(c));ed.hass=H;await __h3d.wait(50)}"
STO="""async()=>{const L={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k!=='hd3d_q'&&k!=='hd3d_slow')L[k]=localStorage.getItem(k)}const D={};for(const d of await indexedDB.databases()){const b=await new Promise((r,j)=>{const q=indexedDB.open(d.name);q.onsuccess=()=>r(q.result);q.onerror=j});for(const s of b.objectStoreNames){const st=b.transaction(s).objectStore(s);const ks=await new Promise(r=>{const q=st.getAllKeys();q.onsuccess=()=>r(q.result)});D[d.name+'/'+s]=ks.map(String).sort()}b.close()}return {L,D}}"""
VS=sorted([d for d in os.listdir(REL)],key=key); VS=[v for v in VS if not sys.argv[1:] or v in sys.argv[1:]]
with sync_playwright() as pw:
    for v in VS:
        b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); x=b.new_context(viewport={'width':1280,'height':900}); p=x.new_page(); p.on('dialog',lambda d:d.accept()); p.on('pageerror',lambda e:ERR.append('PAGE '+str(e)[:300])); watch(p,False)
        def go(k): et.K=k; p.goto(f'http://127.0.0.1:{PORT}/?{k}'); p.wait_for_function('window.up',timeout=60000)
        go(REL+v+'/dist/'); IT=p.evaluate("async()=>{const m=await import('/hacsfiles/home-dashboard-3d/home-dashboard-3d-assets.js');return (m.ITEMS||[]).map(r=>[r[1],r[3]||{}])}")
        HS=houses(v); c=copy.deepcopy(HS['시험용']); c['furniture']=[{'k':k.split('#')[0],**o,'x':round(.5+i%12*.4,2),'z':round(.5+i//12*.4,2),'r':i*15%360} for i,(k,o) in enumerate(IT)]; HS[f'가구 {len(IT)}종']=c; OLD={}
        ERR.clear()
        for n,c in HS.items():
            # 예전 편집 화면에서 열어 하나 고치고 완료 = 예전 버전이 저장한 집
            p.evaluate(SET,c)
            try:
                p.evaluate("async()=>{await ed.open();await __h3d.wait(200)}"); p.evaluate("()=>{window.confirm=()=>true;ed.d.rooms[0].name+=' 예전';if(ed.d.furniture?.[0])ed.d.furniture[0].x+=.1;ed.done()}"); settle(p,200); o=p.evaluate("out.at(-1)||null")
            except Exception as e: o=None; print('  ',v,n,'예전 편집 화면:',str(e)[:160])
            OLD[n]=o or c; ok(f'{v} {n}: 예전 버전이 저장함',bool(o))
        # 예전 카드로 화면 설정을 남김
        p.evaluate("()=>{localStorage.setItem('hd3d_br',JSON.stringify({b:80,l:5,f:80}));localStorage.setItem('hd3d_idle','5');localStorage.setItem('hd3d_night','1')}"); p.evaluate("async()=>{const v=document.createElement('canvas');v.width=300;v.height=200;v.getContext('2d').fillRect(0,0,50,50);const f=await new Promise(r=>v.toBlob(b=>r(new File([b],'p.png',{type:'image/png'}))));ed.setConfig(ed.c);await ed.open();await ed.load(f);await __h3d.wait(500);ed.shut()}")
        s0=p.evaluate(STO); go(NEW); ERR.clear(); s1=p.evaluate(STO); ok(f'{v}: 새 버전을 열어도 브라우저에 저장된 것이 그대로',s0==s1 or all(set(s0['D'][k])<=set(s1['D'].get(k,[])) for k in s0['D']) and s0['L']==s1['L'],(s0,s1))
        p.evaluate(SET,OLD['시험용']); p.evaluate("async()=>{await ed.open();await __h3d.wait(400)}"); r=p.evaluate("[ed.img?.w,ed.img?.h]"); p.evaluate("ed.shut()"); ok(f'{v}: 예전 버전에서 넣은 도면 사진이 그대로',r==[300,200],r)
        for n,o in OLD.items():
            w=p.evaluate("(c)=>{const r=ed.vet(c);const q={...r};delete q.c;return JSON.stringify(q)}",o); r=p.evaluate("(c)=>ed.vet(c).c",o); d=[q for q in dd(o,r or {}) if not re.search(r'^\.info\.air\.\w+\.co2?$',q[0])]; ok(f'{v} {n}: 형식 검사가 버리거나 바꾸는 값이 없음 (co로 잘못 적던 이산화탄소를 co2로 고치는 것만 빼고)',not d,(d[:6],w[:400]))
            p.evaluate(SET,o); p.evaluate("async()=>{await ed.open();await __h3d.wait(150)}"); p.evaluate("()=>{window.confirm=()=>true;ed.done()}"); settle(p,150); z=p.evaluate("out"); ok(f'{v} {n}: 열고 그냥 완료하면 그대로',not z or not dd(o,z[-1]),z and dd(o,z[-1])[:6])
            p.evaluate(SET,o); p.evaluate("async()=>{await ed.open();await __h3d.wait(150)}"); p.evaluate("()=>{ed.edit(()=>{ed.d.rooms[0].name='새 이름'});window.confirm=()=>true;ed.done()}"); settle(p,150); z=p.evaluate("out"); d=dd(o,z[-1]) if z else ['저장 안 됨']; ok(f'{v} {n}: 이름 하나 고치면 그것만 바뀜',len(d)==1 and d[0][0]=='.rooms[0].name',d[:6])
            m=p.evaluate("""async(c)=>{const e=[];const w=console.warn,r=console.error;console.warn=(...a)=>e.push(a.join(' '));console.error=console.warn;const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:600px;height:500px;display:block';let t='';try{v.setConfig(structuredClone(c));v.hass=H;document.body.append(v);const s=Date.now();while(!v.v?.up&&Date.now()-s<60000)await new Promise(r=>setTimeout(r,100));t=v.v?.up?'':'안 뜸'}catch(x){t=String(x)}v.remove();console.warn=w;console.error=r;return [t,e.slice(0,4),v.v?.c?.rooms?.length]}""",o); ok(f'{v} {n}: 카드가 뜨고 경고가 없음',m[0]=='' and not [q for q in m[1] if 'GPU' not in q],m)
        s2=p.evaluate(STO); ok(f'{v}: 다 쓰고 나서도 저장된 것이 그대로',s0['L']==s2['L'] and all(set(s0['D'][k])<=set(s2['D'].get(k,[])) for k in s0['D']),(s0,s2)); ok(f'{v}: 화면 오류 없음',not ERR,ERR[:3]); print('==',v,'집',len(OLD),'가구',len(IT),'저장소',{k:len(q) for k,q in s0['D'].items()},flush=True); b.close()
print('실패',bad); sys.exit(bool(bad))
