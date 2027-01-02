"""무작위 조작(원숭이) 시험: 편집 화면과 카드를 씨앗으로 정한 순서대로 마구 조작하고, 한 걸음마다 지켜져야 할 것을 확인.
   SEED=씨앗(기본 1) STEPS=편집 화면 걸음 수(기본 260, 카드는 그 1/3) PORT=포트. 실패하면 씨앗과 줄인 순서를 보여 줌.
   한 번 실패한 걸음을 그대로 다시: REPLAY='[...]' HOUSE=small|tpl:a25|big SIZE=pc|phone python3 e42.py"""
import sys,os,time,json,random
sys.dont_write_bytecode=True
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
sys.path.insert(0,os.environ.get('TESTS') or HERE)
from et import *
SEED=int(os.environ.get('SEED','1')); STEPS=int(os.environ.get('STEPS','180')); T0=time.time(); LIMIT=float(os.environ.get('LIMIT','72'))
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:900]); c or bad.append(n)
MKJS=open(HERE+'mk.js').read() if os.path.exists(HERE+'mk.js') else open(os.path.dirname(os.path.abspath(__file__))+'/mk.js').read()
TPL=['원룸','15평 안팎','24평 (오래된','25평 방','34평 (베란다','34평 (방이 나란히','25평 타워형','34평 타워형 (ㄱ자','34평 타워형 (거실이','45평 안팎']
SMALL={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4]]},{'id':'b','name':'안방','rects':[[4,0,7,4]]}],'devices':[{'e':'light.living','r':'a','n':'등','p':[2,2]},{'e':'climate.living','r':'b','n':'보일러','p':[5,1]}],'furniture':[{'k':'sofa','x':1,'z':3},{'k':'bed','x':5.5,'z':2.5}],'windows':[[1,3.95,3,4.15,0.9]]}
_M=json.load(open(HERE+'fixtures/models.json')); SMALL={**_M,'devices':_M.get('devices') or [{'e':'light.living','r':_M['rooms'][0]['id'],'n':'등','p':[1,1]}],'furniture':_M['furniture']+[{'k':'sofa','x':1,'z':3}],'season':{'on':True,'deco':'pic','my':[{'id':'wedding','n':'결혼기념일','days':['6/14'],'before':2,'like':'spring','items':[{'k':'wine','at':'left'}]}]}} # 점검용: 새 기능이 모두 든 집
def big():
    R=[];D=[];F=[]
    for i in range(36):
        x=(i%6)*4;z=(i//6)*3.5;R.append({'id':'r%d'%i,'name':'방 %d'%i,'rects':[[x,z,x+4,z+3.5]]})
        for k in range(3): D.append({'e':'light.z%d'%(i*3+k),'r':'r%d'%i,'n':'등 %d'%(i*3+k),'p':[x+1+k,z+1]})
        for k,f in enumerate(('sofa','bed','plant','shelf')): F.append({'k':f,'x':x+.8+k*.8,'z':z+2.4})
    return {'type':'custom:home-dashboard-3d','rooms':R,'devices':D,'furniture':F}
INIT="""async(c)=>{for(const v of c?.devices||[])H.states[v.e]||={entity_id:v.e,state:'on',attributes:{friendly_name:v.n||v.e,supported_color_modes:['onoff']},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};
 MK.dlg.length=0;MK.dl.length=0;MK.yes=true;out.length=0;if(ed.dg)ed.shut();ed.aO=false;ed.aM='';ed.wOne=false;ed.sv2='look';ed.hass=H;ed.c=structuredClone(c||{type:'custom:home-dashboard-3d',rooms:[],devices:[]});ed.small();window.C00=JSON.stringify(ed.c)}"""
OPEN="async()=>{await ed.open();await __h3d.wait(90);ed.fitV();ed.draw()}"
# 걸음 앞의 상태
PRE="""()=>{const e=ed;window.P0={dg:!!e.dg,same:!!e.dg&&JSON.stringify(e.d)===e.t0&&!e.un,J:e.dg?JSON.stringify(e.d):null,C:JSON.stringify(e.c),out:out.length,sel:e.sel?{...e.sel}:null,tool:!!e.tool,ut:e.und?.at(-1),rt:e.red?.at(-1),un:e.und?.length||0,O:e.dg?MK.out(e.d):{},vw:e.vw||'',O2:e.dg&&e.d.rooms.length?JSON.stringify(e.out()):null};return 1}"""
# 걸음 뒤의 확인. op: {k:종류, pas:설정을 바꾸면 안 되는 걸음, mv:사람이 직접 옮긴 걸음}
CHK="""async(op)=>{const e=ed,P=P0,L=[],J1=e.dg?JSON.stringify(e.d):null,C1=JSON.stringify(e.c),D=e.dg?e.d:null;
 if(D){L.push(...MK.inv(D,e,'편집중 '));if(D.rooms.length)L.push(...MK.vet(e,e.out()).filter(x=>!((D.info?.sys||[]).some(g=>!g.r?.length)&&/\/info\/(sys|tab)/.test(x))/* 항목이 없는 새 카드는 완료할 때 물어봄 */).map(x=>'저장될 설정: '+x));L.push(...MK.inv(e.out(),e,'저장될 '))}L.push(...MK.inv(e.c,e,'저장된 '));if(e.dg&&e.mp){const r=e.mp.getBoundingClientRect();if(r.width<120||r.height<60)L.push('도면 자리가 없음: '+Math.round(r.width)+'x'+Math.round(r.height)+' 창 '+innerWidth+'x'+innerHeight);if(e.v3&&e.w3&&(e.w3.clientWidth<120||e.w3.clientHeight<60))L.push('3D 칸이 안 보임: '+e.w3.clientWidth+'x'+e.w3.clientHeight+' 창 '+innerWidth+'x'+innerHeight)}
 if(P.dg&&e.dg){const ch=J1!==P.J;
  if(op.k==='undo'){if(P.ut!==undefined&&J1!==P.ut)L.push('되돌리기가 앞의 설정과 다름: '+MK.paths(JSON.parse(P.ut),D).slice(0,3).join(' ; '))}
  else if(op.k==='redo'){if(P.rt!==undefined&&J1!==P.rt)L.push('다시 하기가 되돌리기 전과 다름: '+MK.paths(JSON.parse(P.rt),D).slice(0,3).join(' ; '))}
  else{if(op.pas&&ch)L.push('보기만 했는데 설정이 바뀜: '+MK.paths(JSON.parse(P.J),D).slice(0,3).join(' ; '));
   if(ch&&!e.und.includes(P.J))L.push('바뀌었는데 되돌리기에 앞의 설정이 없음: '+MK.paths(JSON.parse(P.J),D).slice(0,3).join(' ; '));
   if(!ch&&e.und.length>P.un)(window.NOTE||=[]).push('바뀐 것이 없는데 되돌리기가 하나 늘어남: '+(op._l||op.k));
   if(ch&&e.und.length&&op.ux){const t=e.und.at(-1),s=e.sel,tl=e.tool;e.undo(e.und,e.red);const a=JSON.stringify(e.d);e.undo(e.red,e.und);const b=JSON.stringify(e.d);if(a!==t)L.push('되돌리기가 앞의 설정과 다름');if(b!==J1)L.push('되돌렸다 다시 하면 다름: '+MK.paths(JSON.parse(J1),e.d).slice(0,3).join(' ; '));e.sel=s&&e.exist(s)?s:null;e.all()}
   const s0=P.sel,s1=e.sel,A=JSON.parse(P.J);if(ch&&s0&&s1&&s0.t===s1.t&&s0.i===s1.i&&/^(fur|dev)$/.test(s0.t)&&A.devices.length===D.devices.length&&A.furniture.length===D.furniture.length&&!A.furniture[s0.i]?.o){const cut=(X,k)=>JSON.stringify(X.filter((_,i)=>!(k&&i===s0.i)));if(JSON.stringify(A.rooms)!==JSON.stringify(D.rooms))L.push('고른 것만 고쳤는데 방이 바뀜: '+MK.paths(A.rooms,D.rooms).slice(0,2).join(' ; '));if(cut(A.devices,s0.t==='dev')!==cut(D.devices,s0.t==='dev'))L.push('고른 것만 고쳤는데 다른 기기가 바뀜: '+MK.paths(A.devices,D.devices).slice(0,3).join(' ; '));if(cut(A.furniture,s0.t==='fur')!==cut(D.furniture,s0.t==='fur'))L.push('고른 것만 고쳤는데 다른 가구가 바뀜: '+MK.paths(A.furniture,D.furniture).slice(0,3).join(' ; '));if(JSON.stringify(A.windows)!==JSON.stringify(D.windows))L.push('고른 것만 고쳤는데 창문이 바뀜')}
   if(ch&&!op.mv&&!P.tool&&JSON.stringify(JSON.parse(P.J).rooms)===JSON.stringify(D.rooms)/* 방을 지우면 안의 가구는 남김(되돌릴 수 있게) */){const O=MK.out(D),N=Object.keys(O).filter(k=>!(k in P.O));if(N.length)L.push('옮기지 않았는데 집(방) 밖으로 나감: '+N.slice(0,3).map(k=>k+' '+O[k]).join(' ; '))}}
  if(C1!==P.C)L.push('편집 중인데 저장된 설정이 바뀜');if(out.length!==P.out)L.push('편집 중인데 저장 알림이 나감')}
 if(P.dg&&!e.dg){if(op.k==='done'&&P.same){if(out.length!==P.out||C1!==P.C)L.push('고친 것이 없는데 완료가 저장함')}else if(op.k==='done'){const S=out.at(-1);if(out.length!==P.out+1)L.push('완료했는데 저장 알림이 '+(out.length-P.out)+'번');else{if(JSON.stringify(S)!==C1)L.push('저장 알림과 편집 화면의 설정이 다름');if(P.O2&&JSON.stringify(S)!==P.O2)L.push('완료 직전과 저장된 것이 다름');L.push(...MK.vet(e,S).filter(x=>!(!S.rooms.length&&/rooms/.test(x)&&MK.dlg.some(q=>/방이 하나도/.test(q)))&&!(MK.dlg.some(q=>/내 카드/.test(q))&&/\/info\/(sys|tab)/.test(x))).map(x=>'저장된 설정: '+x));await e.open();const o=e.d.rooms.length?e.out():e.c,pp=MK.paths(S,o);if(pp.length)L.push('저장한 것을 다시 열면 달라짐: '+pp.slice(0,4).join(' ; '));e.shut();e.small()}}else{if(C1!==P.C)L.push('취소했는데 저장된 설정이 바뀜');if(out.length!==P.out)L.push('취소했는데 저장 알림이 나감')}}
 if(!P.dg&&!e.dg&&op.pas&&C1!==P.C)L.push('보기만 했는데 저장된 설정이 바뀜');
 return L}"""
CTL="""async([i,val])=>{const L=MK.ctl(ed.shadowRoot,ed.dg||null).filter(e=>e.tagName!=='A'),e=L[i%Math.max(1,L.length)];if(!e||e.disabled)return '';const t=e.tagName,l=MK.lab(e);if(t==='SELECT'){const o=[...e.options];if(!o.length)return l;e.value=o[Math.abs(val.length*7+i)%o.length].value;e.dispatchEvent(new Event('change',{bubbles:true}))}else if((t==='INPUT'&&!/checkbox|radio|button/.test(e.type))||t==='TEXTAREA'){e.focus();e.value=e.type==='color'?'#'+(val.length*1234567+i*99991).toString(16).padStart(6,'0').slice(-6):val;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}else e.click();await __h3d.wait(60);return l+(t==='BUTTON'?'':'='+String(val))}"""
VALS=['','-5','1e9','0','0.001','2.5','abc','1,5','999999999999','-0','Infinity','NaN','7',' ','#12g','거실<img>']
KEYS=['Delete','Escape','r','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Shift+ArrowRight','Control+d','Backspace']
class Walk:
    def __init__(s,pw,size,house,cfg=None):
        s.size=size; s.house=house; w,h,t=(1280,900,False) if size=='pc' else (390,844,True)
        s.b,s.p=page(pw,w,h,t,draw=False); s.p.set_default_timeout(20000); s.p.add_script_tag(content=MKJS); s.cfg=cfg; s.e0=len(ERR)
    def start(s):
        p=s.p
        if s.house.startswith('tpl:'):
            p.evaluate(INIT,None); B(p,'자동으로 만들기'); settle(p,250)
            if not p.get_by_role('button',name=re.compile('^'+re.escape(s.house[4:]))).count(): p.get_by_role('button',name=re.compile('다른 구조 더 보기')).click()
            p.get_by_role('button',name=re.compile('^'+re.escape(s.house[4:]))).first.click(); p.get_by_role('button',name=re.compile('집 만들기$')).click(); p.wait_for_function('out.length>0'); settle(p,200); s.cfg=p.evaluate('ed.c')
        p.evaluate(INIT,s.cfg); p.evaluate(OPEN)
        if not s.house.startswith('tpl:'): s.cfg=p.evaluate('()=>{ed.sync();return ed.out()}'); p.evaluate(INIT,s.cfg); p.evaluate(OPEN)  # 벽까지 갖춘 집에서 시작
    def pt(s,x,z): return xy(s.p,x,z)
    def gen(s,R):
        """지금 화면을 보고 다음 걸음 하나를 정함 (다시 돌릴 수 있게 값이 모두 들어 있음)"""
        p=s.p; st=p.evaluate("()=>{const e=ed;if(!e.dg)return {dg:false};const R=e.d.rooms.flatMap(r=>r.rects);const b=R.length?[Math.min(...R.map(q=>q[0])),Math.min(...R.map(q=>q[1])),Math.max(...R.map(q=>q[2])),Math.max(...R.map(q=>q[3]))]:[0,0,6,6];const it=[...e.d.furniture.map(f=>[f.x,f.z]),...e.d.devices.filter(v=>v.p).map(v=>v.p.slice(0,2)),...e.d.windows.map(w=>[(w[0]+w[2])/2,(w[1]+w[3])/2]),...R.map(q=>[(q[0]+q[2])/2,(q[1]+q[3])/2])];return {dg:true,b,it,h:e.sv.querySelectorAll('[data-h]').length,n:MK.ctl(e.shadowRoot,e.dg).length}}")
        ux=R.random()<.3
        if not st['dg']:
            k=R.choice(['open','open','open','ctl','backup','aipaste','aibad'])
            return {'k':k,'i':R.randrange(60),'v':R.choice(VALS),'pas':k in('open',)}
        b=st['b']; rp=lambda m=1.5:[round(R.uniform(b[0]-m,b[2]+m),2),round(R.uniform(b[1]-m,b[3]+m),2)]; item=lambda:R.choice(st['it']) if st['it'] else rp()
        k=R.choices(['click','drag','dragitem','handle','draw','key','undo','redo','ctl','ctl','tab','view','wheel','done','quit','img','prev','resize'],[10,6,10,6,4,10,6,4,22,10,6,4,2,2,1,1,1,1])[0]
        if k=='click': a=item() if R.random()<.8 else rp(); return {'k':k,'a':a}
        if k=='drag': return {'k':k,'a':rp(),'b':rp(),'mv':1,'ux':ux}
        if k=='dragitem': a=item(); return {'k':'drag','a':a,'b':[round(a[0]+R.uniform(-2,2),2),round(a[1]+R.uniform(-2,2),2)],'sel1':1,'mv':1,'ux':ux}
        if k=='handle': return {'k':k,'h':R.randrange(8),'d':[R.randint(-150,150),R.randint(-150,150)],'mv':1,'ux':ux} if st['h'] else {'k':'click','a':item()}
        if k=='draw': return {'k':k,'a':rp(3),'b':rp(3),'ux':ux}
        if k=='key': q=R.choice(KEYS); return {'k':k,'key':q,'mv':q.endswith(('Left','Right','Up','Down')),'pas':q=='Escape','ux':ux}
        if k in('undo','redo'): return {'k':k,'how':R.choice(['key','btn'])}
        if k=='ctl': return {'k':k,'i':R.randrange(max(1,st['n'])),'v':R.choice(VALS),'mv':1,'ux':ux}
        if k=='tab': return {'k':k,'i':R.randrange(5),'pas':1}
        if k=='view': return {'k':k,'i':R.randrange(3),'pas':1}
        if k=='wheel': return {'k':k,'d':R.choice([-300,300,120]),'a':rp(),'pas':1}
        if k=='quit': return {'k':k,'yes':R.random()<.5}
        if k=='resize': return {'k':k,'wh':R.choice([[390,844],[1280,900],[844,390],[700,500]]),'pas':1}
        return {'k':k,'pas':k in('img','prev')}
    def do(s,op):
        p=s.p; k=op['k']; p.evaluate(PRE); dg=p.evaluate('!!ed.dg')
        if not dg:
            if k=='open': p.evaluate(OPEN)
            elif k=='ctl': op['_l']=p.evaluate(CTL,[op['i'],op['v']]); op['pas']=False
            elif k=='backup':
                t=p.evaluate("JSON.stringify(ed.c,null,1)"); p.evaluate("MK.yes=true"); p.locator('input[type=file][aria-label="백업 파일"]').set_input_files({'name':'home-dashboard-3d-backup.json','mimeType':'application/json','buffer':t.encode()}); settle(p,350)
                r=p.evaluate("(t)=>{const a=JSON.parse(t),b=ed.c,I=a.info;if(I?.sys){/* 항목이 없는 내 카드는 빠지고 그렇다고 알려 줌 */const E=new Set(I.sys.filter(g=>!g.r?.length).map(g=>g.id));if(E.size){I.sys=I.sys.filter(g=>!E.has(g.id));if(I.tab){I.tab=I.tab.filter(k=>!E.has(k))}}}return [MK.paths(a,b).filter(x=>!/^\\/(walls|plan)/.test(x)).slice(0,5),ed.shadowRoot.querySelector('details.ai p[role=status]')?.textContent||'',MK.dlg.slice(-1)]}",t)
                if r[0] or not r[2]: return ['백업을 받아 그대로 불러오면 달라지거나 아무 일도 없음: '+json.dumps(r,ensure_ascii=False)[:500]]
            elif k in('aipaste','aibad'):
                t=p.evaluate("JSON.stringify(ed.c)") if k=='aipaste' else random.Random(op['i']).choice(['rooms: [','{"rooms":[]}','rooms:\n - id: a\n   name: x\n   rects: [[0,0,NaN,3]]','{"views":[]}','- a\n- b','{"rooms":[{"id":"a","name":"x","rects":[[0,0,3,3]]}],"devices":[{"e":"light.living","r":"nope"}]}','{"rooms":[{"id":"__proto__","rects":[[0,0,1,1]]}]}',''])
                r=p.evaluate("async([t,yes])=>{MK.yes=yes;const D=ed.shadowRoot.querySelector('details.ai');D.open=true;D.parentNode.closest?.('details')?.setAttribute('open','');D.querySelector('textarea').value=t;const c0=JSON.stringify(ed.c);D.querySelector('button.ap').click();await __h3d.wait(350);for(let i=0;i<400&&/준비하고/.test(ed.shadowRoot.querySelector('details.ai p[role=status]')?.textContent||'');i++)await __h3d.wait(50);MK.yes=true;return [c0===JSON.stringify(ed.c),ed.shadowRoot.querySelector('details.ai p[role=status]')?.textContent||'']}",[t,k=='aipaste'])
                if k=='aibad' and not r[0]: return ['틀린 설정을 붙여 넣고 거절했는데 집이 바뀜: '+r[1]]
                if not r[1]: return ['붙여 넣고 눌렀는데 아무 말이 없음']
        else:
            # 도면 밖(위쪽 단추줄, 옆 칸)에 떨어지는 자리는 도면을 누른 것이 아님: "완료"나 체크 상자를 누르고 "보기만 했는데 바뀌었다"고 하게 됨
            for q in ('a','b'):
                if k in('click','drag','draw') and q in op and not p.evaluate("([x,y])=>!!ed.shadowRoot.elementFromPoint(x,y)?.closest?.('.mp')",list(s.pt(*op[q]))): op['skip']=1; return []
            if k=='click': p.mouse.click(*s.pt(*op['a'])); op['pas']=not p.evaluate('P0.tool')
            elif k=='drag':
                A=s.pt(*op['a']);Bq=s.pt(*op['b'])
                if op.get('sel1'): p.mouse.click(*A)
                p.evaluate(PRE); p.mouse.move(*A); p.mouse.down(); p.mouse.move((A[0]+Bq[0])/2,(A[1]+Bq[1])/2,steps=3); p.mouse.move(*Bq,steps=3); p.mouse.up()
            elif k=='handle':
                h=p.evaluate("(i)=>{const L=[...ed.sv.querySelectorAll('[data-h]')];if(!L.length)return null;const q=L[i%L.length].getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}",op['h'])
                if h: p.mouse.move(*h); p.mouse.down(); p.mouse.move(h[0]+op['d'][0]/2,h[1]+op['d'][1]/2,steps=3); p.mouse.move(h[0]+op['d'][0],h[1]+op['d'][1],steps=3); p.mouse.up()
            elif k=='draw':
                p.evaluate("()=>{ed.tab='room';ed.setTool({k:'room'})}"); p.evaluate(PRE); A=s.pt(*op['a']);Bq=s.pt(*op['b']); p.mouse.move(*A); p.mouse.down(); p.mouse.move(*Bq,steps=4); p.mouse.up()
            elif k=='key': p.evaluate("ed.dg.focus()"); p.keyboard.press(op['key'])
            elif k in('undo','redo'):
                if op['how']=='key': p.evaluate("ed.dg.focus()"); p.keyboard.press('Control+z' if k=='undo' else 'Control+y')
                else: p.evaluate("(u)=>(u?ed.uB:ed.rB).click()",k=='undo')
            elif k=='ctl':
                op['_l']=p.evaluate(CTL,[op['i'],op['v']])
                if not p.evaluate('!!ed.dg'): op['k']='done' if '완료' in op['_l'] else 'quit'
                elif op['_l'] in('button 되돌리기','button 다시 하기'): op['k']='undo' if '되돌' in op['_l'] else 'redo'
            elif k=='tab': p.evaluate("(i)=>ed.tE.children[i].click()",op['i'])
            elif k=='view': p.evaluate("(i)=>ed.vB[i][1].click()",op['i'])
            elif k=='wheel': p.mouse.move(*s.pt(*op['a'])); p.mouse.wheel(0,op['d'])
            elif k=='done': p.get_by_role('button',name='완료',exact=True).click()
            elif k=='quit': p.evaluate("(y)=>{MK.yes=y}",op['yes']); p.get_by_role('button',name='취소',exact=True).click(); p.evaluate("MK.yes=true")
            elif k=='img': p.evaluate("async()=>{const c=document.createElement('canvas');c.width=40;c.height=30;c.getContext('2d').fillRect(0,0,20,20);const b=await new Promise(r=>c.toBlob(r,'image/png'));await ed.load(new File([b],'a.png',{type:'image/png'}))}")
            elif k=='prev': p.evaluate("ed.pB.click()"); settle(p,250); p.evaluate("ed.pB.click()")
            elif k=='resize': p.set_viewport_size({'width':op['wh'][0],'height':op['wh'][1]}); settle(p,80)
        settle(p,25); n=len(ERR); L=p.evaluate(CHK,op)
        E=[e for e in ERR[s.e0:] if not e.startswith('home3d 설정') and 'cannot be parsed' not in e] # 숫자 칸에 글자를 넣은 것은 이 시험임; s.e0=len(ERR)
        if E: L.append('화면 오류: '+' | '.join(E)[:500])
        return L
    def replay(s,ops):
        """처음 집에서 걸음들을 그대로 다시. 처음 어긴 것을 돌려줌"""
        s.p.set_viewport_size({'width':1280,'height':900} if s.size=='pc' else {'width':390,'height':844}); s.p.evaluate(INIT,s.cfg); s.p.evaluate(OPEN); s.e0=len(ERR)
        for i,op in enumerate(ops):
            try: L=s.do(dict(op))
            except Exception as e: L=['시험 도구 오류 '+str(e)[:200]]
            if L: return i,L
        return None
    def shrink(s,ops,sig,budget=25):
        t=time.time(); cur=list(ops); i=len(cur)-2
        while i>=0 and time.time()-t<budget:
            tr=cur[:i]+cur[i+1:]; r=s.replay(tr)
            if r and r[1][0].split(':')[0]==sig and r[0]==len(tr)-1: cur=tr
            i-=1
        return cur
    def card(s):
        """저장된 설정으로 카드가 뜨는지"""
        p=s.p; c=p.evaluate("ed.c")
        if not c.get('rooms'): return []
        e0=len(ERR); p.evaluate("(c)=>{window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:600px;height:400px;display:block;z-index:-1';window.cw=v;try{v.setConfig(c);v.hass=H;document.body.append(v);window.cwE=''}catch(e){window.cwE=String(e)}}",c)
        # 몇 초가 아니라 '나아가고 있는지'로 판정: 그래픽카드 없는 컴퓨터에서 큰 집 두 개(3D로 보기와 카드)를 함께 그리면 한 장이 4초 넘게 걸림. 45초 동안 아무것도 안 나아가면 멈춘 것
        t=time.time(); was=None
        while not p.evaluate("!!(window.cwE||cw.v?.up)"):
            now=p.evaluate("[cw.v?.pg,cw.v?.R?.info.render.frame,cw.v?.R?.info.programs?.length]")
            if now!=was: was,t=now,time.time()
            if time.time()-t>45: return ['저장한 집으로 카드가 뜨지 않음 %s'%now]
            real(p,250,'나아가는지 다시 보는 간격 (상태를 묻는 사이의 쉼)')
        L=[]; x=p.evaluate("cwE")
        if x: L.append('저장한 집으로 카드가 오류: '+x)
        n=p.evaluate("()=>{const a=[cw.v.c.rooms.length,(cw.v.c.devices||[]).length,(cw.v.c.furniture||[]).length],b=[ed.c.rooms.length,(ed.c.devices||[]).length,(ed.c.furniture||[]).length];cw.remove();return [a,b]}")
        if n[0]!=n[1]: L.append('카드가 받은 방·기기·가구 수가 저장한 것과 다름 %s'%n)
        E=[e for e in ERR[e0:] if 'PAGE' in e]
        if E: L.append('카드 화면 오류: '+E[0][:300])
        s.e0=len(ERR); return L
def run_editor(pw,size,house,cfg,n,seed):
    R=random.Random(seed); w=Walk(pw,size,house,cfg); w.start(); ops=[]; fails=[]; skip=set()
    for i in range(n):
        if time.time()-T0>LIMIT*.7: break
        op=w.gen(R)
        try: L=w.do(op)
        except Exception as e: L=['시험 도구 오류 '+str(e)[:300]]
        ops.append({k:v for k,v in op.items()})
        L=[x for x in L if x.split(':')[0] not in skip]
        if L:
            sig=L[0].split(':')[0]; skip.add(sig); mini=ops
            if time.time()-T0<LIMIT*.3 and not sig.startswith('시험 도구'): mini=w.shrink(ops,sig,8)
            fails.append((sig,L[0],mini[-6:] if len(mini)>6 else mini,len(mini)))
            w.replay([]); ops=[]  # 처음 집에서 다시
    C=w.card(); nt=w.p.evaluate('[...new Set(window.NOTE||[])].slice(0,4)')
    if nt: print('참고 (실패로 치지 않음)',nt)
    w.b.close(); return fails,C,i+1
# 카드: 마구 누르고 끌고 상태를 바꿔도 누르지 않은 명령이 나가지 않는지
def run_card(pw,n,seed,phone):
    R=random.Random(seed); b,p=page(pw,*( (390,844,True) if phone else (1100,760,False)),draw=False); p.set_default_timeout(20000); c=json.load(open(ROOT+'tests/fixtures/auto.json')); L=[]
    p.evaluate("""(c)=>{const add=(e,s,a,r)=>{H.states[e]={entity_id:e,state:s,attributes:{friendly_name:e,...a},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};c.devices.push({e,r:c.rooms[r%c.rooms.length].id,n:e,p:[c.rooms[r%c.rooms.length].rects[0][0]+.6,c.rooms[r%c.rooms.length].rects[0][1]+.6],...(a.cf?{confirm:true}:{})})};
      for(const v of c.devices)H.states[v.e]||={entity_id:v.e,state:'on',attributes:{friendly_name:v.n||v.e},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};
      add('lock.mk','locked',{},0);add('cover.mkgarage','closed',{device_class:'garage',supported_features:3},1);add('cover.mkgate','closed',{device_class:'gate',supported_features:15,current_position:0},2);add('switch.mkheater','on',{cf:1},3);add('light.mkdim','on',{supported_color_modes:['brightness'],brightness:100},3);
      window.CC=c;document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;window.toasts=[];v.addEventListener('hass-notification',e=>toasts.push(e.detail.message))}""",c)
    p.wait_for_function("card.v?.up",timeout=60000); settle(p,400); p.evaluate("()=>{card.v.R.render=()=>{}}")
    CL="()=>calls.map(c=>JSON.stringify(c)).filter(c=>!/forecast|system_log/.test(c))"; W,Hh=(390,844) if phone else (1100,760); e0=len(ERR); log=[]; cd=p.context.new_cdp_session(p) if phone else None; done=0
    def risky(c): return ('unlock' in c or 'open_cover' in c or ('set_cover_position' in c and 'mkg' in c) or '"open"' in c) and ('lock.mk' in c or 'cover.mkg' in c)
    t0=time.time()
    for i in range(n):
        if time.time()-t0>max(30,LIMIT*.25): break # 편집 화면이 시간을 다 썼어도 카드는 제 몫만큼 돌림
        # 연달아 누르기를 모아 한 번에 보내는 명령(온도 +)은 앞 동작의 것. 다 나간 뒤에 다음 동작을 함
        p.wait_for_function("()=>!Object.values(card.v?.pop?.wt||{}).some(w=>w.s)",timeout=20000)
        p.evaluate("calls.length=0"); k=R.choices(['tap','ctl','ctl','hold','drag','wheel','state','cfg','size','theme','off','room','seg','key'],[8,20,10,6,6,3,8,2,2,2,2,5,5,2])[0]; op={'k':k}; taps=0; held=False
        try:
            if k=='tap': x,y=R.randrange(W),R.randrange(Hh); op['at']=[x,y]; (p.touchscreen.tap(x,y) if phone else p.mouse.click(x,y)); taps=1
            elif k in('ctl','hold'):
                q=p.evaluate("(i)=>{const L=[...card.v.S.querySelectorAll('button,[role=button],[role=slider],input,select,summary')].filter(e=>{const r=e.getBoundingClientRect();return r.width>4&&r.height>4&&r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth&&!e.disabled});if(!L.length)return null;const e=L[i%L.length],r=e.getBoundingClientRect();return [r.x+r.width*.5,r.y+r.height*.5,(e.getAttribute('aria-label')||e.textContent||e.className).trim().slice(0,30)]}",R.randrange(500))
                if not q: continue
                op['at']=q
                if k=='ctl': (p.touchscreen.tap(q[0],q[1]) if phone else p.mouse.click(q[0],q[1])); taps=1
                else:
                    held=True
                    if phone: cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':q[0],'y':q[1]}]}); real(p,R.choice([300,900,1600]),'누르고 있는 시간'); cd.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
                    else: p.mouse.move(q[0],q[1]); p.mouse.down(); real(p,R.choice([300,900,1600]),'누르고 있는 시간'); p.mouse.up()
                    taps=1
            elif k=='drag':
                x,y=R.randrange(W),R.randrange(Hh); dx,dy=R.randint(-200,200),R.randint(-200,200); dx+=(40 if dx>=0 else -40)*(abs(dx)+abs(dy)<45); op['at']=[x,y,dx,dy]; p.mouse.move(x,y); p.mouse.down(); p.mouse.move(x+dx/2,y+dy/2,steps=3); p.mouse.move(x+dx,y+dy,steps=3); p.mouse.up(); taps=1; op['drag']=1
            elif k=='wheel': p.mouse.move(R.randrange(W),R.randrange(Hh)); p.mouse.wheel(0,R.choice([-400,400]))
            elif k=='state': p.evaluate("(r)=>{const K=Object.keys(H.states),e=K[r%K.length],s=H.states[e];const v=['on','off','unavailable','unknown','locked','unlocked','open','closed','','heat',null][r%11];card.hass={...H,states:{...H.states,[e]:{...s,state:v,attributes:r%3?s.attributes:{}}}}}",R.randrange(10000))
            elif k=='cfg': p.evaluate("(r)=>{const c=structuredClone(CC);if(r%3===0)c.theme={preset:['gray','black','light','ha'][r%4]};if(r%3===1)c.devices=c.devices.slice(0,-1-(r%4));card.setConfig(c);card.hass=H}",R.randrange(1000)); p.wait_for_function("card.v?.up||card.v?.S",timeout=40000); settle(p,300); p.evaluate("()=>{if(card.v.R)card.v.R.render=()=>{};card.v.addEventListener('hass-notification',e=>toasts.push(e.detail.message))}")
            elif k=='size': W,Hh=R.choice([(390,844),(844,390),(1100,760),(320,560)]); p.set_viewport_size({'width':W,'height':Hh})
            elif k=='theme': p.evaluate("(r)=>{card.hass={...H,themes:{darkMode:!!(r%2),theme:'t'+r}}}",R.randrange(9))
            elif k=='off': p.evaluate("()=>{card.v.h.connected=false;card.v.h.connection={}}"); op['off']=1
            elif k=='room': p.evaluate("(r)=>{const R=card.v.c.rooms;card.v.pick(R[r%R.length].id)}",R.randrange(99))
            elif k=='seg': p.evaluate("(r)=>{const B=card.v.segB;B[r%B.length].click()}",R.randrange(99))
            elif k=='key': p.keyboard.press(R.choice(['Escape','Enter','Tab',' ']))
        except Exception as e: L.append(('시험 도구 오류',str(e)[:200],log[-4:]+[op])); break
        settle(p,260 if taps else 60); C=p.evaluate(CL); off=p.evaluate("card.v?.h?.connected===false"); log.append(op); done+=1; V=[]
        if not taps and C and k!='key': V.append('누르지 않았는데 명령이 나감')
        if len(C)>1: V.append('한 번 눌렀는데 명령이 %d번 나감'%len(C))
        if op.get('drag') and C: V.append('끌었는데 명령이 나감')
        if any(risky(x) for x in C) and not held: V.append('길게 누르지 않았는데 문이 열리는 명령이 나감')
        if off and C: V.append('연결이 끊겼는데 명령이 나감')
        E=[e for e in ERR[e0:] if 'PAGE' in e]; e0=len(ERR)
        if E: V.append('화면 오류: '+E[0][:300])
        if V: L.append((V[0],C[:3],log[-5:]))
        if off and R.random()<.5: p.evaluate("()=>{delete card.v.h.connected;delete card.v.h.connection}")
        if len(L)>4: break
    b.close(); return L,done
with sync_playwright() as pw:
    if os.environ.get('REPLAY'):
        h=os.environ.get('HOUSE','small'); w=Walk(pw,os.environ.get('SIZE','pc'),h,SMALL if h=='small' else big() if h=='big' else None); w.start(); r=w.replay(json.loads(os.environ['REPLAY'])); print('다시 돌린 결과',json.dumps(r,ensure_ascii=False)); w.b.close(); sys.exit(bool(r))
    R=random.Random(SEED); plan=[('pc','small',SMALL),('phone','tpl:'+TPL[SEED%len(TPL)],None),('pc','big',big())][:3 if os.environ.get('BIG') else 2]; tot=0  # 큰 집은 BIG=1 (시간이 더 걸림); tot=0
    for k,(size,house,cfg) in enumerate(plan):
        if time.time()-T0>LIMIT*.55: print('시간이 모자라 건너뜀',size,house); continue
        F,C,n=run_editor(pw,size,house,cfg,STEPS//len(plan),SEED*100+k); tot+=n
        ok(f'편집 화면 {size} {house}: {n}걸음 동안 지켜져야 할 것이 모두 지켜짐',not F,'\n'+'\n'.join(f'  [{a}] {b}\n   SEED={SEED} 집={house} 화면={size} 줄인 순서({m}걸음, 끝부분): {json.dumps(o,ensure_ascii=False)}' for a,b,o,m in F))
        ok(f'편집 화면 {size} {house}: 저장한 집으로 카드가 뜸',not C,C)
    for ph in ((True,False) if os.environ.get('BOTH') else (SEED%2==1,)):  # 씨앗이 홀수면 폰, 짝수면 PC
        L,n=run_card(pw,STEPS//6,SEED*100+50+ph,ph); tot+=n
        ok(f'카드 {"폰" if ph else "PC"}: {n}걸음 동안 누르지 않은 명령·두 번 나간 명령·잠금 풀림·오류 없음',not L and n>0,'한 걸음도 못 돌림 (시간 부족)' if not L else '\n'+'\n'.join('  '+json.dumps(x,ensure_ascii=False)[:600] for x in L))
print('걸음',tot,'초',round(time.time()-T0),'SEED',SEED); print('실패',bad); sys.exit(bool(bad))
