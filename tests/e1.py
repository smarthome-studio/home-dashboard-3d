from et import *
from PIL import Image,ImageDraw
im=Image.new('RGB',(900,700),'white');g=ImageDraw.Draw(im)
for q in ((50,50,450,650),(450,50,850,350),(450,350,850,650)): g.rectangle(q,outline='black',width=6)
im.save('/tmp/plan.png')
with sync_playwright() as pw:
    b,p=page(pw); p.set_default_timeout(6000); p.screenshot(path='/tmp/e0.png'); B(p,'집 그리기'); p.wait_for_timeout(300)
    # 도면: 400px = 5m
    p.locator('dialog input[type=file]').first.set_input_files('/tmp/plan.png'); p.wait_for_timeout(600)
    s=p.evaluate('ed.img.s'); B(p,'길이 맞추기'); tap(p,50/s,50/s); tap(p,450/s,50/s); p.get_by_label('실제 길이 (미터)').fill('5'); B(p,'이 길이로 맞추기'); print('배율',p.evaluate('ed.img.s'),'기대 80')
    p.screenshot(path='/tmp/e1.png'); B(p,'방 그리기')
    drag(p,(.63,.63),(5.62,8.12)); print('방1',D(p)['rooms']); 
    B(p,'침실') if 0 else None
    p.evaluate("ed.pick(null)"); B(p,'방 하나 더 그리기'); drag(p,(5.7,.65),(10.6,4.4)); B(p,'침실')
    p.evaluate("ed.pick(null)"); B(p,'방 하나 더 그리기'); drag(p,(5.58,4.42),(10.6,8.1)); B(p,'주방')
    p.wait_for_timeout(100); print('방',[(r['name'],r['rects']) for r in D(p)['rooms']]); 
    p.get_by_label('거실').first.check(); print('트임',[(r['name'],r.get('group')) for r in D(p)['rooms']],'벽',len(D(p)['walls'])); p.screenshot(path='/tmp/e2.png')
    T(p,'문·창문'); B(p,'문'); tap(p,5.62,2.5); print('문',D(p)['furniture']); B(p,'경첩 반대로'); 
    p.evaluate("ed.pick(null)"); B(p,'베란다 창'); tap(p,3,8.2); p.evaluate("ed.pick(null)"); B(p,'창문'); tap(p,10.7,2.5); print('창',D(p)['windows'])
    p.evaluate("ed.pick(null)"); B(p,'창문'); tap(p,3,3); print('벽 아님:',p.evaluate('ed.say')); p.keyboard.press('Escape')
    a=D(p)['windows'][1][:]; p.evaluate("ed.pick({t:'win',i:1})"); drag(p,(10.7,2.5),(10.7,3.2)); print('창 옮김',a[:4],D(p)['windows'][1][:4]); p.screenshot(path='/tmp/e3.png')
    T(p,'기기')
    for n,x,z in (('거실 메인등',3,3),('스탠드',1,7.6),('침실등',8,2.5),('거실 보일러',5.3,3.5),('에어컨',3,7.8),('실링팬',3,4),('드리미',5,7.5),('TV <1>',5.4,5.5),('냉장고 플러그',10,7.5)):
        p.evaluate("ed.pick(null)");
        if n[:2]=='TV': pass
        B(p,n); tap(p,x,z)
    print('기기',json.dumps(D(p)['devices'],ensure_ascii=False)); p.evaluate("ed.pick({t:'dev',i:0,n:0})"); B(p,'등 자리 더 찍기'); tap(p,3,5); tap(p,3,6); B(p,'다 찍었습니다'); print('등',D(p)['devices'][0]['pts']); p.screenshot(path='/tmp/e4.png')
    T(p,'가구')
    p.wait_for_function('!!ed.sd.querySelector("input[type=search]")'); 
    for n,x,z in (('리클라이너 소파',1.3,4),('TV와 거실장',.8,6.8),('침대 (퀸)',9,2),('싱크대 (개수대·화구)',8,7.6),('식탁',7.8,5.8),('털 러그',2.8,4.5),('냉장고 (4도어)',10.1,7.4),('실링팬',3,4)):
        p.evaluate("ed.pick(null)"); p.get_by_placeholder('이름으로 찾기 (예: 소파, 센서)').fill(n); B(p,n); tap(p,x,z)
    p.evaluate('ed.fq=""'); print('가구',json.dumps([f for f in D(p)['furniture'] if not f.get('o')],ensure_ascii=False)); p.evaluate("ed.pick({t:'fur',i:3})"); p.screenshot(path='/tmp/e5.png')
    B(p,'3D로 보기'); p.wait_for_function("ed.v3&&ed.v3.v&&ed.v3.v.up",timeout=120000); p.wait_for_timeout(2500); p.screenshot(path='/tmp/e6.png'); print('실제 호출',p.evaluate('calls.length')); B(p,'3D로 보기')
    B(p,'완료'); c=p.evaluate('out'); print('config-changed',len(c)); json.dump(c[-1],open('/tmp/made.json','w'),ensure_ascii=False); print({k:(len(v) if hasattr(v,'__len__') else v) for k,v in c[-1].items()}); p.screenshot(path='/tmp/e7.png'); b.close()
print('ERR',ERR)
