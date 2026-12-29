"""비스듬한 벽: 화면 조작, 틈 검사(물 붓기), 저장과 다시 읽기, 3D"""
from e18 import *
FAIL=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,x if (x or not c) else ''); c or FAIL.append(n)
FLOOD="""async(ns)=>{const E=await import('/hacsfiles/home-dashboard-3d/home-dashboard-3d-editor.js?t');const bad=[];
 const pin=(P,x,z)=>{let s=0;for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length],c=(b[0]-a[0])*(z-a[1])-(b[1]-a[1])*(x-a[0]);if(Math.abs(c)<1e-9)continue;if(!s)s=Math.sign(c);else if(Math.sign(c)!==s)return false}return true};
 const chk=(rooms,tag)=>{const W=E.roomWalls(rooms),S=E.slant(rooms).map(s=>s.poly),R=rooms.flatMap(r=>r.rects),x0=Math.min(...R.map(q=>q[0]))-.6,z0=Math.min(...R.map(q=>q[1]))-.6,x1=Math.max(...R.map(q=>q[2]))+.6,z1=Math.max(...R.map(q=>q[3]))+.6,s=.02,nx=Math.ceil((x1-x0)/s),nz=Math.ceil((z1-z0)/s),G=new Uint8Array(nx*nz);
  for(const b of W)for(let j=Math.max(0,Math.ceil((b[1]-z0)/s-.51));j<nz&&z0+(j+.5)*s<=b[3]+.005;j++)for(let i=Math.max(0,Math.ceil((b[0]-x0)/s-.51));i<nx&&x0+(i+.5)*s<=b[2]+.005;i++)G[j*nx+i]=1;
  for(const P of S){const a=Math.min(...P.map(p=>p[0])),b=Math.max(...P.map(p=>p[0])),c=Math.min(...P.map(p=>p[1])),d=Math.max(...P.map(p=>p[1]));for(let j=Math.max(0,Math.floor((c-z0)/s));j<Math.min(nz,(d-z0)/s+1);j++)for(let i=Math.max(0,Math.floor((a-x0)/s));i<Math.min(nx,(b-x0)/s+1);i++)if(pin(P,x0+(i+.5)*s,z0+(j+.5)*s))G[j*nx+i]=1}
  const Q=[0];G[0]=2;while(Q.length){const k=Q.pop(),i=k%nx,j=(k-i)/nx;for(const[a,b]of[[i+1,j],[i-1,j],[i,j+1],[i,j-1]])if(a>=0&&b>=0&&a<nx&&b<nz&&!G[b*nx+a]){G[b*nx+a]=2;Q.push(b*nx+a)}}
  let leak=0,intr=0,tot=0;for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const x=x0+(i+.5)*s,z=z0+(j+.5)*s;if(R.some(q=>E.inQ(q,x,z,-.03))){tot++;if(G[j*nx+i]===2)leak++;else if(G[j*nx+i]===1&&R.some(q=>E.inQ(q,x,z,-.12)))intr++}}
  if(leak>0||intr/tot>.016)bad.push([tag,leak,(intr/tot).toFixed(3),JSON.stringify(rooms.map(r=>r.rects))])};
 for(const T0 of ed.TPLS())for(const f of [0,1]){const T=f?ed.flipTT(T0):T0;chk(T.r.map(([k,n,q,g],i)=>({id:'r'+i,rects:q,...(g?{group:'o'}:{})})),T0.id+f)}
 let sd=5;const rnd=()=>(sd=sd*16807%2147483647)/2147483647;for(let t=0;t<ns;t++){const w=2+rnd()*4,h=2+rnd()*4,A=[0,0,w,h,null,0,{}],B=[w,rnd()*2-1,w+2+rnd()*3,h+rnd()*2-1,null,0,{}],C=[rnd()*w*.4,h,w*.6+rnd()*w*.4+.5,h+2+rnd()*2,null,0,{}];for(const q of [A,B,C])for(const k of ['nw','ne','se','sw'])if(rnd()<.4)q[6][k]=[.2+rnd()*(q[2]-q[0])*(rnd()<.2?1:.5),.2+rnd()*(q[3]-q[1])*(rnd()<.2?1:.5)];[A,B,C].forEach(q=>ed.cutF(q));chk([{id:'a',rects:[A]},{id:'b',rects:[B]},{id:'c',rects:[C]}],'무작위'+t)}
 return bad}"""
