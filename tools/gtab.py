import json,re,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
s=open(R+'src/assets.js').read(); it=[json.loads(l.rstrip(',')) for l in s[s.index('ITEMS = [')+9:s.index('\n];')].strip().split('\n')]; LK=json.loads(re.search(r'LINK = (.*);',s)[1])
f=lambda v:json.dumps(v,ensure_ascii=False) if isinstance(v,(str,bool)) else '['+', '.join(map(f,v))+']' if isinstance(v,list) else str(v)
o=[];g0=None
for g,k,n,d,b,nat,pal,*h in it:
    if h: continue
    if g!=g0: o.append(f'\n### {g}\n\n| 이름 | 설정 | 기본 크기 폭×깊이×높이 (m) | 연결 |\n|---|---|---|---|'); g0=g
    K=k.split('#')[0]; o.append(f"| {n} | `{{{', '.join([f'k: {K}']+[f'{a}: {f(v)}' for a,v in d.items()])}}}` | {b[3]-b[0]:.2f}×{b[5]-b[2]:.2f}×{b[4]-b[1]:.2f} | {', '.join(LK.get(K,[]))} |")
G=R+'AI-GUIDE.md'; t=open(G).read(); i=t.index('### 소파·의자'); j=t.index('## devices'); tail='\n'.join(o).strip()
t=t[:i]+tail+'\n\n'+t[j:] if '### 기본 도형' in t[i:j] else t
open(G,'w').write(t); print(len([1 for x in it if len(x)<8]),'종 표')
