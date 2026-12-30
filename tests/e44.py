"""예전에 고쳤지만 지키는 시험이 없던 것: 화면이 바빠도 3D가 만들어짐, 대시보드 편집 중의 높이, 방 밖의 거울 가구, 이름표와 옛 설정이 이상한 방, 다시 열어도 남는 것 없음"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:600]); c or bad.append(n)
MK="""async([c,o])=>{window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:900px;height:600px';window.cw=v;Object.assign(v,o||{});v.setConfig(structuredClone(c));v.hass=H;document.body.append(v)}"""
UP="()=>cw.v?.up"
C={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]},{'id':'b','name':'방','rects':[[5,0,9,4]]}],'plan':{'auto':True},'devices':[{'e':'light.living','r':'a','n':'등','p':[2,2]}],
   'furniture':[{'k':k,'x':1+i%7,'z':1+(i//7)*.9} for i,k in enumerate(['sofa','bed','plant','shelf','lowtv','desk','chair']*3)]}
with sync_playwright() as pw:
    b,p=page(pw,1100,900,draw=False); p.set_default_timeout(60000)
    # 1) 화면이 바쁨: 장면마다 0.4초씩 다른 일이 차지함. 늘 조금씩만 일하면 한 장에 12ms밖에 못 나아가 40초가 지나도 안 뜸
    # 시간이 아니라 '몇 장 만에 다 만드는지'로 판정함 (컴퓨터가 느려도 같음)
    p.evaluate("()=>{window.fr=0;window.busy=true;const f=()=>{if(!window.busy)return;const t=performance.now();while(performance.now()-t<400);window.fr++;requestAnimationFrame(f)};requestAnimationFrame(f)}")
    p.evaluate("()=>{window.fr=0}"); p.evaluate(MK,[C,None])
    try: p.wait_for_function(UP,timeout=60000); up=True
    except Exception: up=False
    n=p.evaluate("()=>{window.busy=false;return fr}"); print('   걸린 장수',n); ok('화면이 바빠도(한 장에 0.4초) 45장 안에 3D가 뜸',up and n<45,[up,n,p.evaluate('cw.v?.pg')])
    # 2) 대시보드 편집 중에는 카드 밑의 단추가 화면 안에 들어오게 낮아지고, 휠은 페이지를 움직임
    p.evaluate("(c)=>{document.documentElement.style.setProperty('--header-height','56px')}",C)
    p.evaluate("()=>{cw.style.height=''}"); H0=p.evaluate("cw.v.shadowRoot.querySelector('.st').offsetHeight"); p.evaluate("cw.editMode=true"); H1=p.evaluate("cw.v.shadowRoot.querySelector('.st').offsetHeight"); vh=p.evaluate("innerHeight")
    ok('편집 중: 카드와 그 밑의 단추 줄(72px)이 화면 안에',H1+56+72<=vh and H1>=360,[H0,H1,vh])
    WH="()=>{const e=new WheelEvent('wheel',{deltaY:50,bubbles:true,cancelable:true});cw.v.shadowRoot.querySelector('canvas:not(.pv):not(.px)').dispatchEvent(e);return e.defaultPrevented}"
    ok('편집 중에는 휠이 페이지를 움직임',p.evaluate(WH)==False); p.evaluate("cw.editMode=false"); ok('편집이 끝나면 휠은 집을 키움',p.evaluate(WH)==True); ok('편집이 끝나면 높이가 돌아옴',p.evaluate("cw.v.shadowRoot.querySelector('.st').offsetHeight")==H0)
    # 3) 거울 달린 가구를 방 밖에, 빈 방에, 없는 방에 놓아도 그려지고 오류가 없음
    K=[{'k':'wallcab','mir':1},{'k':'bicab','n':3,'mi':1},{'k':'styler'}]; F=[{**k,'x':x,'z':z,**({'room':r} if r else {})} for k in K for x,z,r in ((2,2,None),(20,20,None),(3,1,'zz'),(12,2,'e'))]
    ERR.clear(); p.evaluate(MK,[{**C,'rooms':C['rooms']+[{'id':'e','name':'빈 방','rects':[]}],'furniture':F},None]); p.wait_for_function(UP)
    ok('거울 가구가 어디에 있어도 오류 없이 다 그려짐',not [e for e in ERR if ('home3d' in e and 'rects가' not in e) or 'PAGE' in e] and p.evaluate("cw.v.mirs.length")==len(F),[ERR[:3],p.evaluate("cw.v.mirs.length"),len(F)])
    # 4) 이름이 없거나 모르는 이름의 방, 숫자인 이름, 같은 이름
    for nm in (None,'','ㅁㄴㅇ',12,'거실'):
        c=json.loads(json.dumps(C)); c['rooms'][1]['name']=nm; nm is None and c['rooms'][1].pop('name'); ERR.clear(); p.evaluate(MK,[c,None]); p.wait_for_function(UP); r=p.evaluate("(c)=>{ed.setConfig(c);ed.open();const n=ed.d?.rooms.length;ed.shut();return n}",c)
        ok(f'방 이름이 {nm!r}여도 카드와 편집 화면이 뜸',r==2 and not [e for e in ERR if 'PAGE' in e],[r,ERR[:3]])
    # 5) 여러 번 떼고 붙여도 그림판이 쌓이지 않음 (브라우저는 16개까지만 줌)
    ERR.clear()
    for i in range(20): p.evaluate(MK,[C,None]); real(p,30 if i%2 else 300,'만드는 도중에(30ms) 또는 만든 직후에(300ms) 다시 여는 것이 시험이라 기다리면 안 됨')
    p.wait_for_function(UP); ok('스무 번 다시 만들어도 "그림판이 너무 많다"는 경고가 없음',not [e for e in ERR if 'Too many active WebGL' in e or 'PAGE' in e],ERR[:3])
    # 7) 상태를 모르는 커튼·차고문은 열렸다고 하지 않음. 위치를 알면 그 위치로
    CV=lambda st,pos=None:{'entity_id':'cover.t','state':st,'attributes':{'friendly_name':'문','device_class':'garage',**({} if pos is None else {'current_position':pos})},'last_changed':'2026-12-28T10:00:00Z','last_updated':'2026-12-28T10:00:00Z'}
    for st,pos,want in (('unknown',None,(False,0,True)),('unknown',40,(True,40,False)),('open',None,(True,100,False)),('closed',None,(False,0,False)),('opening',0,(True,0,False)),('open',30,(True,30,False))):
        p.evaluate("(s)=>{H.states['cover.t']=s}",CV(st,pos)); p.evaluate(MK,[{**C,'devices':[{'e':'cover.t','r':'a','n':'차고문','p':[2,2]}]},None]); p.wait_for_function(UP)
        r=p.evaluate("()=>{const v=cw.v,d=v.devs.find(q=>q.e==='cover.t'),L=v.lab(d);return [!!L.on,v.cvAt('cover.t'),v.lost(d),L.t]}") if p.evaluate("typeof cw.v.lab==='function'") else p.evaluate("()=>{const v=cw.v,d=v.devs.find(q=>q.e==='cover.t');return [null,v.cvAt('cover.t'),v.lost(d),v.shadowRoot.querySelector('.pn').innerText]}")
        ok(f'커튼·차고문 상태 {st}, 위치 {pos}',(r[0] is None or r[0]==want[0]) and (r[1],r[2])==want[1:],r)
    # 8) 도면 사진: 먼저 고른 큰 사진이 늦게 읽혀도 나중에 고른 것이 남음. 브라우저에 저장하지 못하면 알려 줌
    r=p.evaluate("""async(c)=>{ed.setConfig(c);ed.open();await __h3d.wait(100);const mk=async(w)=>{const q=document.createElement('canvas');q.width=w;q.height=40;q.getContext('2d').fillRect(0,0,9,9);return new File([await new Promise(r=>q.toBlob(r))],w+'.png',{type:'image/png'})};
      const A=await mk(60),B=await mk(90),o=window.createImageBitmap;let go;window.createImageBitmap=(f)=>f===A?new Promise(r=>{go=()=>r(o(f))}):o(f);const a=ed.load(A),b=ed.load(B);await b;go();await a;window.createImageBitmap=o;const w=ed.img.w;
      const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=()=>{throw new DOMException('x','QuotaExceededError')};await ed.load(A);await __h3d.wait(300);IDBObjectStore.prototype.put=put;const say=ed.say;await ed.load(B);await __h3d.wait(300);const s2=ed.say;ed.shut();return [w,say,s2]}""",C)
    ok('도면 사진을 연달아 고르면 마지막 것이 남음',r[0]==90,r); ok('도면 사진을 저장하지 못하면 알려 줌',r[1].startswith('도면 사진을 이 브라우저에') and not r[2].startswith('도면 사진을 이'),r)
    # 6) 날짜는 24시간이 아니라 달력으로 셈 (서머타임이 있는 곳)
    b.close(); src=open(ROOT+'src/engine.js').read(); i=src.index('const when = '); w=re.sub(r'\bh\$|\bel\b','0',src[i:src.index('\n',i)]); hm=re.search(r'const hm = .*',src); w=(hm.group(0) if hm else '')+'\n'+w
    import subprocess
    r=subprocess.run(['node','-e',w+";const R=Date;const at=(n,d)=>{globalThis.Date=class extends R{constructor(...a){a.length?super(...a):super(n)}static now(){return n}};const o=when(d);globalThis.Date=R;return o};const D=(...a)=>new R(...a).getTime();console.log(JSON.stringify([at(D(2027,2,15,0,30),D(2027,2,14,1,0)),at(D(2027,10,8,0,30),D(2027,10,7,0,10)),at(D(2027,2,14,23,30),D(2027,2,14,0,10))]))"],capture_output=True,text=True,env={**os.environ,'TZ':'America/New_York'}); ok('서머타임이 바뀌는 날에도 오늘·어제가 맞음',r.returncode==0 and [x[:2] for x in json.loads(r.stdout)]==['어제','어제','오늘'],[r.stdout,r.stderr[-300:]])
# 9) HA 로그: 이름·기기 id·주소·자리는 가리고, 원인을 찾을 오류 글과 파일 이름은 남김
s=open(ROOT+'src/engine.js').read(); i=s.index('const PRV = '); src=s[i:s.index('const brk = ',i)]
T=[('팝업 light.bed: TypeError: config.rooms is not iterable @ home-dashboard-3d.js?v=1:200:33','팝업 light.…: TypeError: config.rooms is not iterable @ home-dashboard-3d.js?v=1:200:33'),("undefined is not an object (evaluating 'this.sc.children')","undefined is not an object (evaluating 'this.sc.children')"),
   ('기기 "거실등"(switch.a)은 image.door','기기 "…"(switch.…)은 image.…'),('벽 사진 /local/우리집/a.jpg 을 불러오지 못함','벽 사진 /local/… 을 불러오지 못함'),('가구 sofa (x 3.2, z -1.5): bad','가구 sofa : bad'),('설정: 방 "안방"의 foo은(는) 쓰지 않는 속성이라','설정: 방 "…"의 foo은(는) 쓰지 않는 속성이라')]
r=subprocess.run(['node','-e',src+';console.log(JSON.stringify(JSON.parse(process.argv[1]).map((t)=>PRV(t,{"image.door":1}))))',json.dumps([t for t,_ in T])],capture_output=True,text=True); O=json.loads(r.stdout or '[]')
ok('로그에서 가릴 것만 가림',O==[w for _,w in T],[x for x in zip(O,[w for _,w in T]) if x[0]!=x[1]] or r.stderr[-300:])
print('실패',bad); sys.exit(bool(bad))
