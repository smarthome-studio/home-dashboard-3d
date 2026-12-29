from et import *
with sync_playwright() as pw:
    c=json.load(open('/tmp/made.json')); c['theme']={'preset':'light'}
    MK="c=>{document.body.innerHTML='';const e=document.createElement('home-dashboard-3d');e.setConfig(c);const S=JSON.parse(JSON.stringify(H.states));for(const k in S)if(k.startsWith('light.'))S[k].state='on';e.hass={...H,states:S};document.body.append(e);window.cd=e}"
    for sz,n in (((1280,760),'d'),((390,800),'m')):
        b,p=page(pw,*sz); p.evaluate(MK,c); p.wait_for_function('cd.v&&cd.v.up',timeout=120000); p.wait_for_timeout(1500); p.locator('.nav button').nth(1).click(); p.wait_for_timeout(1500); p.screenshot(path=f'/tmp/u_{n}1.png')
        for i in range(12):
            q=p.locator('.pn .cl .tp, .pn .cl').nth(i)
            if q.count() and '보일러' in (q.text_content() or ''): q.click(position={'x':60,'y':20}); break
        p.wait_for_timeout(700); p.screenshot(path=f'/tmp/u_{n}2.png')
        if n=='d': p.keyboard.press('Escape'); p.evaluate("cd.v.goTab('temp')"); p.wait_for_timeout(900); p.screenshot(path='/tmp/u_d3.png')
        b.close()
    b,p=page(pw,1280,800); del c['theme']; p.set_default_timeout(9000); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_function('ed.sd.textContent.length>5'); p.wait_for_timeout(500); T(p,'색'); p.wait_for_function('ed.v3&&ed.v3.v&&ed.v3.v.up',timeout=120000); p.evaluate('window.v0=ed.v3.v'); p.get_by_role('button',name='크림색').click(); p.wait_for_timeout(1200); p.screenshot(path='/tmp/u_e.png'); print('미리보기 유지',p.evaluate('v0===ed.v3.v'),D(p)['theme'])
    q=p.locator('input[aria-label="글자"]'); q.evaluate("e=>{e.value='#fdf8f0';e.dispatchEvent(new Event('change'))}"); p.wait_for_timeout(300); print('안 보이는 글자',p.locator('p.er').all_text_contents(),D(p)['theme']); p.wait_for_timeout(900); print(p.evaluate("getComputedStyle(ed.v3.v).getPropertyValue('--tx')"))
    p.get_by_role('button',name='HA 테마 따르기').click(); p.wait_for_timeout(1000); print('HA',D(p)['theme'],p.evaluate("ed.v3.v.getAttribute('style')")[:160]); p.get_by_role('button',name='모두 처음으로').click(); p.wait_for_timeout(900); print('처음',D(p).get('theme'),p.evaluate("ed.v3.v.getAttribute('style')"))
    p.get_by_role('button',name='크림색').click(); T(p,'가구'); print('탭 옮기면 미리보기',p.evaluate('!!ed.v3')); p.get_by_role('button',name='완료',exact=True).click(); p.wait_for_timeout(200); print('저장',p.evaluate('out.at(-1).theme'))
    A="""async(t)=>{ed.setConfig({type:'x',rooms:[],devices:[]});window.confirm=()=>true;const d=ed.shadowRoot.querySelector('details.ai');d.open=true;d.querySelector('textarea').value=JSON.stringify(t);[...d.querySelectorAll('button')].at(-1).click();await new Promise(r=>setTimeout(r,500));return [ed.c.theme,ed.shadowRoot.querySelector('details.ai p[role=status]').textContent]}"""
    print('나쁜 값',p.evaluate(A,{**c,'theme':{'bg':'red;}</style><img src=x onerror=alert(1)>','ac':'#ff00aa','preset':'__proto__','x':1,'opacity':'9'}})); b.close()
    b,p=page(pw,800,600); p.evaluate(MK,{**c,'theme':{'bg':'url(https://evil.example/x)','preset':'constructor','tx':{'a':1},'opacity':1e9}}); p.wait_for_function('cd.v&&cd.v.up',timeout=120000); print('YAML 나쁜 값',p.evaluate("cd.v.getAttribute('style')")); b.close()
print('ERR',[e for e in ERR if 'parallel' not in e][:6])
