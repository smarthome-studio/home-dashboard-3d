from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:400]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,700,1000,draw=False); p.set_default_timeout(8000); c=json.load(open(FX+'made.json')); c['rooms'][0]['name']='백업 거실'; ms=[]; p.on('dialog',lambda d:(ms.append(d.message),d.accept()))
    p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c)
    with p.expect_download() as d: B(p,'백업 받기')
    d.value.save_as(TMP+'bk.json'); q=json.load(open(TMP+'bk.json')); ok('백업 파일이 지금 설정과 똑같음',q==p.evaluate('ed.c'))
    p.evaluate("()=>{ed.setConfig({type:'x',rooms:[],devices:[]})}"); settle(p,100); f=p.locator('input[aria-label="백업 파일"]'); f.set_input_files(TMP+'bk.json'); settle(p,900); n=p.evaluate('ed.c'); ok('백업을 불러오면 하나도 빠짐없이 되돌아옴',{k:v for k,v in n.items() if k!='type'}=={k:v for k,v in q.items() if k!='type'} and p.evaluate('out.length')>0,(list(n),list(q)))
    open(TMP+'bad.json','w').write('{"rooms":"<img src=x onerror=alert(1)>"}'); p.locator('input[aria-label="백업 파일"]').set_input_files(TMP+'bad.json'); settle(p,600); ok('틀린 파일은 지금 집을 바꾸지 않음',p.evaluate("ed.c.rooms[0]?.name")=='백업 거실',ms); p.screenshot(path=TMP+'bk.png'); b.close()
print('ERR',[e for e in ERR if 'parallel' not in e][:4])
print('실패',bad); sys.exit(bool(bad))
