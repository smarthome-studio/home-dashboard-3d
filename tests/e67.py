"""3D 화면을 여러 번 여닫아도(집 고치기의 3D 보기, 다른 화면에 갔다 오기) 켜 둔 카드의 그래픽이 꺼지지 않는지. 사파리는 한 페이지의 WebGL이 16개를 넘으면 가장 오래된 것을 끔"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:900]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,393,852,True,draw=False); p.set_default_timeout(90000); c={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,4,3]]}],'season':{'on':True}}
    p.evaluate("""(c)=>{document.body.innerHTML='';window.C9=c;const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:393px;height:400px;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.A=v}"""
      ,c); p.wait_for_function("()=>A.v?.up"); settle(p,500); p.evaluate("()=>{window.A0=A.v.R;window.LOST=0;A.v.cv.addEventListener('webglcontextlost',()=>LOST++)}"); R=[]
    for i in range(24):
        p.evaluate("()=>{const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:420px;width:393px;height:400px;display:block';v.setConfig({...structuredClone(C9),rooms:[{id:'b',name:'침실',rects:[[0,0,4,3]]}]});v.hass=H;document.body.append(v);window.B9=v}"); p.wait_for_function("()=>B9.v?.up"); R.append(p.evaluate("()=>{const r=[A.v.R===A0,A.v.R?.getContext().isContextLost(),LOST];const v=B9.v;B9.remove();v.teardown?.();return r}")); frames(p,2)
    settle(p,800); r=p.evaluate("()=>[A.v.R===A0,A.v.R?.getContext().isContextLost(),LOST]"); n=next((i+1 for i,q in enumerate(R) if not q[0] or q[1] or q[2]),None)
    if os.environ.get('ENGINE')=='webkit': # 사파리는 버린 3D도 한동안 세어서 켜 둔 것을 끔. 막을 수는 없고, 곧 스스로 살아나야 함
        try: p.wait_for_function("()=>A.v?.up&&!A.v.R?.getContext().isContextLost()",timeout=30000); ok('꺼져도 곧 스스로 살아남',True)
        except Exception: ok('꺼져도 곧 스스로 살아남',False,(n,r))
    else: ok('다른 3D를 24번 여닫아도 켜 둔 카드의 그래픽이 그대로',n is None and r==[True,False,0],(f'{n}번째에 꺼짐',R[-1],r))
    b.close()
print('실패',bad); sys.exit(bool(bad))
