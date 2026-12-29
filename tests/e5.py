from et import *
import sys
def F(p,l,v): e=p.get_by_label(l,exact=True).first; e.fill(str(v)); e.press('Enter')
def Col(p,l,v): p.evaluate("([l,v])=>{const i=[...ed.sd.querySelectorAll('input[type=color]')].find(e=>e.getAttribute('aria-label')===l);i.value=v;i.dispatchEvent(new Event('change'))}",[l,v])
with sync_playwright() as pw:
    b,p=page(pw,1280,900); p.set_default_timeout(8000); c=json.load(open('/tmp/made.json')); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); p.wait_for_function('ed.sd.textContent.length>5'); p.wait_for_timeout(800)
    T(p,'문·창문'); p.evaluate("ed.pick({t:'win',i:1})"); F(p,'바닥에서 창틀까지 높이 (m)',1.2); F(p,'바닥에서 창문 윗단까지 높이 (m)',1.8); Col(p,'창틀 색','#3a2a20'); print('창',D(p)['windows'][1])
    di=p.evaluate("ed.d.furniture.findIndex(f=>f.o)"); p.evaluate("i=>ed.pick({t:'door',i})",di); F(p,'문 높이 (m)',1.9); F(p,'문턱 높이 (cm)',6); Col(p,'문 색','#7a4a2a'); Col(p,'문틀 색','#ffffff'); print('문',D(p)['furniture'][di])
    B(p,'뚫린 통로') if 0 else p.evaluate("ed.setTool({k:'open',o:'pass'})"); tap(p,8,4.4); F(p,'통로 높이 (m)',2); print('통로',D(p)['plan']['pass'])
    T(p,'방'); p.evaluate("ed.pick({t:'room',i:1,n:0})"); Col(p,'벽 색','#8fb0a0'); Col(p,'바닥 색','#5a4030'); F(p,'바닥 단 높이 (cm, 낮으면 −)',15); d=D(p); print('방',d['rooms'][1],'침대',[f.get('gy') for f in d['furniture'] if f['k']=='bed'])
    p.evaluate("ed.pick({t:'room',i:2,n:0})"); p.get_by_label('벽 무늬').select_option('btile6'); p.evaluate("ed.pick(null)"); p.locator('summary').filter(has_text='집 전체').click(); F(p,'천장 높이 (m)',2.7); Col(p,'바깥벽 색','#a05a40'); print('천장',D(p).get('height'),[v['p'] for v in D(p)['devices'][:3]])
    T(p,'가구'); i=p.evaluate("ed.d.furniture.findIndex(f=>f.k==='sofa2')"); p.evaluate("i=>ed.pick({t:'fur',i})",i); Col(p,'색 1','#a03030'); F(p,'폭 (m)',1.8); print('소파',D(p)['furniture'][i]); p.screenshot(path='/tmp/h2.png')
    p.evaluate("ed.pick(null)"); q=p.get_by_placeholder('이름으로 찾기 (예: 소파, 센서)'); 
    for n,x,z,h in (('스탠드',5,1.2,2.0),('벽걸이 에어컨',1,2.2,None),('도어록',5.45,3.2,None)):
        q=p.get_by_placeholder('이름으로 찾기 (예: 소파, 센서)'); q.fill(n); B(p,n); tap(p,x,z); 
        if h: F(p,'높이 (m)',h); 
        f=D(p)['furniture'][-1]; print(n,f,p.evaluate("ed.sd.querySelectorAll('input[type=number]')[3].value")); p.evaluate("ed.pick(null)")
    p.evaluate("ed.fq='';ed.fc='IoT·센서';ed.side()"); p.wait_for_timeout(200); p.screenshot(path='/tmp/h1.png')
    T(p,'기기'); p.evaluate("ed.pick({t:'dev',i:2,n:0})"); B(p,'띠 조명(간접등)'); F(p,'바닥에서 높이 (m)',0.4); F(p,'띠 길이 (m)',3); print('띠',D(p)['devices'][2]); p.screenshot(path='/tmp/h3.png')
    B(p,'3D로 보기'); p.wait_for_function("ed.v3&&ed.v3.v&&ed.v3.v.up",timeout=120000); p.wait_for_timeout(2500); p.screenshot(path='/tmp/h4.png'); B(p,'3D로 보기'); B(p,'완료'); o=p.evaluate('out.at(-1)'); json.dump(o,open('/tmp/made2.json','w'),ensure_ascii=False); b.close()
    # 162종 전부
    b,p=page(pw,900,700); p.evaluate("""async()=>{const m=await import('/hacsfiles/home-dashboard-3d/home-dashboard-3d-assets.js');document.getElementById('r').remove();window.k=document.createElement('home-dashboard-3d');document.body.append(k);window.N=m.ITEMS.length;k.setConfig({face:180,rooms:[{id:'a',name:'a',rects:[[0,0,26,26]]}],walls:[],devices:[],furniture:m.ITEMS.map((q,i)=>({...q[3],k:q[1].split('#')[0],x:1+(i%13)*1.9,z:1+Math.floor(i/13)*1.9,sc:[1.1,.9,1],tn:{[q[6][0]]:'#ff8800'}}))});k.hass=H}"""); p.wait_for_function('k.v&&k.v.up',timeout=200000); print('전부',p.evaluate('N'),p.evaluate("(()=>{let n=0;k.v.sc.traverse(m=>{const q=m.geometry?.attributes?.position;if(q&&[...q.array].some(Number.isNaN))n++});return n})()")); b.close()
print('ERR',[e for e in ERR if 'parallel' not in e][:8])
