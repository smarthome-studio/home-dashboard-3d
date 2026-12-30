"""실제 HA와 손가락 점검에서 나온 것: 방이 아닌 구역, 기기 한꺼번에 넣기, 저장 뒤 확인할 것, 길게 누른 뒤 떼기, 흔들린 누르기, 탭 바꾸면 팝업 닫기"""
from et import *
import time
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,1280,900); p.set_default_timeout(20000)
    r=p.evaluate("""async()=>{const A={},E={},S={...H.states};const add=(a,n,L)=>{A[a]={name:n};L.forEach(([e,x],i)=>{const id=e+'.'+a+i;S[id]={entity_id:id,state:'on',attributes:{friendly_name:n+' '+(x.n||'기기'+i),...x}};E[id]={entity_id:id,area_id:a}})};
      const l=['light',{supported_color_modes:['onoff']}],w=['weather',{}];add('a','거실',[l,l,['sensor',{device_class:'carbon_dioxide',n:'이산화탄소'}],['cover',{}],['fan',{}]]);add('b','주방',[l,l]);add('c','안방',[l,l]);add('d','할머니방',[l,l,l]);add('e','옷방',[l]);add('f','안방 드레스룸',[l]);add('g','안방 화장실',[l]);add('h','할머니방 화장실',[l]);add('i','현관',[l]);add('j','펜트리',[l]);add('k','날씨',[['sensor',{device_class:'temperature'}]]);add('m','마트 정보',[]);add('n','비활성화 계절 가전',[]);add('o','안방 발코니',[l]);add('q','모임',[]);
      window.H2={...H,areas:A,entities:E,devices:{},states:S};ed.hass=H2;ed.setConfig({type:'custom:home-dashboard-3d',rooms:[],devices:[]});await ed.small?.();return 1}""")
    p.get_by_role('button',name='자동으로 만들기').click(); p.get_by_role('button',name='이 구조로 집 만들기').click(); p.wait_for_function('out.length>0'); c=p.evaluate('out.at(-1)'); N=[r['name'] for r in c['rooms']]
    ok('방이 아닌 구역은 방이 되지 않음',not [n for n in N if n in ('날씨','마트 정보','비활성화 계절 가전','모임')],N); ok('실제 방은 모두 제 이름으로',all(n in N for n in ('거실','주방','안방','할머니방','옷방','안방 드레스룸','안방 화장실','할머니방 화장실','현관')),N)
    R={r['id']:r['name'] for r in c['rooms']}; AR=p.evaluate("Object.fromEntries(Object.values(H2.entities).map(e=>[e.entity_id,H2.areas[e.area_id].name]))"); W=[(R[d['r']],AR[d['e']]) for d in c['devices'] if d['e'] in AR and R[d['r']]!=AR[d['e']]]; ok('기기가 다른 방에 들어가지 않음',all(a[1] in ('펜트리','안방 발코니') for a in W) and ('안방','안방 발코니') in W,W); ok('이산화탄소 센서도 들어감','co2' in json.dumps(c['info']['air']) and not [w for w in p.evaluate("(()=>{const r=ed.vet(structuredClone(ed.c));return [...r.er,...r.wa]})()") if '정보' in w],(c['info'],p.evaluate("ed.vet(structuredClone(ed.c))")))
    r=p.evaluate("()=>{const c={type:'custom:home-dashboard-3d',rooms:[{id:'x',name:'거실',rects:[[0,0,4,4]]}],info:{air:{x:{co:'sensor.a2',t:'sensor.k0'}}}};const v=ed.vet(c);return [v.er,v.wa.filter(w=>/정보|co/.test(w)),c.info.air.x]}"); ok('예전에 co로 저장된 이산화탄소 센서도 읽음',not r[0] and not r[1] and r[2].get('co2')=='sensor.a2',r)
    r=p.evaluate("""async()=>{out.length=0;ed.setConfig({type:'custom:home-dashboard-3d',rooms:[{id:'x',name:'거실',rects:[[0,0,4,4]]},{id:'y',name:'할머니방',rects:[[4,0,7,4]]},{id:'z',name:'빈방',rects:[[7,0,9,4]]}],windows:[[1,3.95,3,4.15,0.9]],devices:[]});ed.open();await new Promise(r=>setTimeout(r,300));ed.tab='dev';ed.all();const b=[...ed.shadowRoot.querySelectorAll('button')].find(b=>/한꺼번에/.test(b.textContent));const t=b?.textContent;b?.click();const D=ed.d.devices;const inR=D.every(v=>{const q=ed.d.rooms.find(r=>r.id===v.r).rects[0];return v.p[0]>=q[0]&&v.p[0]<=q[2]&&v.p[1]>=q[1]&&v.p[1]<=q[3]});const n=D.length;return {t,n,inR,cv:D.find(v=>v.e.startsWith('cover'))?.p}}""")
    ok('직접 그린 집에 이름 같은 구역의 기기를 한 번에',r['t'] and r['n']==7 and r['inR'] and r['cv'][1]>3.5,r)
    # 시작 화면에서 이상한 답을 붙여 넣으면 저장한 뒤에도 확인할 것이 보임
    p.evaluate("""()=>{window.saved=null;document.body.innerHTML='';const W=H.callWS;H.callWS=async(q)=>{if(q.type==='lovelace/config')return saved||{strategy:{type:'custom:home-dashboard-3d'}};if(q.type==='lovelace/config/save'){saved=q.config;sessionStorage.setItem('t_saved',JSON.stringify(saved));return}return W(q)};const v=document.createElement('home-dashboard-3d');v.setConfig({type:'custom:home-dashboard-3d',rooms:[],start:true});v.hass=H;document.body.append(v);window.st=v}"""); p.wait_for_function("st.bE?.shadowRoot?.querySelector('.ai textarea')")
    Y='rooms: [{id: a, name: 거실, rects: [[0,0,4,4]]},{id: b, name: 안방, rects: [[3,0,7,4]]}]\\ndevices: [{e: light.living, r: a, n: 등, p: [1,1]}]'
    # 저장하면 카드가 0.3초 뒤 화면을 새로 고침. 시험도 실제처럼 그 새 화면에서 이어서 봄
    with p.expect_navigation(): p.evaluate("(y)=>{const r=st.bE.shadowRoot;r.querySelector('.ai').open=true;r.querySelector('.ai textarea').value=y;[...r.querySelectorAll('.ai button')].find(b=>/붙여 넣은/.test(b.textContent)).click()}",Y.replace('\\n','\n'))
    p.wait_for_function("sessionStorage.getItem('t_saved')&&window.up")
    n0=json.loads(p.evaluate("sessionStorage.getItem('hd3d_warn')") or '{}'); p.evaluate("(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.st2=v}",p.evaluate("JSON.parse(sessionStorage.getItem('t_saved')).views[0].cards[0]")); p.wait_for_function("st2.v?.S?.querySelector('.wnb')"); r=p.evaluate("st2.v.S.querySelector('.wnb').textContent"); ok('저장해 화면이 새로 그려져도 확인할 것이 보임','겹칩니다' in r and n0.get('L'),(r,n0)); p.evaluate("[...st2.v.S.querySelectorAll('.wnb button')].at(-1).click()"); ok('닫으면 다시 나오지 않음',not p.evaluate("sessionStorage.getItem('hd3d_warn')||st2.v.S.querySelector('.wnb')"))
    b.close()
    b,p=page(pw,390,844,True); c=json.load(open(ROOT+'tests/fixtures/auto.json'))
    p.evaluate("""(c)=>{for(const v of c.devices)H.states[v.e]||={entity_id:v.e,state:'on',attributes:{friendly_name:v.n||v.e},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};for(let i=0;i<14;i++){const e=(i===13?'fan':'light')+'.z'+i;H.states[e]={entity_id:e,state:'off',attributes:{friendly_name:'등 '+i,supported_color_modes:i%2?['brightness']:['onoff'],brightness:120},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};c.devices.push({e,r:c.rooms[3].id,n:'등 '+i,p:[1+i*.1,1]})}document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;window.RR=c.rooms[3].id}""",c); p.wait_for_function("card.v?.up",timeout=60000); p.wait_for_timeout(500); p.evaluate("()=>{card.v.R.render=()=>{};card.v.pick(RR);card.v.setLv(2)}"); p.wait_for_timeout(600)
    cd=p.context.new_cdp_session(p); CL="()=>calls.map(c=>JSON.stringify(c)).filter(c=>!/forecast|system_log/.test(c))"
    def press(x,y,ms,dx=0,dy=0):
        e=lambda k,P: cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':a,'y':q} for a,q in P]}); e('touchStart',[(x,y)])
        if dx or dy: p.wait_for_timeout(40); e('touchMove',[(x+dx,y+dy)])
        if ms=='pop':
            try: p.wait_for_function('!!card.v.pop',timeout=5000)
            except Exception: print('팝업이 안 뜸. 누른 곳',(x,y),p.evaluate("([x,y])=>{const e=(card.v.shadowRoot||card.shadowRoot).elementFromPoint(x,y);return {gap:Math.round(performance.now()-(card.v.dT??-1e9)),el:e?.className,tx:e?.closest('.tp,.cl')?.textContent?.slice(0,20),lv:card.v.lv,ev:window.EV}}",[x,y]),flush=True)
            p.wait_for_timeout(150) # 사람처럼 팝업이 뜬 것을 보고 뗌 (느린 컴퓨터는 한 장 그리는 데 1초가 넘음)
        else: p.wait_for_timeout(ms)
        e('touchEnd',[]); p.wait_for_timeout(500)
    def tile(k): return p.evaluate("""(k)=>{const V=card.v,b=[...V.bd.querySelectorAll('.cl .tp')].find(b=>b.textContent.includes(k));b.scrollIntoView({block:'end'});const r=b.getBoundingClientRect();return [r.x+r.width*.6,r.y+r.height/2]}""",k)
    p.evaluate("()=>{window.EV=[];for(const n of ['pointerdown','pointermove','pointerup','pointercancel','contextmenu','click','scroll'])card.v.S.addEventListener(n,e=>EV.length<40&&EV.push([n,Math.round(performance.now()),Math.round(e.timeStamp),e.clientX|0,e.clientY|0,(e.composedPath()[0].closest?.('.tp,.cl')||{}).textContent?.slice(0,12)]),true)}")
    q=tile('등 12'); p.wait_for_timeout(200); q=tile('등 12'); p.evaluate('calls.length=0'); press(*q,'pop'); r=p.evaluate("()=>[!!card.v.pop,("+CL+")()]"); ok('조명을 길게 눌렀다 떼면 팝업만 열리고 단추는 안 눌림',r[0] and not r[1],r)
    SL="()=>{window.R0=requestAnimationFrame;window.requestAnimationFrame=f=>setTimeout(()=>R0(f),1500)}"; SB="()=>{window.requestAnimationFrame=R0;card.v.popEnd?.()}"
    for ms,n in ((1000,'화면이 바쁠 때 길게 눌러도 팝업이 열리고 조명은 안 켜짐'),(90,'화면이 바쁠 때 짧게 누르면 조명만 켜짐')):
        p.evaluate('()=>card.v.popEnd?.()'); p.wait_for_timeout(500); q=tile('등 12'); p.evaluate('calls.length=0'); p.evaluate(SL); press(*q,ms); r=p.evaluate("()=>[!!card.v.pop,("+CL+")()]"); p.evaluate(SB); ok(n,r[0] and not r[1] if ms>500 else not r[0] and len(r[1])==1,r)
    p.wait_for_timeout(400); p.evaluate("()=>card.v.segB.find(b=>b.k==='조명').click()"); p.wait_for_timeout(300); ok('탭을 바꾸면 팝업이 닫힘',not p.evaluate('!!card.v.pop')); p.evaluate("()=>{card.v.layer='room';card.v.pick(RR);card.v.setLv(2)}"); p.wait_for_timeout(600)
    q=tile('등 13'); p.wait_for_timeout(200); q=tile('등 13'); p.evaluate('calls.length=0'); press(*q,750); r=p.evaluate("()=>[!!card.v.pop,("+CL+")()]"); ok('선풍기를 천천히 눌러도 팝업이 열림',r[0] and not r[1],r); p.evaluate('card.v.popEnd()'); p.wait_for_timeout(400)
    p.evaluate("()=>{card.v.h.connected=false;card.v.h.connection={}}"); q=tile('등 12'); p.evaluate('calls.length=0'); press(*q,60); ok('연결이 끊기면 명령을 보내지 않음',not p.evaluate(CL),p.evaluate(CL)); p.evaluate("()=>{delete card.v.h.connected;delete card.v.h.connection}")
    ok('화면 오류 없음',not [e for e in ERR if '설정' not in str(e)],ERR); b.close()
    # 3D 파일을 못 받았다가 되는 경우, 그래픽을 잃은 경우
    b,p=page(pw,900,700); c=json.load(open(ROOT+'tests/fixtures/auto.json')); n=[0]
    def rt(r):
        n[0]+=1
        r.abort() if n[0]<=1 else r.continue_()
    p.route('**/home3d-three*',rt); p.evaluate("(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v}",c)
    def wait(n,j):
        try: p.wait_for_function(j,timeout=90000); ok(n,True)
        except Exception as e: ok(n,False,e)
    wait('3D 파일을 못 받으면 도면으로 보여 줌',"card.v?.ld?.textContent.includes('간단한 도면')"); wait('조금 뒤 스스로 다시 받아 3D가 나옴',"card.v?.up")
    p.evaluate("()=>{window.o=card.v.R;o.getContext().getExtension('WEBGL_lose_context').loseContext()}"); wait('그래픽을 잃어도 스스로 다시 그림',"card.v.up&&card.v.R&&card.v.R!==o"); b.close()
print('실패',bad); sys.exit(bool(bad))
