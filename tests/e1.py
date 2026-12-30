"""빈 집에서 처음부터 그리기: 도면 배율, 방, 트인 방, 문·창문, 기기, 가구, 3D로 보기, 저장. 저장한 집(/tmp/made.json)은 다른 시험이 씀"""
from et import *
from PIL import Image,ImageDraw
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
near=lambda a,b,t=.1: len(a)==len(b) and all(abs(x-y)<=t for x,y in zip(a,b))
wall=lambda d,x,z: any(q[0]<x<q[2] and q[1]<z<q[3] for q in d['walls'])
im=Image.new('RGB',(900,700),'white');g=ImageDraw.Draw(im)
for q in ((50,50,450,650),(450,50,850,350),(450,350,850,650)): g.rectangle(q,outline='black',width=6)
im.save('/tmp/plan.png')
with sync_playwright() as pw:
    b,p=page(pw); p.set_default_timeout(6000); p.screenshot(path='/tmp/e0.png'); B(p,'집 그리기'); p.wait_for_timeout(300)
    # 도면: 400px = 5m
    p.locator('dialog input[type=file]').first.set_input_files('/tmp/plan.png'); p.wait_for_timeout(600)
    s=p.evaluate('ed.img.s'); B(p,'길이 맞추기'); tap(p,50/s,50/s); tap(p,450/s,50/s); p.get_by_label('실제 길이 (미터)').fill('5'); B(p,'이 길이로 맞추기'); s=p.evaluate('ed.img.s'); ok('도면 배율: 400칸이 5m',abs(s-80)<.5,s)
    p.screenshot(path='/tmp/e1.png'); B(p,'방 그리기')
    drag(p,(.63,.63),(5.62,8.12)); d=D(p); ok('끌어서 그린 방',len(d['rooms'])==1 and near(d['rooms'][0]['rects'][0],(.63,.63,5.62,8.12)),d['rooms'])
    p.evaluate("ed.pick(null)"); B(p,'방 하나 더 그리기'); drag(p,(5.7,.65),(10.6,4.4)); B(p,'침실')
    p.evaluate("ed.pick(null)"); B(p,'방 하나 더 그리기'); drag(p,(5.58,4.42),(10.6,8.1)); B(p,'주방')
    p.wait_for_timeout(100); R=D(p)['rooms']; q=[r['rects'][0] for r in R]; ok('방 이름과 서로 다른 id',[r['name'] for r in R]==['거실','침실','주방'] and len({r['id'] for r in R})==3,R)
    ok('조금 어긋나게 그려도 옆방에 딱 붙음',q[0][2]==q[1][0]==q[2][0] and q[1][3]==q[2][1],q); X=q[0][2]; W0=D(p); ok('방 사이와 바깥에 벽이 생김',all(wall(W0,x,z) for x,z in ((X,2),(X,6),(8,q[1][3]),(q[0][0]-.05,4),(8,q[1][1]-.05))),W0['walls'])
    p.get_by_label('거실').first.check(); d=D(p); G=[r.get('group') for r in d['rooms']]; ok('트인 방은 같은 묶음, 침실은 따로',G[0] and G[0]==G[2] and G[1]!=G[0],G); ok('트인 두 방 사이의 벽만 없어짐',not wall(d,X,6) and wall(d,X,2) and wall(d,8,q[1][3]),d['walls']); p.screenshot(path='/tmp/e2.png')
    T(p,'문·창문'); B(p,'문'); tap(p,5.62,2.5); f=[f for f in D(p)['furniture'] if f.get('o')]; ok('문이 누른 벽에 놓임',len(f)==1 and f[0]['k']=='leaf' and f[0]['o'][0]<X<f[0]['o'][2] and abs(f[0]['z']-2.5)<.1 and .7<f[0]['o'][3]-f[0]['o'][1]<1,f); ok('문 자리의 벽이 뚫림',not wall(D(p),X,2.5) and wall(D(p),X,3.6),D(p)['walls'])
    h=f[0]['hinge']; B(p,'경첩 반대로'); ok('경첩 반대로',D(p)['furniture'][0]['hinge']==-h,(h,D(p)['furniture'][0]))
    p.evaluate("ed.pick(null)"); B(p,'베란다 창'); tap(p,3,8.2); p.evaluate("ed.pick(null)"); B(p,'창문'); tap(p,10.7,2.5); w=D(p)['windows']
    ok('베란다 창은 바닥 가까이, 넓게',len(w)==2 and w[0][1]>=q[0][3]-.01 and w[0][2]-w[0][0]>2 and w[0][4]<.3 and w[0][0]<3<w[0][2],w); ok('창문은 허리 높이, 바깥벽에',w[1][0]>=q[1][2]-.01 and w[1][1]<2.5<w[1][3] and .6<w[1][4]<1.3,w); ok('창문 자리의 벽이 뚫림',not wall(D(p),3,8.2) and not wall(D(p),10.7,2.5),D(p)['walls'])
    p.evaluate("ed.pick(null)"); B(p,'창문'); tap(p,3,3); s=p.evaluate('ed.say'); ok('방 한가운데를 누르면 놓지 않고 알려 줌','벽' in s and len(D(p)['windows'])==2,(s,D(p)['windows'])); p.keyboard.press('Escape')
    a=D(p)['windows'][1][:]; p.evaluate("ed.pick({t:'win',i:1})"); drag(p,(10.7,2.5),(10.7,3.2)); d=D(p); w=d['windows'][1]; ok('창문을 끌면 벽을 따라 그만큼 움직임',near(w[:4],(a[0],a[1]+.7,a[2],a[3]+.7),.05) and abs((w[3]-w[1])-(a[3]-a[1]))<.002 and w[4:]==a[4:],(a,w)); ok('창문이 떠난 자리는 벽으로 메워짐',wall(d,10.7,a[1]+.2) and not wall(d,10.7,w[3]-.2),d['walls']); p.screenshot(path='/tmp/e3.png')
    T(p,'기기'); L=(('거실 메인등',3,3),('스탠드',1,7.6),('침실등',8,2.5),('거실 보일러',5.3,3.5),('에어컨',3,7.8),('실링팬',3,4),('드리미',5,7.5),('TV <1>',5.4,5.5),('냉장고 플러그',10,7.5))
    for n,x,z in L: p.evaluate("ed.pick(null)"); B(p,n); tap(p,x,z)
    V=D(p)['devices']; H=p.evaluate("Object.fromEntries(Object.values(H.states).map(s=>[s.attributes.friendly_name,s.entity_id]))"); I=[r['id'] for r in D(p)['rooms']]; ok('기기 아홉 개가 제 엔티티로, 누른 자리에',len(V)==9 and all(v['e']==H[n] and near(v['p'][:2],(x,z),.05) for v,(n,x,z) in zip(V,L)),V)
    ok('기기의 방은 놓인 자리의 방',[I.index(v['r']) for v in V]==[0,0,1,0,0,0,0,0,2],V); ok('이름에서 방 이름은 뺌',[v['n'] for v in V[:4]]==['메인등','스탠드','침실등','보일러'],V); M={v['e']:v for v in V}
    ok('밝기와 색온도는 되는 조명에만',M['light.stand'].get('dim') and M['light.stand'].get('ct')==[2200,6000] and not any(k in M[e] for e in('light.living','light.bed') for k in('dim','ct')),V); ok('난방만 되면 보일러, 냉방이 되면 운전 모드(끄기는 빼고)',M['climate.living'].get('boiler') is True and M['climate.ac'].get('modes')==['cool','dry'] and 'boiler' not in M['climate.ac'],V)
    ok('실수로 끄면 곤란한 것은 한 번 더 확인',M['switch.fridge'].get('confirm') is True and M['climate.living'].get('confirm') is True and not M['light.living'].get('confirm'),V); ok('높이: 청소기는 바닥, 실링팬은 천장 가까이',M['vacuum.rob']['p'][2]<.3 and M['fan.ceil']['p'][2]>1.8,V)
    p.evaluate("ed.pick({t:'dev',i:0,n:0})"); B(p,'등 자리 더 찍기'); tap(p,3,5); tap(p,3,6); B(p,'다 찍었습니다'); v=D(p)['devices'][0].get('pts') or []; ok('등 자리 세 곳',len(v)==3 and all(near(a[:2],c,.05) for a,c in zip(v,((3,3),(3,5),(3,6)))),v); p.screenshot(path='/tmp/e4.png')
    T(p,'가구'); p.wait_for_function('!!ed.sd.querySelector("input[type=search]")'); L=(('리클라이너 소파',1.3,4,0),('TV와 거실장',.8,6.8,0),('침대 (퀸)',9,2,1),('싱크대 (개수대·화구)',8,7.6,2),('식탁',7.8,5.8,2),('털 러그',2.8,4.5,0),('냉장고 (4도어)',10.1,7.4,2),('실링팬',3,4,0))
    for n,x,z,r in L: p.evaluate("ed.pick(null)"); p.get_by_placeholder('이름으로 찾기 (예: 소파, 센서)').fill(n); B(p,n); tap(p,x,z)
    p.evaluate('ed.fq=""'); F=[f for f in D(p)['furniture'] if not f.get('o')]; ok('가구 여덟 개가 누른 자리의 방에',[f['k'] for f in F]==['sofa2','tv','bed','counter','table2','shag','fridge','fan'] and all(f['room']==I[r] and abs(f['x']-x)<.35 and abs(f['z']-z)<.35 for f,(n,x,z,r) in zip(F,L)),F)
    K={f['k']:f for f in F}; c=K['counter']; ok('벽에 두는 가구는 벽을 등지고 붙음',all(K[k].get('r')==90 and abs(K[k]['x']-K[k]['d']/2-q[0][0])<.1 for k in('sofa2','tv')) and K['fridge'].get('r')==-90 and abs(K['fridge']['x']+K['fridge']['d']/2-q[2][2])<.1 and c.get('r')==180 and abs(c['z']+c['d']/2-q[2][3])<.1 and not K['bed'].get('r') and abs(K['bed']['z']-K['bed']['d']/2-q[1][1])<.2,F); ok('가운데 두는 가구는 누른 자리 그대로',near((K['table2']['x'],K['table2']['z'],K['shag']['x'],K['shag']['z']),(7.8,5.8,2.8,4.5),.05),F)
    p.evaluate("ed.pick({t:'fur',i:3})"); p.screenshot(path='/tmp/e5.png')
    B(p,'3D로 보기'); p.wait_for_function("ed.v3&&ed.v3.v&&ed.v3.v.up",timeout=120000); p.wait_for_timeout(2500); p.screenshot(path='/tmp/e6.png'); r=p.evaluate("[calls.length,ed.v3.v.devs.length,out.length]"); ok('3D로 보기에 기기가 다 나오고, HA로 보낸 것도 저장한 것도 없음',r==[0,9,0],r); B(p,'3D로 보기')
    d=D(p); B(p,'완료'); c=p.evaluate('out'); ok('완료를 누르면 한 번만 저장',len(c)==1,len(c)); c=c[-1]; open('/tmp/made.json.new','w').write(json.dumps(c,ensure_ascii=False)); os.replace('/tmp/made.json.new','/tmp/made.json'); ok('그린 것이 하나도 빠지지 않고 저장됨',all(c.get(k)==d[k] for k in('rooms','walls','windows','furniture','devices')) and c.get('weather')=='weather.home' and c.get('plan',{}).get('auto') is True,{k:(len(c.get(k) or []),len(d[k])) for k in('rooms','walls','windows','furniture','devices')}); r=[w for w in p.evaluate("(c)=>{const r=ed.vet(structuredClone(c));return [...r.er,...r.wa]}",c) if '이름이 HA와 다른' not in w]; ok('저장한 집은 카드의 형식 검사를 그대로 통과',not r,r); p.screenshot(path='/tmp/e7.png'); b.close()
E_=[e for e in ERR if 'parallel' not in e]; ok('콘솔 오류 없음',not E_,E_[:4])
print('실패',bad); sys.exit(bool(bad))
