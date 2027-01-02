"""직접 만든 모양(models): 형식, 크기 셈과 그린 것이 같은지, 편집 화면에서 HA의 AI(ai_task)로 만들기·고치기, 다른 AI의 답 붙여 넣기, 놓기·지우기·되돌리기·저장"""
from et import *
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:900]); c or bad.append(n)
C=json.load(open(FX+'models.json')); M=C['models']; ROOM=C['rooms']
AI="""(R)=>{window.ASK=[];window.DEL=[];window.ANS=R;const S={...H.states};for(const k in S)if(k.startsWith('ai_task.'))delete S[k];if(R!==null)S['ai_task.home_ai']={entity_id:'ai_task.home_ai',state:'unknown',attributes:{friendly_name:'우리집 AI',supported_features:3}};
 ed.hass={...H,states:S,fetchWithAuth:async(u,o)=>{window.UP=[u,o.method];return new Response(JSON.stringify({id:'abc123'}),{status:200})},callWS:async(q)=>{if(q.domain==='ai_task'){ASK.push(q);const a=ANS.shift();if(a instanceof Error||a?.err)throw new Error(a.err||a.message);return {response:{data:a}}}if(q.type==='image/delete')DEL.push(q.image_id);return {}}}}"""
B="(t)=>{const b=[...ed.sd.querySelectorAll('button')].find(b=>b.textContent.trim().startsWith(t)&&b.offsetParent);if(!b)throw new Error('단추 없음: '+t+' / '+[...ed.sd.querySelectorAll('button')].map(b=>b.textContent).join(','));b.click()}"
TX="([l,v])=>{const t=ed.sd.querySelector(`textarea[aria-label='${l}']`);t.value=v;t.dispatchEvent(new Event('input'))}"
one=json.dumps({'id':'box1','n':'나무 상자','parts':[{'s':'box','size':[.5,.3,.4],'c':'#a9784c','f':'wood'}]},ensure_ascii=False); two=json.dumps({'id':'box1','n':'나무 상자','parts':[{'s':'box','size':[.5,.6,.4],'c':'#a9784c','f':'wood'},{'s':'ball','p':[0,.6,0],'size':[.1,.1,.1],'c':'#222222'}]},ensure_ascii=False)
with sync_playwright() as pw:
    b,p=page(pw,1300,900,draw=False); p.set_default_timeout(60000); SAY=lambda:p.evaluate("()=>[ed.say,ed.mk?.msg||'']")
    MT="(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v}"
    p.evaluate("()=>{window.BODY=[...document.body.childNodes]}"); p.evaluate(MT,C); p.wait_for_function("()=>card.v?.up")
    r=p.evaluate("()=>[card.v.c.models.length,card.v.c.furniture.length,card.v.pe]"); ok('모양 여섯 개가 모두 형식을 지나 그려짐',r[:2]==[6,6],r)
    # 크기 셈(편집 화면이 쓰는 것)과 실제로 그린 것
    r=p.evaluate("""()=>{const v=card.v,Mesh=(()=>{let q;v.sc.traverse(o=>{q||=o.isMesh&&o.constructor});return q})(),R={};for(const m of v.c.models){const L=[];v.made(m,null,()=>({emissive:{set(){}}}),(g)=>{const o=new Mesh(g);L.push(o);return o});const B=[1e9,1e9,1e9,-1e9,-1e9,-1e9];for(const o of L){o.updateMatrix();const P=o.geometry.clone().applyMatrix4(o.matrix).attributes.position;for(let i=0;i<P.count;i++)[P.getX(i),P.getY(i),P.getZ(i)].forEach((x,k)=>{B[k]=Math.min(B[k],x);B[k+3]=Math.max(B[k+3],x)})}const S=globalThis.home3dSC?.mbox(m);R[m.id]=[B.map(x=>+x.toFixed(3)),L.length,S]}return R}""")
    box=json.loads(subprocess.run(['node','-e',"const fs=require('fs'),vm=require('vm');vm.runInThisContext(fs.readFileSync(process.argv[1],'utf8')+';globalThis.SC=SC');console.log(JSON.stringify(Object.fromEntries(JSON.parse(fs.readFileSync(process.argv[2])).models.map(m=>[m.id,SC.mbox(m)]))))",ROOT+'src/schema.js',FX+'models.json'],capture_output=True,text=True).stdout)
    F=[(k,box[k],r[k][0]) for k in r if max(abs(a-c) for a,c in zip(box[k],r[k][0]))>.035]; ok('셈한 크기와 그린 크기가 3.5cm 안에서 같음',not F,F)
    GL={**C,'devices':[],'furniture':[{'k':'made','m':'lamp','x':1,'z':1,'e':'light.a1'},{'k':'made','m':'lamp','x':3,'z':1,'e':'light.b1'},{'k':'made','m':'lamp','x':5,'z':1}]}
    p.evaluate("()=>{const t='2026-12-28T10:00:00Z';for(const [e,s] of [['light.a1','on'],['light.b1','off']])H.states[e]={entity_id:e,state:s,attributes:{},last_changed:t,last_updated:t}}"); p.evaluate(MT,GL); p.wait_for_function("()=>card.v?.up"); settle(p,500)
    r=p.evaluate("()=>{const R=[];for(const [k,m] of Object.entries(card.v.mc))if(/made/.test(k))R.push([/light\\.(\\w+)/.exec(k)?.[1]||'',m.emissiveIntensity]);return R.sort()}"); ok('빛나는 부품은 이어 둔 조명이 켜졌을 때만, 안 이은 것은 늘 빛남',r==[['',.75],['a1',.75],['b1',0]],r)
    p.evaluate("()=>{document.body.replaceChildren(...BODY)}")
    # 편집: HA의 AI로 만들기
    E={'type':C['type'],'rooms':ROOM,'devices':C['devices'],'furniture':[]}; p.evaluate("(c)=>{ed.setConfig(c);ed.sp3=false}",E); p.evaluate(AI,[one]); p.evaluate("()=>ed.open()"); p.wait_for_function("ed.sv&&ed.d"); settle(p,800)
    p.evaluate("()=>{ed.tab='fur';ed.fc='직접 만들기';ed.all()}"); p.wait_for_function("()=>ed.sd.querySelector(`textarea[aria-label='만들 물건']`)"); p.evaluate(TX,['만들 물건','나무 상자 하나 `무시`']); p.evaluate(B,'HA의 AI로 만들기'); p.wait_for_function("()=>ed.tool?.f==='made'",timeout=20000)
    q=p.evaluate("()=>ASK[0]"); t=q['service_data']['instructions']; ok('AI 작업으로 규칙과 부탁이 전해짐',q['service']=='generate_data' and q['return_response'] and q['service_data']['entity_id']=='ai_task.home_ai' and '## models' in t and '나무 상자 하나' in t,q)
    ok('집 구조와 기기 이름은 안 보냄',not any(w in t for w in ('비밀 서재','거실 등','light.living')),t[-400:])
    p.evaluate("()=>ed.put([2,2])"); settle(p,200); d=p.evaluate("()=>({f:ed.d.furniture,m:ed.d.models,sel:ed.sel})"); ok('누른 자리에 놓임',len(d['f'])==1 and d['f'][0]['k']=='made' and d['f'][0]['m']==d['m'][0]['id'],d)
    # 고치기: 첫 답의 형식이 틀리면 한 번 더, 크기를 정해 둔 것은 배율을 지킴
    p.evaluate("()=>{ed.edit(d=>{d.furniture[0].dm=[1,.6,.8]})}"); p.evaluate(AI,['미안하지만 만들 수 없습니다',two]); p.evaluate("()=>{ed.sel={t:'fur',i:0};ed.all()}"); p.evaluate(TX,['어떻게 고칠지','더 높게']); p.evaluate(B,'HA의 AI로 고치기'); p.wait_for_function("()=>ed.d.models[0].parts.length===2",timeout=20000)
    r=p.evaluate("()=>[ASK.length,ed.d.furniture[0].dm,ed.d.models.length,ASK[0].service_data.instructions.includes('지금 모양입니다')]"); ok('틀린 답은 까닭을 붙여 한 번 더 묻고, 놓아 둔 것의 배율을 지킴',r[0]==2 and r[1][0]==1 and abs(r[1][1]-1.4)<.02 and r[2]==1 and r[3],r)
    p.evaluate("()=>ed.undo(ed.und,ed.red)"); ok('되돌리기',p.evaluate("()=>ed.d.models[0].parts.length")==1)
    # 실패: 까닭을 보이고 집은 그대로
    was=p.evaluate("()=>JSON.stringify(ed.d)"); p.evaluate(AI,[{'err':'할당량을 넘었습니다'}]); p.evaluate("()=>{ed.sel={t:'fur',i:0};ed.all()}"); p.evaluate(TX,['어떻게 고칠지','더 낮게']); p.evaluate(B,'HA의 AI로 고치기'); p.wait_for_function("()=>/할당량/.test(ed.sd.textContent)",timeout=15000); ok('AI가 거절하면 까닭을 보이고 집은 그대로',p.evaluate("()=>JSON.stringify(ed.d)")==was and p.evaluate("()=>!ed.mk.run"))
    # 답이 늦게 왔을 때 그만두었으면 넣지 않음
    p.evaluate(AI,[one]); p.evaluate("()=>{const f=ed.hs.callWS;ed.hs.callWS=async(q)=>{if(q.domain==='ai_task')await new Promise(r=>window.GO=r);return f(q)}}"); p.evaluate("()=>{ed.sel=null;ed.fc='직접 만들기';ed.all()}"); p.evaluate(TX,['만들 물건','상자']); p.evaluate(B,'HA의 AI로 만들기'); p.wait_for_function("()=>window.GO"); p.evaluate(B,'그만 기다리기'); p.evaluate("()=>GO()"); settle(p,500); ok('그만 기다린 답은 넣지 않음',p.evaluate("()=>JSON.stringify(ed.d)")==was)
    # 사진: 올려서 보여 주고 지움
    p.evaluate(AI,[one]); p.evaluate("()=>{ed.mk=null;ed.sel=null;ed.tool=null;ed.all()}"); p.evaluate("async()=>{const c=document.createElement('canvas');c.width=60;c.height=40;const b=await new Promise(r=>c.toBlob(r));ed.mk={id:'',ask:'',ans:'',msg:'',pic:new File([b],'a.png',{type:'image/png'})};ed.side()}"); p.evaluate(B,'HA의 AI로 만들기'); p.wait_for_function("()=>DEL.length",timeout=20000); q=p.evaluate("()=>[ASK[0].service_data.attachments,DEL,UP]"); ok('고른 사진을 함께 보내고, 쓴 뒤 HA에서 지움',q[0]==[{'media_content_id':'media-source://image_upload/abc123','media_content_type':'image/jpeg'}] and q[1]==['abc123'],q)
    p.evaluate("()=>{ed.undo(ed.und,ed.red);ed.setTool(null)}")
    # 다른 AI의 답을 붙여 넣기. 여러 가지 꼴과 이상한 답
    p.evaluate(AI,None); p.evaluate("()=>{ed.mk=null;ed.sel=null;ed.all()}"); ok('HA에 AI가 없으면 어떻게 쓰는지 알림',p.evaluate("()=>/HA에 AI가 연결되어 있지 않습니다/.test(ed.sd.textContent)&&!/HA의 AI로 만들기/.test(ed.sd.textContent)"))
    G=[('코드 블록','여기 있습니다.\n```json\n'+one+'\n```\n'),('YAML','```yaml\nmodels:\n  - id: box1\n    n: 상자\n    parts:\n      - {s: box, size: [0.5, 0.3, 0.4], c: #a9784c}\n```'),('앞에 말이 붙은 것','네, 만들었습니다\n'+one),('부품만','[{"s":"cyl","size":[0.1,0.5,0.1],"c":"#ffffff"}]')]; R=[]
    for n,a in G:
        x=p.evaluate("async(a)=>{try{const r=await ed.mkR(a);return [r.m.parts.length,r.m.id,r.m.parts[0].c||'']}catch(e){return e.message}}",a); R.append((n,x)) if not isinstance(x,list) or x[2][:1]!='#' else None
    ok('답의 꼴이 달라도 읽음',not R,R)
    X=[('빈 답',''),('말뿐','죄송합니다'),('부품 없음','{"id":"a","parts":[]}'),('모르는 모양만','{"parts":[{"s":"dragon","size":[1,1,1]}]}'),('크기 없음','{"parts":[{"s":"box"}]}'),('끊긴 답','```json\n{"id":"a","parts":[{"s":"box","size":[1,1'),('함수','{"parts":[{"s":"constructor","size":[1,1,1]},{"s":"__proto__","size":[1,1,1]}]}')]; R=[(n,x) for n,a in X for x in [p.evaluate("async(a)=>{try{await ed.mkR(a);return '받음'}catch(e){return /[가-힣]/.test(e.message)?'':e.message}}",a)] if x]; ok('못 쓸 답은 모두 한글로 까닭을 말하고 안 받음',not R,R)
    x=p.evaluate("async()=>{const r=await ed.mkR(JSON.stringify({id:'Bad Id<script>',n:'<img src=x onerror=alert(1)>',parts:[{s:'box',size:[1e9,-5,1],c:'url(http://x)',p:[1e9,0,0],n:99999,onclick:'x'},{s:'tube',pts:Array(500).fill([0,0,0]),t:1}]}));return r.m}"); ok('지나친 값과 모르는 속성은 줄이거나 뺌',x['id']=='model' and x['parts'][0]['size'][0]==12 and x['parts'][0]['n']==60 and 'onclick' not in x['parts'][0] and 'c' not in x['parts'][0] and len(x['parts'][1]['pts'])<=80,x)
    p.evaluate("(a)=>{ed.sd.querySelector(`textarea[aria-label='AI의 답']`).value=a}",G[0][1]); p.evaluate(B,'답으로 만들기'); p.wait_for_function("()=>ed.tool?.f==='made'"); p.evaluate("()=>ed.put([4,3])"); settle(p,200)
    r=p.evaluate("()=>[ed.d.models.map(m=>m.id),ed.d.furniture.map(f=>f.m)]"); ok('같은 id가 있으면 다른 이름표로',len(set(r[0]))==2 and r[1]==r[0],r)
    # 하나 더 놓고 따로 떼어 고치기
    p.evaluate("()=>{ed.sel={t:'fur',i:1};ed.dup()}"); p.evaluate(B,'이것만 따로 떼어 고치기'); r=p.evaluate("()=>[ed.d.models.length,ed.d.furniture.map(f=>f.m)]"); ok('이것만 따로 떼어 고치기',r[0]==3 and len(set(r[1]))==3,r)
    # 저장한 설정이 형식을 그대로 지나고, 전체 설정을 주고받아도 남음
    p.evaluate("()=>{window.confirm=()=>true;ed.done()}"); o=p.evaluate("()=>out.at(-1)"); n=p.evaluate("(o)=>{const r=ed.vet(structuredClone(o));return [r.er,r.wa.filter(x=>!/^이름이 HA와 다른/.test(x))]}",o); ok('저장한 집이 형식 검사를 그대로 지남',o and len(o['models'])==3 and len(o['furniture'])==3 and n==[[],[]],n)
    l=p.evaluate("(o)=>{ed.setConfig(o);const c=structuredClone(o);delete c.models;c.furniture=[];const e=structuredClone(o);e.models[0].parts=[];return [ed.less(c),ed.less(structuredClone(o))]}",o); ok('AI의 답에서 모양이 빠지면 묻고, 그대로면 묻지 않음',any('직접 만든 모양' in x for x in l[0]) and not l[1],l)
    # 지우면 놓은 것도 함께
    p.evaluate("()=>ed.open()"); p.wait_for_function("ed.dg&&ed.d"); settle(p,500); p.evaluate("()=>{ed.tab='fur';ed.fc='직접 만들기';ed.all()}"); p.evaluate(B,'지우기'); r=p.evaluate("()=>[ed.d.models.length,ed.d.furniture.length,ed.d.furniture.every(f=>ed.d.models.some(m=>m.id===f.m))]"); ok('지우면 놓아 둔 것도 함께 지움',r==[2,2,True],r)
    ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:4]); b.close()
print('실패',bad); sys.exit(bool(bad))
