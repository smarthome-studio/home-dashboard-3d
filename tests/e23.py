import os; os.environ['SPLIT']='1'
from e18 import *
FAIL=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,x); c or FAIL.append(n)
UP="()=>{const v=ed.v3?.v;return v?.up&&!ed.n3}"
if __name__=='__main__':
  with sync_playwright() as pw:
    b,p=page(pw,1440,900); p.set_default_timeout(60000); c=json.load(open('/tmp/tp_a25.json')); c['type']='custom:home-dashboard-3d'
    p.evaluate("(c)=>{const S=Object.keys(H.states),L=S.filter(e=>e.startsWith('light.')).slice(0,3),R=c.rooms,m=(e,i,k)=>{const r=R.find(r=>r.name===k),q=r.rects[0];return {e,r:r.id,n:e,p:[(q[0]+q[2])/2,(q[1]+q[3])/2],dim:i===0||undefined}};c.devices=[m(L[0],0,'거실'),m(L[1],1,'안방'),m(L[2],2,'주방')];window.L=L;out.length=0;ed.setConfig(c);ed.small()}",c)
    B(p,'집 고치기'); p.wait_for_function(UP); p.wait_for_timeout(1500); p.screenshot(path='/tmp/s1.png'); ok('열자마자 도면과 3D가 함께',p.evaluate("ed.sp3&&ed.mp.getBoundingClientRect().height>200&&ed.w3.getBoundingClientRect().height>200"))
    n=p.evaluate("calls.length"); v0=p.evaluate("(()=>{const v=ed.v3.v;v.moved=true;Object.assign(v.goal,{th:.9,r:v.goal.r*.8});Object.assign(v.view,v.goal);v.dirty();window.o3=ed.v3;return [v.view.th,v.view.r]})()")
    p.evaluate("ed.edit(d=>{const f=d.furniture.find(f=>f.k==='sofa');f.c='#c0392b'})"); p.wait_for_function("()=>ed.v3!==o3"); p.wait_for_function(UP); v1=p.evaluate("[ed.v3.v.view.th,ed.v3.v.view.r]"); ok('고치면 3D가 바뀌고 보던 각도는 그대로',all(abs(x-y)<.01 for x,y in zip(v0,v1)),(v0,v1)); p.wait_for_timeout(500)
    T(p,'기기'); p.evaluate("ed.pick({t:'dev',i:0,n:0})"); ck=p.get_by_label('켜기'); was=ck.is_checked(); real=p.evaluate("H.states[L[0]].state"); ck.click(); p.wait_for_timeout(800); ok('움직여 보기: 화면만 바뀜',p.evaluate("ed.v3.hs?.states?.[L[0]]?.state||ed.tr[L[0]].state")!=real and p.evaluate("H.states[L[0]].state")==real,real); p.screenshot(path='/tmp/s2.png')
    # 3D 안에서 기기를 눌러 봄
    p.evaluate("(()=>{const v=ed.v3.v;v.act(v.devs.find(d=>d.e===L[1]))})()"); p.wait_for_timeout(500); ok('3D에서 누르면 화면 안에서만 켜지고 꺼짐',p.evaluate("ed.tr[L[1]]!=null")); p.evaluate("ed.v3.v.moreHa(L[0])"); m=p.evaluate("(()=>{let n=0;window.addEventListener('hass-more-info',()=>n++);ed.v3.v.moreHa(L[0]);return n})()"); ok('자세히 창은 막힘',m==0)
    ok('실제 HA로 나간 명령 없음',p.evaluate("calls.length")==n,p.evaluate("calls.slice(-3)")); ok('저장될 설정에 섞이지 않음','preview' not in json.dumps(p.evaluate("ed.out()")) and 'mini' not in json.dumps(p.evaluate("ed.out()")))
    p.get_by_role('button',name='실제 상태로').first.click(); p.wait_for_timeout(300); print('되돌림',p.evaluate("ed.tr"))
    # 연달아 고치기, 크게 보기, 닫기
    for i in range(6): p.evaluate("i=>ed.edit(d=>{d.furniture[0].x+=.01})",i); p.wait_for_timeout(150)
    p.wait_for_function(UP); p.wait_for_timeout(1500); p.wait_for_function(UP); ok('연달아 고쳐도 마지막 모습',p.evaluate("(()=>{const a=JSON.parse(ed.v3.k).furniture[0].x,b=ed.out().furniture[0].x;return Math.abs(a-b)<1e-6})()")); ok('3D 화면이 하나만 남음',p.evaluate("ed.w3.querySelectorAll('home-dashboard-3d').length")==1)
    B(p,'3D로 보기'); p.wait_for_function(UP); ok('크게 보기',p.evaluate("!ed.sp3")); p.keyboard.press('Escape'); p.wait_for_function(UP); ok('Esc로 같이 보기로 돌아옴',p.evaluate("ed.sp3")); B(p,'같이 보기'); ok('끌 수 있음',p.evaluate("!ed.v3&&!ed.dg.classList.contains('sp')")); B(p,'같이 보기'); p.wait_for_function(UP); p.evaluate("ed.shut()"); ok('닫으면 남는 것 없음',p.evaluate("!ed.v3&&!ed.n3&&!document.querySelector('home-dashboard-3d')")); b.close(); print('ERR',[e for e in ERR if 'parallel' not in e][:4])
    # 로그
    b,p=page(pw,1000,700); p.evaluate("async(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';v.setConfig({...c,furniture:[...c.furniture,{k:'glb',url:'/local/none.glb',x:3,z:5}]});v.hass=H;document.body.append(v);window.card=v}",c); p.wait_for_function("card.v?.up"); p.wait_for_timeout(9000); L=p.evaluate("calls.filter(c=>c[0]==='system_log').map(c=>[c[2].level,c[2].logger,c[2].message])"); print(L); ok('3D 파일이 없으면 HA 로그에 (파일 이름은 가려서)',any(x[0]=='warning' and '3D 파일' in x[2] for x in L) and not any('none.glb' in x[2] for x in L)); b.close()
  print('실패',FAIL)
