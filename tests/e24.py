"""떠났다 돌아와도 같은 집: 3D를 치우고 다시 만든 뒤 화면을 비교. 천장 높이가 다른 카드 두 장도"""
from e18 import *
from PIL import Image,ImageChops
import io
FAIL=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,x); c or FAIL.append(n)
def df(a,b): d=ImageChops.difference(Image.open(io.BytesIO(a)).convert('L'),Image.open(io.BytesIO(b)).convert('L')); h=d.histogram(); return sum(h[24:])/sum(h)
with sync_playwright() as pw:
  for n,f in (('기본 평면','/tmp/tp_a34.json'),('기기 있는 집','/tmp/auto.json')):
    b,p=page(pw,1000,700); c=json.load(open(f)); c=c[0] if isinstance(c,list) else c; c['type']='custom:home-dashboard-3d'; c['height']=2.6
    p.evaluate("async(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;card.v.probe=async()=>{}}",c); W="card.v?.up&&card.v.S.classList.contains('dn')"; p.wait_for_function(W,timeout=60000); p.wait_for_timeout(1500); a=p.screenshot(path='/tmp/ga.png')
    for i in range(2):
        p.evaluate("()=>{const v=card.v;card.remove();v.teardown();const o=document.createElement('home-dashboard-3d-view');o.setConfig({rooms:[],height:3.4});document.body.append(card)}"); p.wait_for_function(W,timeout=60000); p.wait_for_timeout(1500); d=df(a,p.screenshot()); ok(f'{n}: {i+1}번째로 돌아와도 같음',d<.02,round(d,4))
    p.screenshot(path='/tmp/g.png'); b.close()
  print('ERR',[e for e in ERR if 'parallel' not in e][:4]); print('실패',FAIL)
