from et import *
import time
made=json.load(open('/tmp/made2.json'))
with sync_playwright() as pw:
    b,p=page(pw); REQ=[]; p.on('request',lambda r:REQ.append(r.url)); 
    p.evaluate("c=>{ed.setConfig(c)}",made); B(p,'집 고치기'); p.wait_for_timeout(1500); T(p,'가구'); B(p,'내 3D 파일')
    i=p.get_by_label('파일 주소')
    for u in ['/local/chair.glb','/local/chairmm.glb','/local/draco.glb','/local/extimg.glb','/local/broken.glb','/local/html.glb','/local/empty.glb','/local/big.glb','/local/none.glb','http://evil.example/a.glb','//evil.example/a.glb','/\\evil.example/a.glb','/local/a.js','javascript:alert(1)','']:
        i=p.get_by_label('파일 주소'); i.fill(u); B(p,'불러오기'); p.wait_for_timeout(1500)
        print(u,'→',p.evaluate("ed.sd.querySelector('[role=status]')?.textContent+' | '+(ed.hE.textContent||'')")); 
        p.evaluate("ed.setTool(null)")
    print('외부 접속',[x for x in REQ if '127.0.0.1' not in x and not x.startswith(('blob:','data:'))])
    p.get_by_label('파일 주소').fill('/local/chairmm.glb'); B(p,'불러오기'); p.wait_for_timeout(500); q=made['rooms'][0]['rects'][0]; tap(p,(q[0]+q[2])/2,(q[1]+q[3])/2); p.wait_for_timeout(300)
    f=lambda:p.evaluate("ed.d.furniture.at(-1)"); print('놓음',f())
    w=p.get_by_label('폭 (m)'); w.fill('1.0'); w.press('Enter'); print('폭 1',f()['dm']); p.get_by_label('폭, 깊이, 높이를 따로 바꾸기').check(); h=p.get_by_label('높이 (m)'); h.fill('0.9'); h.press('Enter'); print('높이만',f()['dm']); p.screenshot(path='/tmp/g1.png')
    p.evaluate("ed.edit(()=>{ed.d.furniture.push({k:'glb',url:'/local/none.glb',x:ed.d.furniture.at(-1).x+1.2,z:ed.d.furniture.at(-1).z,dm:[.5,.8,.5]})})"); p.evaluate("ed.pick({t:'fur',i:ed.d.furniture.length-1})"); p.wait_for_timeout(600); print('없는 파일 알림',p.locator('.sd .er').all_text_contents())
    B(p,'3D로 보기'); p.wait_for_timeout(9000); p.screenshot(path='/tmp/g2.png'); print('ERR',ERR); json.dump(p.evaluate('ed.out()'),open('/tmp/glbhouse.json','w')); b.close()
