"""있는 집 고치기: 열기만 하면 그대로, 창문·방 옮기기, 되돌리기, 방 지우기, 폰에서 두 손가락 확대와 끌기"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
near=lambda a,b,t=.1: len(a)==len(b) and all(abs(x-y)<=t for x,y in zip(a,b))
wall=lambda d,x,z: any(q[0]<x<q[2] and q[1]<z<q[3] for q in d['walls'])
with sync_playwright() as pw:
    b,p=page(pw); p.set_default_timeout(8000)
    # 1) 기존 설정: 열고 완료만 누르면 그대로인지
    for f,A in ((ROOT+'tests/fixtures/cfg.json',False),('/tmp/made.json',True)):
        c=json.load(open(f)); n=f.split('/')[-1]; p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_timeout(200); ok(n+(' 자동 벽으로 열림' if A else ' 직접 쓴 벽으로 열림'),p.evaluate('!!ed.d.plan.auto')==A); B(p,'완료'); o=p.evaluate('out.at(-1)||ed.c'); df=[k for k in set(c)|set(o) if c.get(k)!=o.get(k)]; ok(n+' 열고 완료만 누르면 하나도 안 바뀜',not df,df)
    # 2) 실제 집 설정에서 창문 하나 옮기기 → 나머지 벽 넓이 그대로인지
    c=json.load(open('/tmp/tp_a34.json')); c.pop('plan',None); c['walls'].append([1.2,1,1.3,1.6]); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); T(p,'문·창문'); w=c['windows'][4]; p.wait_for_timeout(200)
    ar=lambda L:sum((q[2]-q[0])*(q[3]-q[1]) for q in L); A0=ar(c['walls']); p.evaluate("ed.pick({t:'win',i:4})"); drag(p,((w[0]+w[2])/2,(w[1]+w[3])/2),((w[0]+w[2])/2+.2,(w[1]+w[3])/2)); d=D(p); ok('직접 쓴 벽: 창문이 끈 만큼 움직임',near(d['windows'][4][:4],(w[0]+.2,w[1],w[2]+.2,w[3]),.05),(w,d['windows'][4])); ok('직접 쓴 벽: 벽 넓이는 그대로, 따로 세운 벽도 남음',abs(ar(d['walls'])-A0)<.01 and wall(d,1.25,1.3),(A0,ar(d['walls']))); p.screenshot(path='/tmp/r1.png')
    B(p,'되돌리기'); d=D(p); ok('되돌리면 창문과 벽이 처음과 똑같음',d['windows']==c['windows'] and d['walls']==c['walls']); T(p,'기기'); p.screenshot(path='/tmp/r2.png')
    p.on('dialog',lambda q:q.accept()); T(p,'방'); B(p,'방에 맞춰 새로 만들기'); p.wait_for_timeout(200); p.screenshot(path='/tmp/r3.png'); d=D(p); ok('방에 맞춰 새로 만들면 자동 벽, 떨어진 문 없음',d['plan'].get('auto') is True and not wall(d,1.25,1.3) and len(d['walls'])>10 and p.evaluate('ed.bad.size')==0,(d['plan'],len(d['walls']),p.evaluate('[...ed.bad]'))); B(p,'취소'); r=p.evaluate('[ed.c,out.length]'); ok('취소하면 저장된 집은 그대로',r[0]==c and r[1]==0,r[1]); b.close()
    # 3) 방 옮기기: 기기·가구 따라오기, 문 처리, 지우기
    b,p=page(pw); p.set_default_timeout(8000); c=json.load(open('/tmp/made.json')); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_timeout(200); d0=D(p); BX=lambda d:[f['x'] for f in d['furniture'] if f['k']=='bed'][0]
    p.evaluate("ed.pick({t:'room',i:1,n:0})"); drag(p,(8,3.6),(10,3.6)); d=D(p); q0=d0['rooms'][1]['rects'][0]; q=d['rooms'][1]['rects'][0]; m=q[0]-q0[0]; ok('방을 끌면 크기는 그대로 2m 옮겨짐',abs(m-2)<.1 and near(q,(q0[0]+m,q0[1],q0[2]+m,q0[3]),.002),(q0,q))
    ok('방 안의 기기와 가구가 똑같이 따라감',near((d['devices'][2]['p'][0]-d0['devices'][2]['p'][0],BX(d)-BX(d0)),(m,m),.002),(d['devices'][2],BX(d))); same=lambda k,L: all(d[k][i]==d0[k][i] for i in L); ok('다른 방의 기기는 그대로',same('devices',[0,1,3,4,5,6,7,8]) and d['rooms'][0]==d0['rooms'][0] and d['rooms'][2]==d0['rooms'][2],d['devices']); ok('그 방의 창문도 바깥벽을 따라감',near(d['windows'][1][:4],(d0['windows'][1][0]+m,d0['windows'][1][1],d0['windows'][1][2]+m,d0['windows'][1][3]),.05),d['windows'])
    N=lambda o:len(o['windows'])+len([f for f in o['furniture'] if f.get('o')]); r=p.evaluate('[...ed.bad]'); o=p.evaluate('ed.out()'); ok('벽에 붙어 있는 문·창문은 저장 때 하나도 안 빠짐',N(o)==N(d)-len(r) and N(d)==3,(N(d),N(o),r))
    p.keyboard.press('Control+z'); ok('Ctrl+Z로 처음과 똑같이',D(p)==d0,D(p)['rooms']); p.keyboard.press('Control+Shift+z'); ok('Ctrl+Shift+Z로 다시 옮긴 상태',D(p)==d,D(p)['rooms']); p.keyboard.press('Control+z')
    p.evaluate("ed.pick({t:'room',i:2,n:0})"); p.keyboard.press('Delete'); d=D(p); R=d0['rooms'][2]['id']; ok('방을 지우면 그 방과 그 방의 기기만 빠짐',[r['name'] for r in d['rooms']]==['거실','침실'] and d['devices']==[v for v in d0['devices'] if v['r']!=R] and len(d['devices'])==8,d['devices']); ok('그 방의 가구도 빠지고 다른 방 가구는 남음',[f['k'] for f in d['furniture']]==[f['k'] for f in d0['furniture'] if f.get('room')!=R],[f['k'] for f in d['furniture']]); o=p.evaluate('ed.out()'); ok('혼자 남은 방의 트임 표시는 지워짐',not any(r.get('group') for r in o['rooms']),o['rooms']); b.close()
    # 4) 폰
    b,p=page(pw,390,844,True); p.set_default_timeout(8000); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); p.get_by_role('button',name='집 고치기').tap(); p.wait_for_timeout(300); p.screenshot(path='/tmp/m1.png')
    s0=p.evaluate('ed.v.s'); cd=p.context.new_cdp_session(p); r=p.evaluate("(()=>{const r=ed.mp.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
    tp=lambda t,L:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(L)]})
    tp('touchStart',[(r[0]-40,r[1])]);tp('touchStart',[(r[0]-40,r[1]),(r[0]+40,r[1])])
    for k in range(1,6): tp('touchMove',[(r[0]-40-k*8,r[1]),(r[0]+40+k*8,r[1])])
    tp('touchEnd',[]); s=p.evaluate('ed.v.s'); ok('두 손가락을 두 배로 벌리면 두 배로 커지고 집은 그대로',abs(s/s0-2)<.15 and D(p)['rooms']==c['rooms'],(s0,s)); T(p,'기기'); p.screenshot(path='/tmp/m2.png'); p.evaluate('ed.fitV();ed.draw()') # 확대한 채로는 침실이 화면 밖이라, 전체 보기로 돌린 뒤 끔
    p.get_by_role('button',name='침실등').last.tap(); p.wait_for_timeout(100); X=xy(p,*D(p)['devices'][2]['p'][:2]); s=p.evaluate('ed.v.s'); tp('touchStart',[X])
    for k in range(1,6): tp('touchMove',[(X[0]+k*4,X[1])])
    tp('touchEnd',[]); a=c['devices'][2]['p']; q=D(p)['devices'][2]['p']; ok('손가락으로 끈 만큼 기기가 옮겨짐',abs(q[0]-a[0]-20/s)<.06 and abs(q[1]-a[1])<.06,(a,q,20/s)); p.screenshot(path='/tmp/m3.png'); w=p.evaluate("document.documentElement.scrollWidth"); ok('폰에서 가로로 넘치지 않음',w<=390,w); b.close()
E_=[e for e in ERR if 'parallel' not in e]; ok('콘솔 오류 없음',not E_,E_[:4])
print('실패',bad); sys.exit(bool(bad))
