"""화면 색: 밝은 테마로 카드가 읽히는지, 고르면 미리보기가 바로 바뀌는지, 안 보이는 글자색 막기, HA 테마 따르기, 처음으로, 저장, 틀린 값"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
def lum(c): v=[x/255 for x in c]; v=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in v]; return .2126*v[0]+.7152*v[1]+.0722*v[2]
def con(a,b): x,y=lum(a),lum(b); return (max(x,y)+.05)/(min(x,y)+.05)
N=lambda s: [int(float(v)) for v in re.findall(r'[\d.]+',s)[:3]]
hx=lambda h: [int(h[i:i+2],16) for i in(1,3,5)]
VAR="([e,L])=>{const c=getComputedStyle(eval(e));return Object.fromEntries(L.map(k=>[k,c.getPropertyValue(k).trim()]))}"
with sync_playwright() as pw:
    c=json.load(open('/tmp/made.json')); c['theme']={'preset':'light'}
    MK="c=>{document.body.innerHTML='';const e=document.createElement('home-dashboard-3d');e.setConfig(c);const S=JSON.parse(JSON.stringify(H.states));for(const k in S)if(k.startsWith('light.'))S[k].state='on';e.hass={...H,states:S};document.body.append(e);window.cd=e}"
    for sz,n in (((1280,760),'d'),((390,800),'m')):
        nm={'d':'넓은 화면','m':'폰'}[n]; b,p=page(pw,*sz); p.set_default_timeout(9000); p.evaluate(MK,c); p.wait_for_function('cd.v&&cd.v.up',timeout=120000); p.wait_for_timeout(800); v=p.evaluate(VAR,['cd.v',['--l','--p2','--tx','--txc','--sf']]); ok(nm+' 밝은 색: 흰 패널에 짙은 글자',N(v['--p2'])==[255,255,255] and con(N(v['--l']),N(v['--p2']))>7 and con(N(v['--txc']),N(v['--sf']))>7,v)
        p.locator('.nav button').nth(1).click(); p.wait_for_timeout(900); p.screenshot(path=f'/tmp/u_{n}1.png'); q=p.evaluate("()=>[...cd.v.bd.querySelectorAll('.cl')].map(b=>b.textContent)"); R=c['rooms'][0]['id']; L=[v['n'] for v in c['devices'] if v['r']==R]; ok(nm+': 거실을 누르면 거실의 기기만 모두 나옴',p.locator('.nav button').nth(1).text_content()=='거실' and len(q)==len(L)==7 and all(x.startswith(n0) for x,n0 in zip(q,L)),q)
        p.locator('.pn .cl').filter(has_text='보일러').first.click(position={'x':60,'y':20}); p.wait_for_timeout(700); r=p.evaluate("(()=>{const P=cd.v.S.querySelector('.pp');if(!P)return null;const h=getComputedStyle(P);return [P.textContent.slice(0,80),h.color,P.getBoundingClientRect().height]})()"); ok(nm+': 보일러를 누르면 기기 창이 짙은 글자로 열림',r and '보일러' in r[0] and '23' in r[0] and con(N(r[1]),[255,255,255])>4.5 and r[2]>100,r); p.screenshot(path=f'/tmp/u_{n}2.png')
        if n=='d': p.evaluate('cd.v.popEnd()'); p.evaluate("cd.v.goTab('temp')"); p.wait_for_timeout(900); p.screenshot(path='/tmp/u_d3.png')
        b.close()
    b,p=page(pw,1280,800); del c['theme']; p.set_default_timeout(9000); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_function('ed.sd.textContent.length>5'); p.wait_for_timeout(500); T(p,'색'); p.wait_for_function('ed.v3&&ed.v3.v&&ed.v3.v.up',timeout=120000); p.evaluate('window.v0=ed.v3.v'); PV=lambda *L: p.evaluate(VAR,['ed.v3.v',list(L)])
    p.get_by_role('button',name='크림색').click(); p.wait_for_timeout(1200); p.screenshot(path='/tmp/u_e.png'); v=PV('--p2','--l'); ok('크림색: 3D를 다시 만들지 않고 색만 바로 바뀜',p.evaluate('v0===ed.v3.v') and D(p)['theme']=={'preset':'cream'} and N(v['--p2'])==hx('#fbf6ee') and N(v['--l'])==hx('#372b21'),(v,D(p)['theme']))
    q=p.locator('input[aria-label="글자"]'); q.evaluate("e=>{e.value='#fdf8f0';e.dispatchEvent(new Event('change'))}"); p.wait_for_timeout(1200); r=p.locator('p.er').all_text_contents(); v=PV('--l','--p2'); ok('안 보이는 글자색을 고르면 알려 주고 읽히는 색으로 보여 줌',any('글자색' in x for x in r) and D(p)['theme'].get('tx')=='#fdf8f0' and con(N(v['--l']),N(v['--p2']))>4.5,(r,v))
    p.evaluate("()=>{const s=document.documentElement.style;s.setProperty('--card-background-color','#102a43');s.setProperty('--primary-text-color','#f0f4f8')}"); p.get_by_role('button',name='HA 테마 따르기').click(); p.wait_for_timeout(1000); v=PV('--p2','--l'); ok('HA 테마 따르기: 고른 색을 지우고 HA의 색을 씀',D(p)['theme']=={'preset':'ha'} and N(v['--p2'])==hx('#102a43') and N(v['--l'])==hx('#f0f4f8'),(D(p)['theme'],v))
    p.get_by_role('button',name='모두 처음으로').click(); p.wait_for_timeout(900); r=p.evaluate("ed.v3.v.getAttribute('style')"); ok('모두 처음으로: 테마가 지워지고 화면도 기본색',D(p).get('theme') is None and not re.search(r'--(p2|l|tx|bg)\b',r or ''),r)
    p.get_by_role('button',name='크림색').click(); T(p,'가구'); p.wait_for_timeout(200); r=p.evaluate('[!!ed.v3&&!ed.sp3]'); ok('다른 탭으로 가면 도면이 다시 보임',r==[False],r); p.get_by_role('button',name='완료',exact=True).click(); p.wait_for_timeout(200); ok('고른 색이 저장됨',p.evaluate('out.length')==1 and p.evaluate('out.at(-1).theme')=={'preset':'cream'},p.evaluate('out.at(-1).theme'))
    A="""async(t)=>{ed.setConfig({type:'x',rooms:[],devices:[]});window.confirm=()=>true;const d=ed.shadowRoot.querySelector('details.ai');d.open=true;d.querySelector('textarea').value=JSON.stringify(t);d.querySelector('button.ap').click();await new Promise(r=>setTimeout(r,500));return [ed.c.theme,ed.shadowRoot.querySelector('details.ai p[role=status]').textContent,document.querySelectorAll('img').length]}"""
    r=p.evaluate(A,{**c,'theme':{'bg':'red;}</style><img src=x onerror=alert(1)>','ac':'#ff00aa','preset':'__proto__','x':1,'opacity':'9'}}); ok('붙여 넣은 색에서 틀린 값만 빼고 알려 줌',r[0]=={'ac':'#ff00aa','opacity':9} and all(w in r[1] for w in('bg','preset')) and r[2]==0,r); b.close()
    b,p=page(pw,800,600); q=[]; p.on('request',lambda r:q.append(r.url)); p.evaluate(MK,{**c,'theme':{'bg':'url(https://evil.example/x)','preset':'constructor','tx':{'a':1},'opacity':1e9}}); p.wait_for_function('cd.v&&cd.v.up',timeout=120000); r=p.evaluate("cd.v.getAttribute('style')||''"); ok('YAML의 틀린 색은 화면에 닿지 않고 카드는 뜸','evil' not in r and '--p2' not in r and '--tx' not in r and not [u for u in q if 'evil' in u],r); b.close()
E_=[e for e in ERR if 'parallel' not in e and '테마의 bg 값이 틀려' not in e]; ok('콘솔 오류 없음',not E_,E_[:4])
print('실패',bad); sys.exit(bool(bad))
