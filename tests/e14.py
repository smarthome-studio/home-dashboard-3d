from et import *
def drag(p,sel,dx,dy,root='.mp'):
    b=p.locator(f'{root} [data-{sel}]').first.bounding_box(); x=b['x']+b['width']/2; y=b['y']+b['height']/2; p.mouse.move(x,y); p.mouse.down(); p.mouse.move(x+dx/2,y+dy/2); p.mouse.move(x+dx,y+dy); p.mouse.up(); p.wait_for_timeout(60)
W=lambda p,i=1: D(p)['windows'][i]
with sync_playwright() as pw:
    b,p=page(pw,1280,900); p.set_default_timeout(8000); c=json.load(open('/tmp/made.json')); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_function('ed.sd.textContent.length>5'); p.wait_for_timeout(800)
    T(p,'문·창문'); p.evaluate("ed.pick({t:'win',i:1,n:0})"); p.wait_for_timeout(200); print('처음',W(p)); p.screenshot(path='/tmp/w1.png')
    drag(p,'w="t"',0,20,'.el'); print('옆칸 위로',W(p)); drag(p,'w="b"',0,-15,'.el'); print('옆칸 아래',W(p))
    p.get_by_role('button',name='크게 보기').click(); p.wait_for_timeout(200); p.screenshot(path='/tmp/w2.png')
    drag(p,'w="lt"',-60,-30); print('모서리',W(p)); drag(p,'w="m"',80,-20); print('옮기기',W(p)); drag(p,'w="r"',60,0); print('오른쪽',W(p)); drag(p,'w="t"',0,-2000); print('천장 넘게',W(p)); drag(p,'w="b"',0,-2000); print('바닥을 천장 위로',W(p)); p.screenshot(path='/tmp/w3.png')
    for k in ('ArrowDown','ArrowLeft','Control+z','Control+d'): p.keyboard.press(k); print(k,len(D(p)['windows']),D(p)['windows'][-1]); 
    p.get_by_role('button',name='입체',exact=True).click(); p.wait_for_timeout(300); p.screenshot(path='/tmp/w4.png'); drag(p,'h="yt"',0,30); print('입체 위',D(p)['windows'][-1]); drag(p,'h="yb"',0,30); print('입체 아래',D(p)['windows'][-1])
    T(p,'가구'); i=p.evaluate("ed.d.furniture.findIndex(f=>f.k==='sofa2')"); p.evaluate("i=>ed.pick({t:'fur',i,n:0})",i); p.wait_for_timeout(200); p.screenshot(path='/tmp/w5.png'); drag(p,'h="ym"',0,-40); print('가구 띄우기',D(p)['furniture'][i]); drag(p,'h="yt"',0,-20); print('가구 높이',D(p)['furniture'][i])
    T(p,'기기'); p.evaluate("ed.pick({t:'dev',i:2,n:0})"); p.wait_for_timeout(100); drag(p,'h="ym"',0,25); print('기기',D(p)['devices'][2]); p.screenshot(path='/tmp/w6.png')
    p.get_by_role('button',name='평면',exact=True).click(); T(p,'가구'); p.evaluate("i=>ed.pick({t:'fur',i,n:0})",i); p.wait_for_timeout(100); p.screenshot(path='/tmp/w7.png')
    p.evaluate("ed.d.furniture[%d].lk=true;ed.all()"%i); f=D(p)['furniture'][i]; drag(p,f's="fur:{i}"',50,50); print('잠금',D(p)['furniture'][i]['x']==f['x']); b.close()
    b,p=page(pw,390,780); p.set_default_timeout(8000); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_timeout(900); T(p,'문·창문'); p.evaluate("ed.pick({t:'win',i:1,n:0})"); p.wait_for_timeout(200); p.screenshot(path='/tmp/w8.png'); p.get_by_role('button',name='벽 정면',exact=True).click(); p.wait_for_timeout(200); p.screenshot(path='/tmp/w9.png'); b.close()
print('ERR',[e for e in ERR if 'parallel' not in e][:8])
