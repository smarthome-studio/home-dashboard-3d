from et import *
with sync_playwright() as pw:
    b,p=page(pw,1200,800)
    p.evaluate("""async()=>{window.saved=null;history.replaceState(0,'','/my-3d/home');const h={...H,callWS:async q=>{if(q.type=='lovelace/config')return {strategy:{type:'custom:home-dashboard-3d'}};if(q.type=='lovelace/config/save'){saved=q;return}return H.callWS(q)}};const S=customElements.get('ll-strategy-dashboard-home-dashboard-3d');const g=await S.generate({},h);window.g=g;document.body.innerHTML='';const e=document.createElement('home-dashboard-3d');e.setConfig(g.views[0].cards[0]);e.hass=h;document.body.append(e);window.cd=e}""")
    p.wait_for_timeout(1500); p.screenshot(path='/tmp/st1.png'); print(p.evaluate('JSON.stringify([g,customStrategies])')); p.evaluate("location.reload=()=>{}") if 0 else None
    p.get_by_text('다른 방법으로 시작하기').click(); p.get_by_role('button',name='예시 집으로 시작하기').click(); p.wait_for_timeout(250); q=p.evaluate("saved&&[saved.url_path,saved.config.views[0].type,saved.config.views[0].cards[0].rooms.length,saved.config.views[0].cards[0].start??'없음']"); print(q,[x for x in ERR if 'parallel' not in x]); b.close()
