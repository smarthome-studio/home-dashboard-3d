"""카드가 이상한 때에 붙어도 뜨는지: 크기 0, 숨은 자리, hass가 늦음, 뜨는 중에 옮겨짐"""
from et import *
from PIL import Image
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,1200,760)
    for i,(mode,n) in enumerate((('zero','크기 0인 자리'),('hidden','숨은 자리'),('nohass','hass가 늦음'),('move','뜨는 중에 다른 자리로 옮겨짐'),('normal','보통'))):
        ERR.clear()
        r=p.evaluate("""async([mode,i])=>{const g=await import('./hacsfiles/home-dashboard-3d/home-dashboard-3d-guide.js');const c={...g.parse(g.EXAMPLE),type:'custom:home-dashboard-3d'};c.face=100+i;/* 앞의 카드를 다시 쓰지 않게 */c.weather='weather.home';document.body.innerHTML='<div id=q></div><div id=q2></div>';const q=document.getElementById('q');const e=document.createElement('home-dashboard-3d');e.setConfig(c);
         if(mode=='zero')q.style.cssText='width:0;height:0;overflow:hidden';if(mode=='hidden')q.style.display='none';if(mode!='nohass')e.hass=H;q.append(e);await new Promise(r=>setTimeout(r,700));const early=!!e.v?.up;if(mode=='move'){document.getElementById('q2').style.cssText='width:1200px;height:760px';document.getElementById('q2').append(e)}else q.style.cssText='width:1200px;height:760px;display:block';if(mode=='nohass')e.hass=H;window.cd=e;const t=performance.now();while(performance.now()-t<25000){await new Promise(r=>setTimeout(r,200));if(e.v?.up)break}await new Promise(r=>setTimeout(r,800));const C=[...(e.v?.S?.querySelectorAll('canvas')||[])].sort((a,b)=>b.width*b.height-a.width*a.height)[0],R=C?.getBoundingClientRect();return {built:!!e.v?.built,up:!!e.v?.up,early,box:R&&[Math.round(R.width),Math.round(R.height)],buf:C&&[C.width,C.height],devs:e.v?.devs.length,rooms:e.v?.c.rooms.length,dl:e.v?.S?.querySelectorAll('.nav button').length}}""",[mode,i])
        ok(n+': 카드가 뜨고 화면을 채움',r['built'] and r['up'] and r['box'] and r['box'][0]>700 and r['box'][1]>400 and r['buf'][0]>300 and r['devs']>5 and r['dl']>=4,r); ok(n+': 아직 볼 수 없을 때는 다 떴다고 하지 않음',mode not in('zero','hidden','nohass') or not r['early'],r)
        q=p.screenshot(path='/tmp/z.png'); im=Image.open(io.BytesIO(q)).convert('L').crop((150,150,750,650)); k=sum(v>0 for v in im.histogram()); ok(n+': 3D 그림이 실제로 그려짐',k>25,k); E_=[x for x in ERR if 'parallel' not in x]; ok(n+': 오류 없음',not E_,E_[:3])
    b.close()
print('실패',bad); sys.exit(bool(bad))
