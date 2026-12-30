"""가구를 하나씩 그려 모양이 깨지거나(NaN, 무한대) 비거나 오류가 나지 않는지: 목록의 기본값으로, 종류만 적었을 때, 폭·깊이·높이 하나만 적었을 때(AI가 흔히 이렇게 씀)"""
import os,sys
ROOT_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:600]); c or bad.append(n)
src=open(ROOT_+'tools/render.py').read().replace('__file__','ROOT_+"tools/render.py"').split("if __name__")[0]
for a,b in (("if(!isFinite(b.min.x))return;","if(![b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z].every(isFinite)){window.bad=1;return}"),("window.shot=(f)=>{","window.shot=(f)=>{window.bad=0;"),("return {b:[","return {bad:window.bad,b:["),("out[f['k']]=r","r and r.pop('u',None); out[json.dumps(f)]=r")):
    a in src or sys.exit('실패 tools/render.py가 바뀌어 맞춰야 함: '+a); src=src.replace(a,b)
exec(src)
CODE=open(K+'home-dashboard-3d-assets.js').read(); import subprocess
IT=json.loads(subprocess.run(['node','--input-type=module','-e',"const m=await import(process.argv[1]);console.log(JSON.stringify(m.ITEMS.map(q=>[q[1].split('#')[0],q[3],q[5],q[7]||0])))",'file://'+os.path.abspath(K)+'/home-dashboard-3d-assets.js'],capture_output=True,text=True).stdout)
A={json.dumps({**d,'k':k}):('목록 기본값',k) for k,d,n,h in IT}; Z=dict(A)
for k,d,n,h in IT:
    if k=='glb': continue
    e={q:v for q,v in d.items() if q=='gy'}
    for w,f in [('종류만',{'k':k})]+[(q+'만',{'k':k,q:round((d.get(q) or .8)*.9,3)}) for q in ('w','d','h','H') if q in n]: Z.setdefault(json.dumps(f),(w,k))
L=[json.loads(q) for q in Z]; G=globals(); O=run()
P={}
for q,(w,k) in Z.items():
    r=O.get(q); e=None if r and not r.get('err') and not r.get('bad') and all(r['b'][j+3]-r['b'][j]>1e-4 for j in range(3)) else (r or {}).get('err') or ('깨진 좌표' if r and r.get('bad') else '두께 없음' if r and r.get('b') else '그려지지 않음')
    if e: P.setdefault(w if w in('목록 기본값','종류만') else '치수 하나만',[]).append((q,e))
print(len(IT),'종,',len(Z),'가지'); ok('목록이 비지 않음',len(IT)>=250,len(IT))
for w in ('목록 기본값','종류만','치수 하나만'): ok(w+'으로 모두 제대로 그려짐',not P.get(w),(len(P.get(w,[])),P.get(w,[])[:8]))
E_=[e for e in ERR if 'parallel' not in e]; ok('콘솔 오류 없음',not E_,E_[:4])
print('실패',bad); sys.exit(bool(bad))
