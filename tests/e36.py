"""도면 사진을 깔고 따라 그리기, 폰에서 터치로 처음부터 그리기. 내부 명령 없이 누르고 끄는 것만으로"""
from et import *
from PIL import Image, ImageDraw
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
R="()=>ed.d.rooms.map(r=>r.rects[0].slice(0,4))"
def m(p,a,b):
    p.mouse.move(*a); p.mouse.down(); p.mouse.move((a[0]+b[0])/2,(a[1]+b[1])/2,steps=5); p.mouse.move(*b,steps=5); p.mouse.up(); p.wait_for_timeout(80)
im=Image.new('RGB',(1000,800),'white'); d=ImageDraw.Draw(im); [d.rectangle(q,outline='black',width=8) for q in ((100,100,500,500),(500,100,900,500),(100,500,900,700))]; PNG='/tmp/h3d-plan.png'; im.save(PNG)
def at(p,x,y): return p.evaluate("([x,y])=>{const r=ed.mp.getBoundingClientRect(),i=ed.img;return [r.left+(x/i.s-ed.v.x)*ed.v.s,r.top+(y/i.s-ed.v.z)*ed.v.s]}",[x,y])
with sync_playwright() as pw:
    b,p=page(pw,1280,900); B(p,'집 그리기'); p.wait_for_timeout(500)
    with p.expect_file_chooser() as fc: B(p,'도면 사진 고르기')
    fc.value.set_files(PNG); p.wait_for_function("ed.img?.w===1000"); p.wait_for_timeout(300); ok('도면 사진이 깔림',p.evaluate("ed.sv.querySelectorAll('image').length")==1)
    L=p.evaluate("()=>[...ed.sd.querySelectorAll('button')].map(b=>b.innerText.trim())"); k=[x for x in L if '길이' in x or '크기' in x]; ok('실제 크기를 맞추는 단추가 보임',len(k)>=1,L); B(p,k[0]); p.mouse.click(*at(p,104,300)); p.mouse.click(*at(p,896,300)); p.wait_for_timeout(200); i=p.get_by_label('실제 길이 (미터)'); i.fill('7.92'); B(p,'이 길이로 맞추기'); p.wait_for_timeout(200); s=p.evaluate("ed.img.s"); ok('적은 길이대로 도면 크기가 맞춰짐',abs(s-100)<1.2,s)
    m(p,at(p,104,104),at(p,500,500)); m(p,at(p,500,104),at(p,896,500)); m(p,at(p,104,500),at(p,896,696)); r=p.evaluate(R); ok('도면을 따라 방 셋을 이어 그림',len(r)==3 and abs(r[0][2]-r[0][0]-4)<.15 and abs(r[1][0]-r[0][2])<.01 and abs(r[2][1]-r[0][3])<.01,r); ok('방이 도면과 같은 자리',abs(r[0][0]-1.04)<.12 and abs(r[2][3]-6.96)<.12,r); B(p,'그만 그리기'); B(p,'완료'); p.wait_for_timeout(300); c=p.evaluate("()=>JSON.stringify(out.at(-1))"); ok('저장한 설정에 도면 사진이 안 들어감','data:' not in c and len(c)<4000,len(c)); B(p,'집 고치기'); p.wait_for_timeout(700); ok('다시 열어도 도면이 남아 있음',p.evaluate("!!ed.img&&ed.d.rooms.length===3")); b.close()
    # 폰: 손가락으로
    b,p=page(pw,390,844,True); cd=p.context.new_cdp_session(p); t=lambda k,P: cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(P)]})
    def sw(a,b2,n=8):
        t('touchStart',[a]); [t('touchMove',[(a[0]+(b2[0]-a[0])*k/n,a[1]+(b2[1]-a[1])*k/n)]) for k in range(1,n+1)]; t('touchEnd',[]); p.wait_for_timeout(120)
    def tp(n,ex=True): p.get_by_role('button',name=n,exact=ex).first.tap(); p.wait_for_timeout(150)
    tp('집 그리기'); p.wait_for_timeout(600); g=p.evaluate("()=>{const r=ed.mp.getBoundingClientRect();return [r.left,r.top,r.width,r.height]}"); x,y=g[0],g[1]
    sw((x+60,y+60),(x+200,y+200)); r=p.evaluate(R); ok('폰: 손가락으로 첫 방',len(r)==1,r); sw((x+200,y+60),(x+320,y+200)); r2=p.evaluate(R); ok('폰: 이어서 옆방, 첫 방은 그대로',len(r2)==2 and r2[0]==r[0] and abs(r2[1][0]-r2[0][2])<.01,r2)
    s0=p.evaluate("ed.v.s"); t('touchStart',[(x+150,y+150),(x+220,y+150)]); [t('touchMove',[(x+150-k*6,y+150),(x+220+k*6,y+150)]) for k in range(1,8)]; t('touchEnd',[]); p.wait_for_timeout(150); ok('폰: 그리는 중에 두 손가락으로 확대, 방은 그대로',p.evaluate("ed.v.s")>s0*1.3 and p.evaluate(R)==r2,(s0,p.evaluate("ed.v.s"),p.evaluate(R)))
    tp('그만 그리기'); p.get_by_role('button',name='전체 보기').tap(); p.wait_for_timeout(200)
    h=p.evaluate("()=>{const q=ed.sv.querySelector('[data-h=r]').getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}"); a=p.evaluate(R); sw(h,(h[0]-40,h[1])); c=p.evaluate(R); ok('폰: 점을 끌어 방 크기 바꾸기',c[1][2]<a[1][2]-.3 and c[0]==a[0],(a,c))
    p.get_by_role('tab',name=re.compile('^문·창문')).tap(); p.wait_for_timeout(200); tp('문'); q=p.evaluate("()=>{const r=ed.d.rooms[0].rects[0],m=ed.mp.getBoundingClientRect();return [m.left+(r[2]-ed.v.x)*ed.v.s,m.top+((r[1]+r[3])/2-ed.v.z)*ed.v.s]}"); p.touchscreen.tap(*q); p.wait_for_timeout(200); ok('폰: 문 놓기',p.evaluate("ed.d.furniture.filter(f=>f.o).length")==1,p.evaluate("ed.say"))
    p.get_by_role('tab',name=re.compile('^방')).tap(); p.wait_for_timeout(200); q=p.get_by_role('button',name=re.compile('가구 채우기')); q.first.scroll_into_view_if_needed(); q.first.tap(); p.wait_for_function("ed.d.furniture.some(f=>!f.o)",timeout=15000); p.wait_for_timeout(300); f=p.evaluate("()=>{const i=ed.d.furniture.findIndex(f=>f.k==='sofa');const f=ed.d.furniture[i]||ed.d.furniture.find(f=>!f.o),m=ed.mp.getBoundingClientRect();return [f.k,f.x,f.z,m.left+(f.x-ed.v.x)*ed.v.s,m.top+(f.z-ed.v.z)*ed.v.s]}"); sw(f[3:],(f[3]+30,f[4]+4)); c=p.evaluate("(k)=>{const f=ed.d.furniture.find(f=>f.k===k);return [f.x,f.z]}",f[0]); ok('폰: 채운 가구를 손가락으로 옮기기',abs(c[0]-f[1])>.15,(f,c))
    n=p.evaluate("ed.d.furniture.length"); p.set_viewport_size({'width':844,'height':390}); p.wait_for_timeout(500); ok('폰을 돌려도 그대로이고 완료 단추가 보임',p.evaluate("ed.d.furniture.length")==n and p.get_by_role('button',name='완료',exact=True).is_visible()); p.screenshot(path='/tmp/w/ph.png') if os.path.isdir('/tmp/w') else None; tp('완료'); p.wait_for_timeout(300); ok('폰: 저장됨',p.evaluate("out.at(-1).rooms.length")==2); ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
