from et import *
with sync_playwright() as pw:
    b,p=page(pw,700,1000); p.set_default_timeout(8000); c=json.load(open('/tmp/made.json')); c['rooms'][0]['name']='백업 거실'; ms=[]; p.on('dialog',lambda d:(ms.append(d.message),d.accept()))
    p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c)
    with p.expect_download() as d: B(p,'백업 받기')
    d.value.save_as('/tmp/bk.json'); q=json.load(open('/tmp/bk.json')); print('받기',d.value.suggested_filename,q==p.evaluate('ed.c'))
    p.evaluate("()=>{ed.setConfig({type:'x',rooms:[],devices:[]})}"); p.wait_for_timeout(100); f=p.locator('input[aria-label="백업 파일"]'); f.set_input_files('/tmp/bk.json'); p.wait_for_timeout(900); print('불러오기',p.evaluate("[ed.c.rooms[0]?.name,ed.c.furniture?.length,out.length]"),p.locator('details.ai p[role=status]').text_content())
    open('/tmp/bad.json','w').write('{"rooms":"<img src=x onerror=alert(1)>"}'); p.locator('input[aria-label="백업 파일"]').set_input_files('/tmp/bad.json'); p.wait_for_timeout(600); print('틀린 파일',p.evaluate("ed.c.rooms[0].name"),p.locator('details.ai p[role=status]').text_content(),ms); p.screenshot(path='/tmp/bk.png'); b.close()
print('ERR',[e for e in ERR if 'parallel' not in e][:4])
