from et import *
import copy
def norm(c): return {k:v for k,v in c.items()}
with sync_playwright() as pw:
    b,p=page(pw); p.set_default_timeout(8000)
    # 1) 기존 설정: 열고 완료만 누르면 그대로인지
    for f in (ROOT+'tests/fixtures/cfg.json','/tmp/made.json','/tmp/made.json'):
        c=json.load(open(f)); c=c if 'rooms' in c else c
        p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_timeout(200); auto=p.evaluate('!!ed.d.plan.auto'); B(p,'완료'); o=p.evaluate('out.at(-1)')
        df=[k for k in set(c)|set(o) if c.get(k)!=o.get(k)]; print(f.split('/')[-1],'자동벽' if auto else '직접 쓴 벽','달라진 항목',df)
    # 2) 실제 집 설정에서 창문 하나 옮기기 → 나머지 벽 넓이 그대로인지
    c=json.load(open('/tmp/tp_a34.json')); c.pop('plan',None); c['walls'].append([1.2,1,1.3,1.6]); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); T(p,'문·창문'); w=c['windows'][4]; p.wait_for_timeout(200)
    ar=lambda L:sum((q[2]-q[0])*(q[3]-q[1]) for q in L); A0=ar(c['walls']); p.evaluate("ed.pick({t:'win',i:4})"); drag(p,((w[0]+w[2])/2,(w[1]+w[3])/2),((w[0]+w[2])/2+.2,(w[1]+w[3])/2)); d=D(p); print('실집 창 이동',w[:4],d['windows'][4][:4],'벽 넓이',round(A0,3),round(ar(d['walls']),3),'벽 수',len(c['walls']),len(d['walls'])); p.screenshot(path='/tmp/r1.png')
    B(p,'되돌리기') ; print('되돌림 일치',D(p)['windows']==c['windows'], D(p)['walls']==c['walls']); T(p,'기기'); p.screenshot(path='/tmp/r2.png')
    p.on('dialog',lambda q:q.accept()); T(p,'방'); B(p,'방에 맞춰 새로 만들기'); p.wait_for_timeout(200); p.screenshot(path='/tmp/r3.png'); print('자동 전환 벽',len(D(p)['walls']),'떨어진 문',p.evaluate('ed.bad.size')); B(p,'취소'); b.close()
    # 3) 방 옮기기: 기기·가구 따라오기, 문 떨어짐 처리, 지우기, ㄱ자
    b,p=page(pw); p.set_default_timeout(8000); c=json.load(open('/tmp/made.json')); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_timeout(200)
    p.evaluate("ed.pick({t:'room',i:1,n:0})"); drag(p,(8,3.6),(10,3.6)); d=D(p); print('방 이동',d['rooms'][1]['rects'],'침실등',d['devices'][2]['p'],'침대',[f['x'] for f in d['furniture'] if f['k']=='bed'],'떨어진 것',p.evaluate('[...ed.bad]'))
    n0=len(d['windows'])+len([f for f in d['furniture'] if f.get('o')]); o=p.evaluate('ed.out()'); print('저장 때 빠짐',n0,'→',len(o['windows'])+len([f for f in o['furniture'] if f.get('o')])); p.keyboard.press('Control+z'); print('되돌림',D(p)['rooms'][1]['rects']); p.keyboard.press('Control+Shift+z')
    p.keyboard.press('Control+z'); p.evaluate("ed.pick({t:'room',i:2,n:0})"); p.keyboard.press('Delete'); d=D(p); print('방 지우기',len(d['rooms']),[v['n'] for v in d['devices']]); o=p.evaluate('ed.out()'); print('남은 group',[r.get('group') for r in o['rooms']]); b.close()
    # 4) 폰
    b,p=page(pw,390,844,True); p.set_default_timeout(8000); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); p.get_by_role('button',name='집 고치기').tap(); p.wait_for_timeout(300); p.screenshot(path='/tmp/m1.png')
    s0=p.evaluate('ed.v.s'); cd=p.context.new_cdp_session(p); r=p.evaluate("(()=>{const r=ed.mp.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
    tp=lambda t,L:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(L)]})
    tp('touchStart',[(r[0]-40,r[1])]);tp('touchStart',[(r[0]-40,r[1]),(r[0]+40,r[1])])
    for k in range(1,6): tp('touchMove',[(r[0]-40-k*8,r[1]),(r[0]+40+k*8,r[1])])
    tp('touchEnd',[]); print('두 손가락 확대',round(s0,1),round(p.evaluate('ed.v.s'),1)); T(p,'기기'); p.screenshot(path='/tmp/m2.png'); p.get_by_role('button',name='침실등').last.tap(); p.wait_for_timeout(100); X=xy(p,*D(p)['devices'][2]['p'][:2]); tp('touchStart',[X])
    for k in range(1,6): tp('touchMove',[(X[0]+k*4,X[1])])
    tp('touchEnd',[]); print('터치로 옮김',c['devices'][2]['p'],D(p)['devices'][2]['p']); p.screenshot(path='/tmp/m3.png'); w=p.evaluate("document.documentElement.scrollWidth"); print('폭',w); b.close()
print('ERR',[e for e in ERR if 'parallel_shader' not in e])
