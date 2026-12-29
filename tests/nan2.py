import os
ROOT_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
exec(open(ROOT_+'tools/render.py').read().replace('__file__','ROOT_+"tools/render.py"').split("if __name__")[0])
src=open(ROOT_+'tools/render.py').read(); src=src.replace("if(!isFinite(b.min.x))return;","if(!isFinite(b.min.x)||!isFinite(b.max.y)||!isFinite(b.max.x)){window.bad=1;return}").replace("window.shot=(f)=>{","window.shot=(f)=>{window.bad=0;").replace("return {b:[","return {bad:window.bad,b:[")
ks=[f['k'] for f in L]; L=[{'k':k} for k in ks if k!='glb']+[{'k':'5'}]; exec(src[src.index('def run'):src.index("if __name__")]); R=run(); bad=[k for k,r in R.items() if r is None or r.get('bad') or 'err' in r]; print(len(L),bad); json.dump(bad,open('/tmp/bad.json','w')); D=EX; print([k for k in bad if k not in D])
