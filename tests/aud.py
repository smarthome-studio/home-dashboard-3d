"""이름이나 상태가 태그로 화면에 들어갈 길이 없는지 배포 파일을 훑어봄 (브라우저 없음). names.mjs는 문법 나무로, 여기는 글자로 따로 봄"""
import re,sys,os,subprocess
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:600]); c or bad.append(n)
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; K=os.environ.get('DIST') or R+'dist/'
def args(s,i):
    """괄호 바로 뒤 i부터 인자를 나눔. 글자, 끼워 넣은 값, 정규식 앞의 괄호까지 셈"""
    d=0;q=None;a=[];c='';st=[]
    while i<len(s):
        ch=s[i]
        if q:
            c+=ch
            if ch=='\\': c+=s[i+1]; i+=1
            elif q=='`' and s[i:i+2]=='${': st.append((q,d)); q=None; d+=1; c+='{'; i+=1
            elif ch==q: q=None
        elif ch in '\'"`': q=ch;c+=ch
        elif ch in '([{': d+=1;c+=ch
        elif ch in ')]}':
            if d==0: a.append(c);return a
            d-=1;c+=ch
            if ch=='}' and st and st[-1][1]==d: q=st.pop()[0]
        elif ch==',' and d==0: a.append(c);c=''
        else: c+=ch
        i+=1
    return a
TAG=re.compile(r'</?[a-z][a-z0-9-]*[\s>/]')
for f in ('home-dashboard-3d.js','home-dashboard-3d-editor.js'):
    s=open(K+f).read(); ln=lambda i:s[:i].count('\n')+1
    L=[(ln(m.start()),s[max(0,m.start()-60):m.end()+20]) for m in re.finditer(r'\.(innerHTML|outerHTML|srcdoc)\s*\+?=(?!=)|insertAdjacentHTML\(|createContextualFragment\(|DOMParser|document\.write|setHTMLUnsafe',s)]
    ok(f+': 태그를 넣는 곳은 put 하나뿐',len(L)==1 and 'v instanceof Tags' in L[0][1],L)
    L=[(ln(m.start()),m[0]) for m in re.finditer(r'(?<![\w.$])(eval|new Function)\s*\(|javascript:|set(Timeout|Interval)\(\s*[\'"`]',s)]; ok(f+': 글자를 코드로 실행하는 곳 없음',not L,L)
    n=0;L=[]
    for fn in ('el','h\\$','put'):
        for m in re.finditer(r'(?<![\w.$])'+fn+r'\(',s):
            a=args(s,m.end()); k=1 if fn=='put' else 2
            if len(a)<=k: continue
            n+=1; t=a[k].strip()
            # $h`...` 안은 값이 저절로 글자로 바뀜. $h 없이 태그가 든 글자를 넘기면 잘못
            for q in re.finditer(r'(\$h)?`([^`]*)`|\'([^\'\\]*)\'',t):
                if not q[1] and TAG.search(q[2] or q[3] or '') and '$h`' not in t[:q.start()]: L.append((ln(m.start()),t[:120]))
    ok(f+f': 화면 조각을 만드는 곳마다 태그는 $h로만 넘김',n>50 and not L,(n,L[:5]))
# 하나뿐인 길이 정말 막는지: 배포 파일의 것을 꺼내 돌려 봄
s=open(K+'home-dashboard-3d.js').read(); i=s.index('class Tags {'); j=s.index('\n',s.index('const put = ',i)); js=s[i:j]+r'''
const X='"><img src=x onerror=1>\'&',e={},r=[]; const T=(n,c)=>{if(!c)r.push(n)};
T('값',!/[<>"']/.test($h`${X}`.s)); T('속성',$h`<a b="${X}">`.s.split('"').length===3); T('목록',!/<img/.test($h`${[X,$h`<b>${X}</b>`]}`.s)&&/<b>/.test($h`${[$h`<b>1</b>`]}`.s)); T('흉내',!/<img/.test($h`${{s:X,toString(){return X}}}`.s)); T('아이콘',!/<img/.test(icon(X,X).s));
put(e,X); T('put 글자',e.textContent===X&&e.innerHTML===undefined); put(e,{s:X}); T('put 흉내',e.innerHTML===undefined); put(e,$h`<b>1</b>`); T('put 태그',e.innerHTML==='<b>1</b>'); let t=0; try{$h`<b></b>`+X}catch{t=1} T('이어 붙이기',t); console.log(JSON.stringify(r));'''
r=subprocess.run(['node','--input-type=module','-e',js],capture_output=True,text=True); ok('$h와 put: 어떤 값도 태그가 되지 않음',r.stdout.strip()=='[]',r.stdout+r.stderr[-400:])
print('실패',bad); sys.exit(bool(bad))
