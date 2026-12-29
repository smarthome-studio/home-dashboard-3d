"""편집 내용은 Esc를 연타해도 남고, 서로 다른 카드 두 개를 함께 써도 둘 다 살아 있음"""
from et import *
import json,sys
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else x); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,1300,900); c=json.load(open('/tmp/made.json')); c=c[0] if isinstance(c,list) else c; D=[]; p.on('dialog',lambda d:(D.append(d.message),d.dismiss()))
    p.evaluate("(c)=>{ed.setConfig(c);ed.sp3=false;return ed.open()}",c); p.wait_for_function("ed.sv&&ed.d"); p.wait_for_timeout(1200)
    p.evaluate("ed.edit(d=>{d.rooms[0].name='고친 이름'},true)"); p.evaluate("ed.pick(null)")
    for _ in range(6): p.keyboard.press('Escape'); p.wait_for_timeout(60)
    r=p.evaluate("[!!ed.dg?.open,ed.d.rooms[0].name]"); ok('Esc 여섯 번에도 편집이 남음',r==[True,'고친 이름'] and D,(r,D[:2]))
    p.evaluate("ed.dg.close()"); p.wait_for_timeout(200); r=p.evaluate("[!!ed.dg?.open,ed.d.rooms[0].name]"); ok('브라우저가 닫아도 고치던 그대로 다시 열림',r==[True,'고친 이름'],r); b.close()
    b,p=page(pw,1300,900); A=json.load(open('/tmp/auto.json')); A=A[0] if isinstance(A,list) else A
    p.evaluate("([a,b])=>{document.body.innerHTML='';window.K=[a,b].map(c=>{const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:600px;height:500px;float:left';v.setConfig(c);v.hass=H;return v});document.body.append(...K)}",[A,c]); p.wait_for_function("K.every(k=>k.v?.up)",timeout=120000); p.wait_for_timeout(800)
    ok('카드 두 개가 함께 나옴',p.evaluate("K.every(k=>k.v.isConnected&&k.v.R&&!k.v.R.getContext().isContextLost())")); e=[x for x in ERR if 'TypeError' in x]; ok('화면 오류 없음',not e,e[:2]); b.close()
print('실패',bad); sys.exit(bool(bad))
