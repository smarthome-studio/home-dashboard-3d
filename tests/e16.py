from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:400]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,700,1000); p.set_default_timeout(8000); c=json.load(open('/tmp/made.json')); c['rooms'][0]['name']='백업 거실'; ms=[]; p.on('dialog',lambda d:(ms.append(d.message),d.accept()))
    p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c)
    with p.expect_download() as d: B(p,'백업 받기')
    d.value.save_as('/tmp/bk.json'); q=json.load(open('/tmp/bk.json')); ok('백업 파일이 지금 설정과 똑같음',q==p.evaluate('ed.c'))
    p.evaluate("()=>{ed.setConfig({type:'x',rooms:[],devices:[]})}"); p.wait_for_timeout(100); f=p.locator('input[aria-label="백업 파일"]'); f.set_input_files('/tmp/bk.json'); p.wait_for_timeout(900); n=p.evaluate('ed.c'); ok('백업을 불러오면 하나도 빠짐없이 되돌아옴',{k:v for k,v in n.items() if k!='type'}=={k:v for k,v in q.items() if k!='type'} and p.evaluate('out.length')>0,(list(n),list(q)))
    open('/tmp/bad.json','w').write('{"rooms":"<img src=x onerror=alert(1)>"}'); p.locator('input[aria-label="백업 파일"]').set_input_files('/tmp/bad.json'); p.wait_for_timeout(600); ok('틀린 파일은 지금 집을 바꾸지 않음',p.evaluate("ed.c.rooms[0]?.name")=='백업 거실',ms); p.screenshot(path='/tmp/bk.png'); b.close()
print('ERR',[e for e in ERR if 'parallel' not in e][:4])
print('실패',bad); sys.exit(bool(bad))
