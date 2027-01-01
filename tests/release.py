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
    b=open(f,'rb').read(); b=b+b'x' if (F=='corrupt' and f==M) or F=='bad:'+f else b; S['a'][f]='sha256:'+hashlib.sha256(b).hexdigest(); S['seen'].append(sorted(S['a']));save();sys.exit()
if A[:2]==['release','delete-asset']:
    if A[3] not in S['a']: sys.exit(1)
    del S['a'][A[3]];S['seen'].append(sorted(S['a']));save();sys.exit()
if A[0]=='api': print('\\n'.join(f'{d} {n}' for n,d in S['a'].items()));sys.exit()
sys.exit(9)
'''
def go(tag='v9.9.9',ver='9.9.9',fail='',have={},extra=None,tags=('v9.9.9',),sha=None,move=False,drop=None):
    d=tempfile.mkdtemp(); g=d+'/repo'; os.makedirs(g+'/dist'); [shutil.copy(R+'/dist/'+f,g+'/dist') for f in os.listdir(R+'/dist')]
    json.dump({'version':ver},open(g+'/package.json','w')); extra and open(g+'/dist/'+extra,'w').write('x'); drop and os.remove(g+'/dist/'+drop)
    q=lambda *a: subprocess.run(['git','-C',g,'-c','user.name=t','-c','user.email=t@t',*a],check=True,capture_output=True); q('init','-q'); q('add','-A'); q('commit','-qm','t'); [q('tag',t) for t in tags]; at=q('rev-parse','HEAD').stdout.decode().strip()
    if move=='annotated': q('tag','-d',tags[0]); q('tag','-a',tags[0],'-m','t')
    elif move: open(g+'/dist/home-dashboard-3d.js','a').write('//'); q('commit','-qam','m'); q('tag','-f',tags[0])  # 확인한 뒤에 태그가 옮겨짐
    os.makedirs(d+'/bin'); open(d+'/bin/gh','w').write(GH); os.chmod(d+'/bin/gh',0o755); json.dump({'a':dict(have),'log':[],'seen':[]},open(d+'/s.json','w')); w=d+'/w'; os.makedirs(w)
    r=subprocess.run(['bash','--noprofile','--norc','-eo','pipefail','-c',RUN],cwd=w,capture_output=True,text=True,env={'PATH':d+'/bin:'+os.environ['PATH'],'HOME':d,'STORE':d,'FAIL':fail,'TAG':tag,'SHA':at if sha is None else sha,'GH_REPO':'a/b','GH_TOKEN':'x','SOURCE':g,'GITHUB_STEP_SUMMARY':d+'/sum'})
    s=json.load(open(d+'/s.json')); s['code']=r.returncode; s['out']=r.stdout+r.stderr; s['pwn']=os.path.exists(w+'/pwn') or os.path.exists(d+'/pwn'); shutil.rmtree(d); return s
M='home-dashboard-3d.js'; ALL=sorted(os.listdir(R+'/dist'))
whole=lambda s: all(M not in x or x==ALL for x in s['seen'])   # 본체가 보이는 순간에는 늘 전부 있어야 함
s=go(); ok('모두 붙음',s['code']==0 and sorted(s['a'])==ALL,s['out']); ok('본체가 보일 때는 늘 전부 있음',whole(s),s['seen'])
s=go(have={f:'sha256:old' for f in ALL}); ok('다시 실행해도 일부만 있는 순간이 없음',s['code']==0 and whole(s) and 'sha256:old' not in s['a'].values(),s['seen'])
for f in ('main','corrupt',[x for x in ALL if x!=M][-1]): s=go(fail=f); ok(f'실패({f})하면 모두 떼고 알림',s['code']!=0 and not s['a'] and '되돌렸습니다' in s['out'],s)
X=[x for x in ALL if x!=M][0]; s=go(fail='bad:'+X); ok('나머지 파일이 틀리게 올라가면 본체를 한 번도 붙이지 않음',s['code']!=0 and not s['a'] and not any(M in x for x in s['seen']),s)
s=go(have={M:'sha256:o','home-dashboard-3d.zip':'sha256:z'}); ok('모르는 파일이 있으면 붙어 있던 것도 건드리지 않고 이름을 알려 줌',s['code']!=0 and not s['seen'] and 'home-dashboard-3d.zip' in s['out'],s)
s=go(have={'home-dashboard-3d.zip':'sha256:z'}); ok('모르는 첨부 파일이 있으면 본체를 붙이지 않음',s['code']!=0 and M not in s['a'],s)
s=go(ver='9.9.8'); ok('버전을 안 올렸으면 멈춤',s['code']!=0 and not s['seen'],s['out'])
for x in ('home-dashboard-3d-extra.js','a b.js'): s=go(extra=x); ok(f'정해진 일곱 개 말고 js가 더 있으면 멈춤 {x!r}',s['code']!=0 and not s['seen'] and '일곱 개' in s['out'],s['out'])
for x in ALL: s=go(drop=x); ok('하나라도 빠지면 멈춤 '+x,s['code']!=0 and not s['seen'],s['out'])
s=go(move=True); ok('확인한 뒤 태그가 옮겨졌으면 멈춤',s['code']!=0 and not s['seen'] and '옮겨졌습니다' in s['out'],s['out']); s=go(move='annotated'); ok('설명이 든 태그도 붙음',s['code']==0 and sorted(s['a'])==ALL,s['out'])
for x in ('','main','v9.9.9','0'*40,'a'*39,'$(touch pwn)'): s=go(sha=x); ok('이상한 커밋 번호 '+repr(x),s['code']!=0 and not s['seen'] and not s['pwn'],s['out'])
s=go(extra='secret.txt'); ok('dist에 다른 파일이 있으면 멈춤',s['code']!=0 and not s['seen'],s['out'])
for t in ('$(touch pwn)','v1.0.0;touch pwn','v1.0.0\ntouch pwn','--help','../../x','main',''): s=go(tag=t); ok('이상한 태그 '+repr(t),s['code']!=0 and not s['seen'] and not s['pwn'],s['out'])
V=Y['jobs']['verify']; VS=V['steps']; VR='\n'.join(q['run'] for q in VS)
def ver(case):  # 태그가 main의 코드인지, dist가 src와 같은지. npm은 흉내(설치는 넘기고, build는 src를 dist로 복사)
    d=tempfile.mkdtemp(); g=d+'/repo'; os.makedirs(g+'/dist'); os.makedirs(g+'/src'); q=lambda *a: subprocess.run(['git','-C',g,'-c','user.name=t','-c','user.email=t@t',*a],check=True,capture_output=True)
    w=lambda p,x: open(g+'/'+p,'w').write(x); w('src/a.js','1'); w('dist/a.js','1' if case!='dist' else '2'); q('init','-q','-b','main'); q('add','-A'); q('commit','-qm','a')
    if case=='branch': q('checkout','-qb','dev'); w('src/a.js','3'); w('dist/a.js','3'); q('commit','-qam','b')
    q('tag','v9.9.9')
    if case=='later': w('src/a.js','4'); w('dist/a.js','4'); q('commit','-qam','c')
    if case=='main 없음': q('branch','-m','main','old')
    os.makedirs(d+'/bin'); open(d+'/bin/npm','w').write('#!/bin/sh\n[ "$1" = run ] && cp src/a.js dist/a.js; exit 0\n'); os.chmod(d+'/bin/npm',0o755); os.makedirs(d+'/w')
    at=q('rev-parse','v9.9.9^{commit}').stdout.decode().strip(); out='';sha=''
    for i,z in enumerate(VS):  # GitHub처럼 단계마다 셸과 GITHUB_OUTPUT을 따로 줌. 앞 단계가 실패하면 멈춤
        o=d+f'/out{i}'; open(o,'w').close(); r=subprocess.run(['bash','--noprofile','--norc','-eo','pipefail','-c',z['run']],cwd=d+'/w',capture_output=True,text=True,env={'PATH':d+'/bin:'+os.environ['PATH'],'HOME':d,'TAG':'v9.9.9' if case!='태그' else '--help','SOURCE':'file://'+g,'SHA':sha,'GITHUB_OUTPUT':o}); out+=r.stdout+r.stderr
        if r.returncode: break
        if z.get('id')=='pin': sha=dict(l.split('=',1) for l in open(o).read().split())['sha']
    shutil.rmtree(d); return r.returncode,out,sha==at
for c in ('그대로','later'): x=ver(c); ok('main에 있는 태그는 통과하고 그 커밋을 넘김 '+c,x[0]==0 and x[2],x)
for c in ('branch','dist','main 없음','태그'): x=ver(c); ok('붙이지 않고 멈춤 '+c,x[0]!=0,x)
ok('확인하는 작업에는 권한이 없고, 통과해야 붙임',V['permissions']=={} and J['needs']==['verify','tested'] and 'token' not in str(V).lower() and '${{' not in VR)
ok('커밋 번호는 저장소의 코드를 돌리기 전 단계에서 정하고 그대로 넘김',VS[0]['id']=='pin' and 'npm' not in VS[0]['run'] and 'GITHUB_OUTPUT' not in VS[1]['run'] and V['outputs']=={'sha':'${{ steps.pin.outputs.sha }}'} and VS[1]['env']['SHA']=='${{ steps.pin.outputs.sha }}' and J['steps'][0]['env']['SHA']=='${{ needs.verify.outputs.sha }}')
Q=Y['jobs']['tested']; QS=Q['steps'][0]
def tst(first,then=None,force='false',sha='a'*40):  # 시험 결과: [(번호,계기,상태,결과)]. then은 기다린 뒤의 결과
    d=tempfile.mkdtemp(); os.makedirs(d+'/bin'); json.dump({'now':first,'then':then,'log':[]},open(d+'/s.json','w'))
    open(d+'/bin/gh','w').write('''#!/usr/bin/env python3
