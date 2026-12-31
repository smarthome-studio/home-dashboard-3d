"""5차 감사: 묶음 안의 숫자와 틀린 값을 바꿀 때 알림, 옮겨도 원래 높이는 그대로, 붙여넣기로 빠진 세부 값, 저장을 묻는 창에서 취소, 여러 센서의 카메라, 대기 화면에서 잃은 그래픽, 끄는 중에 떠난 카드"""
from et import *
import subprocess
bad=[]
def sc(js,*a): return json.loads(subprocess.run(['node','-e',"const vm=require('vm'),fs=require('fs');vm.runInThisContext(fs.readFileSync('../src/schema.js','utf8')+';globalThis.SC=SC');const a=JSON.parse(process.argv[1]);console.log(JSON.stringify((()=>{"+js+"})()))",json.dumps(a)],capture_output=True,text=True,check=True).stdout)
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:900]); c or bad.append(n)
T_='custom:home-dashboard-3d'; BASE={'type':T_,'rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]},{'id':'b','name':'침실','rects':[[5,0,9,4]]}]}
MK="""([c,S])=>{for(const s of S)H.states[s.entity_id]=s;H.states={...H.states};window.cw?.remove();const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;display:block';window.cw=v;v.setConfig(structuredClone(c));window.SENT=[];const h={...H,callService:(d,s,x)=>{if(d!=='system_log')SENT.push([s,x]);return Promise.resolve()}};v.hass=h;document.body.append(v)}"""
OPEN="async(c)=>{ed.dg&&ed.shut();ed.setConfig(c);ed.sp3=false;await ed.open();await __h3d.wait(100)}"
with sync_playwright() as pw:
    b,p=page(pw,1100,800,draw=False); ans=[True]; D=[]; p.on('dialog',lambda d:(D.append(d.message),d.accept() if ans[0] else d.dismiss()))
    N=lambda c:sc("const r=SC.norm(a[0]);return [r.c,r.wa,r.er]",{**BASE,**c})
    # 1. 바꾸거나 뺀 것은 모두 말함
    r=N({'devices':[{'e':'light.x','r':'a','n':'간접등','p':[1,2,.3],'pts':[[1,2,.3],[2,2,.3]]}]}); ok('등 자리의 높이를 바꾸면 알림',any('pts' in w for w in r[1]) and r[0]['devices'][0]['p']==[1,2,.3],r[1:])
    r=N({'windows':[[1,-.05,2,.05,'높음',[.5]],[3,-.05,4,.05,.9,'반']]}); ok('창문의 틀린 높이와 창짝은 기본값으로 바꾸고 알림',len([w for w in r[1] if '번째 창문' in w])==2,r)
    r=N({'windows':[[1,-.05,2,.05,None,None,None,None],[3,-.05,4,.05,.9,[.5]],[3,1,4,1.1]]}); ok('비워 둔 값은 기본값이므로 말하지 않음',r[1]==[],r)
    r=N({'plan':{'pass':[[1,1,1,2],[2,0,3,.1,'x'],[3,0,4,.1]]}}); ok('틀린 통로를 빼거나 높이를 바꾸면 알림',len(r[1])==2 and len(r[0]['plan']['pass'])==2,r)
    r=N({'rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4,None,0,{'nw':[1,1,'door'],'NW':[.5,.5],'se':[1,1]}]]}]}); ok('모서리의 틀린 값과 모르는 이름을 알림',len(r[1])==2 and 'se' in r[0]['rooms'][0]['rects'][0][6],r)
    r=N({'furniture':[{'k':'sofa2','x':1,'z':1,'room':'ghost'}],'theme':'dark','plan':3}); ok('없는 방, 틀린 theme과 plan을 뺄 때 알림',len(r[1])==3 and 'room' not in r[0]['furniture'][0],r)
    r=N({'furniture':[{'k':'sofa2','x':1,'z':1,'room':'a'}],'theme':{'preset':'gray'},'plan':{'auto':True},'devices':[{'e':'light.x','r':'a','n':'등','p':[1,2,2.4],'pts':[[1,2,2.4],[2,2]],'ct':[2700,6500]}]}); ok('맞는 설정에는 아무 말도 없음',r[1]==[] and r[2]==[],r)
    # 2. 범위를 벗어나 있던 높이는 옆으로 옮겨도 그대로. 새로 틀리게 쓴 것은 맞춤
    C={**BASE,'devices':[{'e':'light.living','r':'a','n':'간접등','p':[1,2,.3],'pts':[[1,2,.3],[2,2,.3]]}]}; p.evaluate(OPEN,C)
    r=p.evaluate("()=>{ed.edit(d=>{const v=d.devices[0];v.p[0]+=.5;for(const q of v.pts)q[0]+=.5});const a=structuredClone(ed.d.devices[0]);ed.edit(d=>{d.devices[0].pts[1][2]=.1});return [a.pts,a.p,ed.d.devices[0].pts]}"); ok('등을 옆으로 옮겨도 원래 높이는 그대로, 새로 쓴 값만 범위로 맞춤',r==[[[1.5,2,.3],[2.5,2,.3]],[1.5,2,.3],[[1.5,2,.3],[2.5,2,1]]],r)
    # 3. 개수는 같은데 세부 값이 빠진 답
    C={**BASE,'tap':'toggle','theme':{'preset':'gray','bg':'#111111','ac':'#ff0000'},'windows':[[1,-.05,2,.05,.1,[.5],None,{'t':2.1,'c':'#333333'}]]}; C['rooms']=[{'id':'a','name':'거실','rects':[[0,0,5,4,'tile',-.1,{'nw':[1,1]}]]},BASE['rooms'][1]]
    less=lambda o:p.evaluate("([c,o])=>{ed.dg&&ed.shut();ed.setConfig(c);return ed.less(o)}",[C,sc("return SC.norm(a[0]).c",o)]); r=less({**C,'tap':None,'theme':{'preset':'gray'},'rooms':BASE['rooms'],'windows':[[1,-.05,2,.05]]})
    ok('빠진 세부 값을 하나하나 알림',all(any(w in x for x in r) for w in ('짧게 눌러','화면 색에','거실에 정한','창문에 정한')),r); r=less(C); ok('그대로 돌려받은 답에는 줄었다는 말이 없음',r==[],r)
    # 4. 방을 지우면 정보 탭에서 빠진 것도 말함
    p.evaluate(OPEN,{**BASE,'info':{'air':{'b':{'t':'sensor.t'}}}}); r=p.evaluate("()=>{ed.sel={t:'room',i:1,n:0};ed.del();return [ed.say,ed.d.info??null]}"); ok('방을 지울 때 정보 탭 설정도 빠졌다고 알림','정보 탭' in r[0] and r[1] is None,r)
    p.evaluate(OPEN,{**BASE,'info':{'air':{'a':{'t':'sensor.t'}}}}); r=p.evaluate("()=>{ed.sel={t:'room',i:1,n:0};ed.del();return ed.say}"); ok('이어 둔 것이 없는 방이면 말하지 않음','정보 탭' not in r,r)
    # 5. 아직 저장 못 한 것이 있을 때, 묻는 창에서 취소하고 완료를 다시 누름
    p.evaluate(OPEN,{**BASE,'rooms':[*BASE['rooms'],{'id':'e','name':'빈 방','rects':[[9,0,12,4]]}]}); D.clear(); ans[0]=False
    r=p.evaluate("()=>{ed.d.rooms[2].rects=[];ed.t0=JSON.stringify(ed.d);ed.un=true;ed.done();const a=[!!ed.dg,ed.un];return a}"); ans[0]=True; n=len(D); r2=p.evaluate("()=>{let f=0;const o=ed.fire.bind(ed);ed.fire=(...a)=>{f++;return o(...a)};ed.done();delete ed.fire;return f}"); ok('취소한 뒤 완료를 다시 누르면 다시 묻고 저장함',r==[True,True] and n==1 and len(D)==2 and r2==1,[r,D,r2])
    # 6. 센서가 여럿인 카메라는 고르는 칸 대신 안내
    p.evaluate(OPEN,{**BASE,'devices':[{'e':'camera.f','r':'a','n':'카메라','p':[1,1],'ev':['binary_sensor.m1','event.d']}]}); r=p.evaluate("()=>{ed.tab='dev';ed.pick({t:'dev',i:0,n:0});const t=ed.sd.innerText;return [/센서 2개를 함께/.test(t),[...ed.sd.querySelectorAll('select')].some(s=>/움직임·초인종/.test(s.closest('label,div')?.innerText||'')),ed.d.devices[0].ev]}"); ok('센서를 여러 개 이어 둔 카메라는 고르는 칸이 하나만 남기지 않음',r==[True,False,['binary_sensor.m1','event.d']],r)
    p.evaluate("()=>{ed.dg&&ed.shut()}"); b.close()
    # 7. 카드: 아래 카드를 끄는 중에 다른 앱으로, 대기 화면에서 그래픽을 잃음
    b,p=page(pw,400,800); p.evaluate(MK,[{**BASE,"devices":[]},[]]); p.wait_for_function("cw.v?.up&&cw.v.R")
    r=p.evaluate("""()=>{const v=cw.v,h=v.hd,q=h.getBoundingClientRect(),ev=(t,y)=>h.dispatchEvent(new PointerEvent(t,{pointerId:5,pointerType:'mouse',button:0,buttons:1,clientX:q.x+60,clientY:y,bubbles:true,composed:true}));h.setPointerCapture=()=>{};ev('pointerdown',q.y+10);ev('pointermove',q.y+60);const a=v.sdg;let H=true;Object.defineProperty(document,'hidden',{configurable:true,get:()=>H});document.dispatchEvent(new Event('visibilitychange'));const c=v.sdg;H=false;document.dispatchEvent(new Event('visibilitychange'));delete document.hidden;return [a,c,v.sdg,v.S.classList.contains('sdg'),v.bd.parentNode.style.translate]}"""); ok('끄는 중에 다른 앱으로 가도 돌아오면 3D가 움직임',r==[True,False,False,False,''],r)
    r=p.evaluate("""()=>{const v=cw.v;v.sleep();v.slp.bk=false/* 시험을 돌리는 시각이 밤이어도 */;const L=[],t=v.teardown,s=v.start;v.teardown=()=>L.push('접음');v.start=()=>L.push('다시 만듦');v.again(()=>true);const a=[...L,!!v.slp];L.length=0;v.sleep();v.slp.bk=true;v.again(()=>true);clearTimeout(v.rtT);const c=[...L,!!v.slp];v.teardown=t;v.start=s;v.wake();return [a,c]}"""); ok('대기 화면에서 그래픽을 잃으면 깨우고 다시 만듦. 화면을 끈 밤에는 기다림',r==[['접음','다시 만듦',False],[True]],r)
    b.close()
print('실패',bad); sys.exit(1 if bad else 0)
