"""릴리즈에 파일을 붙이는 작업(.github/workflows/release.yml)을 가짜 gh와 가짜 저장소로 실제 실행"""
import yaml,subprocess,os,json,tempfile,shutil,sys,hashlib
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=open(R+'/.github/workflows/release.yml').read(); Y=yaml.safe_load(T); J=Y['jobs']['attach']; RUN=J['steps'][0]['run']; bad=[]
def ok(n,c,x=''):
    print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[-700:]); c or bad.append(n)
GH='''#!/usr/bin/env python3
import sys,os,json,hashlib
P=os.environ['STORE'];S=json.load(open(P+'/s.json'));A=sys.argv[1:];M='home-dashboard-3d.js';F=os.environ.get('FAIL','')
def save(): json.dump(S,open(P+'/s.json','w'))
S['log'].append(' '.join(A[:4]));save()
if A[:2]==['release','view']: print('\\n'.join(S['a']));sys.exit()
if A[:2]==['release','upload']:
    f=A[3]
    if F==f or (F=='main' and f==M): sys.exit(1)
    if f in S['a'] and '--clobber' not in A: sys.exit(1)
    b=open(f,'rb').read(); b=b+b'x' if F=='corrupt' and f==M else b; S['a'][f]='sha256:'+hashlib.sha256(b).hexdigest(); S['seen'].append(sorted(S['a']));save();sys.exit()
if A[:2]==['release','delete-asset']:
    if A[3] not in S['a']: sys.exit(1)
    del S['a'][A[3]];S['seen'].append(sorted(S['a']));save();sys.exit()
if A[0]=='api': print('\\n'.join(f'{d} {n}' for n,d in S['a'].items()));sys.exit()
sys.exit(9)
'''
def go(tag='v9.9.9',ver='9.9.9',fail='',have={},extra=None,tags=('v9.9.9',)):
    d=tempfile.mkdtemp(); g=d+'/repo'; os.makedirs(g+'/dist'); [shutil.copy(R+'/dist/'+f,g+'/dist') for f in os.listdir(R+'/dist')]
    json.dump({'version':ver},open(g+'/package.json','w')); extra and open(g+'/dist/'+extra,'w').write('x')
    q=lambda *a: subprocess.run(['git','-C',g,'-c','user.name=t','-c','user.email=t@t',*a],check=True,capture_output=True); q('init','-q'); q('add','-A'); q('commit','-qm','t'); [q('tag',t) for t in tags]
    os.makedirs(d+'/bin'); open(d+'/bin/gh','w').write(GH); os.chmod(d+'/bin/gh',0o755); json.dump({'a':dict(have),'log':[],'seen':[]},open(d+'/s.json','w')); w=d+'/w'; os.makedirs(w)
    r=subprocess.run(['bash','--noprofile','--norc','-eo','pipefail','-c',RUN],cwd=w,capture_output=True,text=True,env={'PATH':d+'/bin:'+os.environ['PATH'],'HOME':d,'STORE':d,'FAIL':fail,'TAG':tag,'GH_REPO':'a/b','GH_TOKEN':'x','SOURCE':g,'GITHUB_STEP_SUMMARY':d+'/sum'})
    s=json.load(open(d+'/s.json')); s['code']=r.returncode; s['out']=r.stdout+r.stderr; s['pwn']=os.path.exists(w+'/pwn') or os.path.exists(d+'/pwn'); shutil.rmtree(d); return s
M='home-dashboard-3d.js'; ALL=sorted(os.listdir(R+'/dist'))
whole=lambda s: all(M not in x or x==ALL for x in s['seen'])   # 본체가 보이는 순간에는 늘 전부 있어야 함
s=go(); ok('모두 붙음',s['code']==0 and sorted(s['a'])==ALL,s['out']); ok('본체가 보일 때는 늘 전부 있음',whole(s),s['seen'])
s=go(have={f:'sha256:old' for f in ALL}); ok('다시 실행해도 일부만 있는 순간이 없음',s['code']==0 and whole(s) and 'sha256:old' not in s['a'].values(),s['seen'])
for f in ('main','corrupt',[x for x in ALL if x!=M][-1]): s=go(fail=f); ok(f'실패({f})하면 모두 떼고 알림',s['code']!=0 and not s['a'] and '되돌렸습니다' in s['out'],s)
s=go(have={'home-dashboard-3d.zip':'sha256:z'}); ok('모르는 첨부 파일이 있으면 본체를 붙이지 않음',s['code']!=0 and M not in s['a'],s)
s=go(ver='9.9.8'); ok('버전을 안 올렸으면 멈춤',s['code']!=0 and not s['seen'],s['out'])
s=go(extra='secret.txt'); ok('dist에 다른 파일이 있으면 멈춤',s['code']!=0 and not s['seen'],s['out'])
for t in ('$(touch pwn)','v1.0.0;touch pwn','v1.0.0\ntouch pwn','--help','../../x','main',''): s=go(tag=t); ok('이상한 태그 '+repr(t),s['code']!=0 and not s['seen'] and not s['pwn'],s['out'])
ok('다른 코드를 안 씀','uses:' not in T and not __import__('re').search(r'\b(npm|npx|curl|wget|node|pip3?|python3?|eval|source)\b',RUN))
ok('셸에 값을 직접 끼워 넣지 않음','${{' not in RUN); ok('권한은 릴리즈 하나뿐',Y['permissions']=={} and J['permissions']=={'contents':'write'})
ok('외부 사람이 시작할 수 없음',sorted(Y[True])==['release','workflow_dispatch'] and Y[True]['release']=={'types':['published']}); ok('붙일 파일은 정해진 여섯 개',len(ALL)==6 and all(f.endswith('.js') for f in ALL),ALL)
print('실패',bad); sys.exit(bool(bad))