import sys,os,json,subprocess
P=os.environ['STORE']+'/s.json';S=json.load(open(P));A=sys.argv[1:];S['log'].append(A[:3])
if A[:2]==['run','watch']: S['now']=S['then'];json.dump(S,open(P,'w'));sys.exit(1)
json.dump(S,open(P,'w'));assert A[0]=='api' and 'head_sha='+'a'*40 in A[1]
D={'workflow_runs':[dict(zip(('id','event','status','conclusion'),x)) for x in S['now']]}
sys.exit(subprocess.run(['jq','-r',A[3]],input=json.dumps(D),text=True).returncode)
'''); os.chmod(d+'/bin/gh',0o755)
    x=subprocess.run(['bash','--noprofile','--norc','-eo','pipefail','-c',QS['run']],capture_output=True,text=True,env={'PATH':d+'/bin:'+os.environ['PATH'],'STORE':d,'SHA':sha,'FORCE':force,'GH_REPO':'a/b'}); L=json.load(open(d+'/s.json'))['log']; shutil.rmtree(d); return x.returncode,['run','watch'] in [q[:2] for q in L],x.stdout+x.stderr
OKR=(1,'push','completed','success'); NO=(2,'push','completed','failure'); RUNG=(3,'push','in_progress',None)
for n,a,want in (('통과',[OKR],0),('실패했다가 다시 돌려 통과',[NO,OKR],0),('실패',[NO],1),('취소',[(2,'push','completed','cancelled')],1),('돌린 적 없음',[],1),('풀 리퀘스트의 시험만 통과',[(1,'pull_request','completed','success')],1)): x=tst(a); ok('시험 '+n,(x[0]!=0)==bool(want) and not x[1],x)
x=tst([RUNG],[OKR]); ok('도는 중이면 기다렸다가 통과하면 붙임',x[0]==0 and x[1],x); x=tst([RUNG],[NO]); ok('기다렸는데 실패하면 멈추고, 억지로 붙이는 법을 알려 줌',x[0]!=0 and x[1] and 'force' in x[2],x)
x=tst([NO],force='true'); ok('force를 켜면 실패했어도 붙임',x[0]==0 and '보지 않고' in x[2],x); x=tst([NO],force=''); ok('릴리즈로 시작했을 때는 force가 아님',x[0]!=0,x); ok('이상한 커밋 번호면 멈춤',tst([OKR],sha='x')[0]!=0)
ok('시험을 확인하는 작업은 읽기만 하고, 저장소의 코드를 받지 않음',Q['permissions']=={'actions':'read'} and Q['needs']=='verify' and '${{' not in QS['run'] and 'git' not in QS['run'].replace('github',''),QS['run'][:50])
ok('다른 코드를 안 씀','uses:' not in T and not __import__('re').search(r'\b(npm|npx|curl|wget|node|pip3?|python3?|eval|source)\b',RUN))
ok('셸에 값을 직접 끼워 넣지 않음','${{' not in RUN); ok('권한은 릴리즈 하나뿐',Y['permissions']=={} and J['permissions']=={'contents':'write'})
ok('외부 사람이 시작할 수 없음',sorted(Y[True])==['release','workflow_dispatch'] and Y[True]['release']=={'types':['published']}); ok('붙일 파일은 정해진 일곱 개',len(ALL)==7 and all(f.endswith('.js') for f in ALL),ALL)
print('실패',bad); sys.exit(bool(bad))
