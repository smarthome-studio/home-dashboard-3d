"""점검용: 기계가 고른 버그(rnd.json)를 하나씩 심고, 그 코드를 지나는 시험 여섯까지가 잡는지. python3 rnd.py 몫 전체"""
import json,sys,os,shutil,subprocess,tempfile,time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; L=json.load(open(R+'tests/rnd.json')); a,n=int(sys.argv[1]),int(sys.argv[2]); T0=time.time()
for i,m in enumerate(L):
    if i%n!=a-1: continue
    if time.time()-T0>3900: print('시간',i,flush=True); continue
    d=tempfile.mkdtemp()+'/'
    for x in ('src','dist','tests','tools','docs','package.json','README.md','AI-GUIDE.md','example.yaml'): (shutil.copytree if os.path.isdir(R+x) else shutil.copy)(R+x,d+x)
    os.symlink(R+'node_modules',d+'node_modules'); s=open(d+m['f']).read(); assert s.count(m['a'])==1; open(d+m['f'],'w').write(s.replace(m['a'],m['b'])); c=None
    if subprocess.run(['node','src/build.mjs'],cwd=d,capture_output=True).returncode: print('빌드안됨',i,flush=True); continue
    for t in m['t']:
        r=subprocess.run(['python3',t+'.py'],cwd=d+'tests',capture_output=True,text=True,timeout=None,env={**os.environ,'H3D_ART':'/tmp/art'+str(a)})
        if r.returncode or '실패 [\'' in r.stdout: c=t; break
    print('잡음' if c else '놓침',i,m['f'],m['l'],c or ','.join(m['t']),'|',m['a'][35:65].replace('\n',' '),'→',m['b'][40:55].replace('\n',' '),flush=True); shutil.rmtree(d,True)