if __name__=='__main__':
  with sync_playwright() as pw:
    b,p=page(pw,1440,900); p.set_default_timeout(30000); p.on('dialog',lambda d:d.accept())
    p.evaluate("ed.setConfig({type:'x',rooms:[{id:'a',name:'거실',rects:[[0,0,5,4]]},{id:'b',name:'안방',rects:[[5,0,8,4]]},{id:'c',name:'주방',rects:[[0,4,8,6]]}],plan:{auto:true}});ed.small()")
    r=p.evaluate(FLOOD,500); ok('틈 없음, 방을 침범하지 않음',not r,r[:3])
    B(p,'집 고치기'); p.wait_for_timeout(600); tap(p,2.5,2); p.locator('summary').filter(has_text='비스듬한 벽').click(); B(p,'왼쪽 위'); p.wait_for_timeout(300); q=p.evaluate("ed.d.rooms[0].rects[0]"); ok('모서리 자르기',q[6]=={'nw':[1.2,1.2]},q)
    A=xy(p,1.2,0); Z=xy(p,2.4,0); p.mouse.move(*A); p.mouse.down(); p.mouse.move((A[0]+Z[0])/2,A[1]); p.mouse.move(*Z); p.mouse.up(); p.wait_for_timeout(300); q=p.evaluate("ed.d.rooms[0].rects[0]"); ok('점을 끌어 각도 바꾸기',abs(q[6]['nw'][0]-2.4)<.06,q[6]); p.screenshot(path='/tmp/k0.png')
    p.get_by_label('창문').select_option('win'); p.wait_for_timeout(200); B(p,'오른쪽 아래'); p.wait_for_timeout(200); s=p.get_by_label('잘린 자리'); print('붙일 방',s.last.locator('option').all_text_contents()); s.last.select_option(label='안방에 붙이기'); p.wait_for_timeout(300); d=p.evaluate("ed.d.rooms.map(r=>r.rects)"); ok('잘린 자리를 옆방에',len(d[1])==2 and d[1][1][6]=={'nw':[1.2,1.2]},d[1]); ok('겹쳤다는 경고 없음',not p.evaluate("ed.over()"),p.evaluate("ed.over()")); r=p.evaluate(FLOOD.replace('for(const T0 of ed.TPLS())','chk(ed.d.rooms,"지금 집");for(const T0 of [])'),0); ok('붙인 뒤에도 틈 없음',not r,r)
    p.screenshot(path='/tmp/k1.png'); p.locator('.vs').get_by_text('입체').click(); p.wait_for_timeout(400); p.screenshot(path='/tmp/k2.png'); p.locator('.vs').get_by_text('평면').click()
    p.evaluate("ed.edit(d=>{const q=d.rooms[2].rects[0];q[4]=null;q[5]=0;q[6]={sw:[8,2]}},true)"); p.wait_for_timeout(200); ok('세모난 방',p.evaluate("ed.d.rooms[2].rects[0][6].sw")==[8,2])
    p.evaluate("ed.undo(ed.und,ed.red)")
    W=p.evaluate("""()=>{const o=ed.d;const keep=JSON.stringify(o);ed.d=JSON.parse(keep);const d=ed.d;d.rooms=[{id:'a',name:'a',rects:[[0,0,5,4,null,0,{se:[1.5,1.5]}]]}];d.windows=[[2.2,4,4.6,4.2,.06],[5,2,5.2,3.6,.9]];d.furniture=[];d.plan={auto:true,pass:[]};ed.opC(d.rooms[0].rects[0]);ed.sync();const r=[d.windows.map(w=>w.slice(0,4)),[...ed.bad]];ed.d=JSON.parse(keep);return r}"""); ok('자르면 창이 남은 벽 안으로',W[0][0][2]<=3.5 and W[0][1][3]<=2.5 and not W[1],W)
    c=p.evaluate("ed.out()"); json.dump(c,open('/tmp/poly2.json','w'),ensure_ascii=False); v=p.evaluate("c=>{const o=JSON.parse(JSON.stringify(c)),r=ed.vet(o);return [r,o.rooms.map(q=>q.rects)]}",c); ok('저장한 설정을 다시 읽음',not v[0]['er'] and v[1]==[r['rects'] for r in c['rooms']],v[0])
    v=p.evaluate("()=>{const o={rooms:[{id:'a',name:'a',rects:[[0,0,3,3,'<img>',1e9,{nw:['x',2],ne:[1,1,'<b>'],zz:[1,1],se:[1e9,1],__proto__:[1,1]}]]}]};const r=ed.vet(o);return [r,o.rooms[0].rects]}"); ok('이상한 값은 버림',v[1][0][:4]==[0,0,3,3] and abs(v[1][0][5])<=1 and set(v[1][0][6])=={'ne','se'} and all(0<=x<=3 for q in v[1][0][6].values() for x in q),v)
    b.close()
    for k,f in enumerate(('/tmp/poly2.json',None)):
        b,p=page(pw,1100,760); c=json.load(open(f)) if f else p.evaluate("async()=>{ed.setConfig({type:'x',rooms:[]});ed.small();for(let i=0;i<60&&!ed.shadowRoot;i++);await new Promise(r=>setTimeout(r,1500));const T=ed.TPLS().find(t=>t.id==='d34'),L=T.r.map(([k,n],i)=>({id:'t'+i,name:n,k,dev:[],op:[],sen:{},on:true,to:i,gen:true}));return ed.arMake(L,T)}"); print([x['k'] for x in c['furniture'] if x.get('room')==[r['id'] for r in c['rooms'] if r['name']=='거실'][0]]) if not f else None
        p.evaluate("async(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';v.setConfig({...c,type:'custom:home-dashboard-3d'});v.hass=H;document.body.append(v);window.card=v}",c); p.wait_for_function("card.v?.up",timeout=60000); p.wait_for_timeout(1500); p.screenshot(path=f'/tmp/k{3+k}.png'); b.close()
    print('ERR',[e for e in ERR if 'parallel' not in e][:5])
  print('실패',FAIL)
