import re,sys
import os
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/dist/"
s=open(K+'home-dashboard-3d.js').read()
# el(...) 세 번째 인자
def args(i):
    d=0;q=None;a=[];c='';st=[]
    while i<len(s):
        ch=s[i]
        if q:
            c+=ch
            if ch=='\\': c+=s[i+1]; i+=1
            elif q=='`' and s[i:i+2]=='${': st.append((q,d)); q=None; d+=1; c+='{'; i+=1
            elif ch==q: q=None
        else:
            if ch in '\'"`': q=ch;c+=ch
            elif ch in '([{': d+=1;c+=ch
            elif ch in ')]}':
                if d==0: a.append(c);return a
                d-=1;c+=ch
                if ch=='}' and st and st[-1][1]==d: q=st.pop()[0]
            elif ch==',' and d==0: a.append(c);c=''
            else: c+=ch
        i+=1
for m in re.finditer(r'(?<![\w.$])el\(',s):
    a=args(m.end())
    if a and len(a)>2:
        t=a[2].strip()
        if re.fullmatch(r"'[^']*'",t): continue
        ex=re.findall(r'\$\{((?:[^{}]|\{[^{}]*\})*)\}',t) if '`' in t else [t]
        bad=[e for e in ex if not re.match(r"\s*(esc|icon|Math|wi)\(",e)]
        if bad: print(s[:m.start()].count('\n')+1,'el',bad)
for m in re.finditer(r'\.innerHTML\s*\+?=\s*|insertAdjacentHTML\([^,]*,',s):
    j=m.end();t=args(j) 
    t=s[j:j+1500].split(';')[0]
    ex=re.findall(r'\$\{((?:[^{}`]|\{[^{}]*\})*)\}',t); bad=[e for e in ex if not re.match(r"\s*(esc|icon|Math|wi)\(",e)]
    if bad: print(s[:m.start()].count('\n')+1,'in',bad)
    elif not ex and not re.match(r"[`']|icon\(|esc\(",t): print(s[:m.start()].count('\n')+1,'in0',t[:120])
