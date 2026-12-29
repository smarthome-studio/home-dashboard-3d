# 가구 종류 고르기: 대표를 누르면 종류가 펼쳐지고, 고른 종류의 색과 크기로 놓임
from et import *
def ok(n,v): print(('통과 ' if v else '실패 ')+n)
with sync_playwright() as pw:
    b,p=page(pw,1280,900); p.set_default_timeout(8000); c=json.load(open('/tmp/made.json')); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_function('ed.sd.textContent.length>5'); p.wait_for_timeout(800)
    T(p,'가구'); p.wait_for_timeout(1500); p.evaluate("ed.fm=true;ed.fc='소파·의자';ed.side()"); n=lambda q: p.evaluate("q=>ed.sd.querySelectorAll(q).length",q)
    ok('처음에는 접혀 있음',n('.vr')==0); a=n('.as>button'); B(p,'안마의자'); p.wait_for_timeout(300); ok('한 묶음만 펼쳐짐',n('.vr')==1 and n('.as>button')==a); ok('기본과 세 가지',n('.vr button')==4); p.screenshot(path='/tmp/v1.png')
    p.evaluate("[...ed.sd.querySelectorAll('.vr button')].find(e=>e.getAttribute('aria-label')==='안마의자 · 검정').click()"); p.wait_for_timeout(200); ok('종류를 골라도 펼친 채',n('.vr')==1); m=len(D(p)['furniture']); tap(p,2.2,2.2); f=D(p)['furniture'][-1]; print(f); ok('고른 색으로 놓임',len(D(p)['furniture'])==m+1 and f['k']=='massage' and f.get('c')=='#2f2d2c')
    p.evaluate("ed.pick(null)"); q=p.get_by_placeholder('이름으로 찾기 (예: 소파, 센서)'); q.fill('교자상'); p.wait_for_timeout(200); ok('종류 이름으로도 찾아짐',n('.as>button')==1); q=p.get_by_placeholder('이름으로 찾기 (예: 소파, 센서)'); q.fill('밥상'); p.wait_for_timeout(200); ok('대표 이름이면 대표만',n('.as>button')==1)
    r=p.evaluate("async()=>{const m=await import('/hacsfiles/home-dashboard-3d/home-dashboard-3d-assets.js'),I=m.ITEMS,K=new Set(I.map(i=>i[1]));return [K.size===I.length,I.filter(i=>i[8]).every(i=>K.has(i[8])&&i[7]===2)]}"); ok('이름이 겹치지 않고 대표가 있음',all(r)); b.close()
print('ERR',[e for e in ERR if 'parallel' not in e][:5])
