from et import *
EX=None
with sync_playwright() as pw:
    b,p=page(pw,1200,760)
    for mode in ['zero','hidden','nohass','move','normal']:
        ERR.clear()
        r=p.evaluate("""async(mode)=>{const g=await import('./hacsfiles/home-dashboard-3d/home-dashboard-3d-guide.js');const c={...g.parse(g.EXAMPLE),type:'custom:home-dashboard-3d'};c.n_=mode;c.weather='weather.home';document.body.innerHTML='<div id=q></div><div id=q2></div>';const q=document.getElementById('q');const e=document.createElement('home-dashboard-3d');e.setConfig(c);
         if(mode=='zero')q.style.cssText='width:0;height:0;overflow:hidden';if(mode=='hidden')q.style.display='none';if(mode!='nohass')e.hass=H;q.append(e);await new Promise(r=>setTimeout(r,700));if(mode=='move'){document.getElementById('q2').style.cssText='width:1200px;height:760px';document.getElementById('q2').append(e)}else q.style.cssText='width:1200px;height:760px;display:block';if(mode=='nohass')e.hass=H;window.cd=e;const t=performance.now();while(performance.now()-t<15000){await new Promise(r=>setTimeout(r,200));if(e.v?.upT)break}return [mode,!!e.v?.built,e.v?.upT,!!e.v?.up]}""",mode)
        p.wait_for_timeout(600); print(r,[x for x in ERR if 'parallel' not in x][:3])
        if mode=='zero': p.screenshot(path='/tmp/z.png')
    b.close()
