import json,re,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
s=open(R+'src/assets.js').read(); it=[json.loads(l.rstrip(',')) for l in s[s.index('ITEMS = [')+9:s.index('\n];')].strip().split('\n')]; LK=json.loads(re.search(r'LINK = (.*);',s)[1])
f=lambda v:json.dumps(v,ensure_ascii=False) if isinstance(v,(str,bool)) else '['+', '.join(map(f,v))+']' if isinstance(v,list) else str(v)
o=[];g0=None
# 종류(색·모양)는 줄로 늘어놓지 않고, 기본형에 더 쓸 수 있는 속성과 값으로 모음
VR={}
for x in it:
    if len(x)>8: VR.setdefault(x[8],[]).append(x[3])
def more(k,d):
    m={}
    for v in VR.get(k,[]):
        for a,q in v.items():
            if q!=d.get(a) and a not in('w','d','h','gy','y') and q not in m.setdefault(a,[]): m[a].append(q)
    return ', '.join(f"`{a}: {' / '.join(f(q) for q in L[:4])}`" for a,L in m.items() if L)
for g,k,n,d,b,nat,pal,*h in it:
    if h: continue
    if g!=g0: o.append(f'\n### {g}\n\n| 이름 | 설정 | 기본 크기 폭×깊이×높이 (m) | 연결 | 더 쓸 수 있는 속성 |\n|---|---|---|---|---|'); g0=g
    K=k.split('#')[0]; o.append(f"| {n} | `{{{', '.join([f'k: {K}']+[f'{a}: {f(v)}' for a,v in d.items()])}}}` | {b[3]-b[0]:.2f}×{b[5]-b[2]:.2f}×{b[4]-b[1]:.2f} | {', '.join(LK.get(K,[]))} | {more(k,d)} |")
G=R+'AI-GUIDE.md'; t=open(G).read(); assert t.count('### 소파·의자')==1 and t.count('\n## devices')==1,'AI-GUIDE.md에 표를 넣을 자리가 하나가 아님'; i=t.index('### 소파·의자'); j=t.index('## devices'); tail='\n'.join(o).strip()
t=t[:i]+tail+'\n\n'+t[j:] if '### 기본 도형' in t[i:j] else t
open(G,'w').write(t); print(len([1 for x in it if len(x)<8]),'종 표')
