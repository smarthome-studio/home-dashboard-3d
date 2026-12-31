"""내 3D 파일(GLB): 읽히는 파일, 못 읽는 파일마다 까닭 알려 주기, 밖으로 나가는 주소 막기, 크기 바꾸기. 시험 파일은 여기서 만듦(/tmp/local)"""
from et import *
import struct
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
def glb(name,size,off=(0,0,0),tri=None,draco=False,img=None,empty=False):
    """크기 size인 상자 하나. off만큼 옮겨 두어 가운데 맞추기도 봄"""
    w,h,d=size; P=[(x*w/2+off[0],y*h+off[1],z*d/2+off[2]) for x in(-1,1) for y in(0,1) for z in(-1,1)]; I=[0,1,3,0,3,2,4,6,7,4,7,5,0,4,5,0,5,1,2,3,7,2,7,6,0,2,6,0,6,4,1,5,7,1,7,3]; I=(I*(tri*3//36+1) if tri else I)
    v=b''.join(struct.pack('<3f',*q) for q in P); u=struct.pack('<16f',*([0,0,1,1]*4)); ix=struct.pack(f'<{len(I)}H',*I); ix+=b'\0'*(-len(ix)%4); B=v+u+ix
    pr={'attributes':{'POSITION':0,'TEXCOORD_0':1},'indices':2,'material':0}; mt={'pbrMetallicRoughness':{'baseColorFactor':[.02,.15,.6,1],'metallicFactor':0}}; mn=[min(q[i] for q in P) for i in range(3)]; mx=[max(q[i] for q in P) for i in range(3)]
    J={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[] if empty else [0]}],'nodes':[{'mesh':0}],'meshes':[{'primitives':[pr]}],'materials':[mt],'buffers':[{'byteLength':len(B)}],'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':len(v)},{'buffer':0,'byteOffset':len(v),'byteLength':len(u)},{'buffer':0,'byteOffset':len(v)+len(u),'byteLength':len(ix)}],'accessors':[{'bufferView':0,'componentType':5126,'count':8,'type':'VEC3','min':mn,'max':mx},{'bufferView':1,'componentType':5126,'count':8,'type':'VEC2'},{'bufferView':2,'componentType':5123,'count':len(I),'type':'SCALAR'}]}
    if img: J['images']=[{'uri':img}]; J['textures']=[{'source':0}]; mt['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    if draco: J['extensionsUsed']=J['extensionsRequired']=['KHR_draco_mesh_compression']; pr['extensions']={'KHR_draco_mesh_compression':{'bufferView':0,'attributes':{'POSITION':0}}}
    j=json.dumps(J).encode(); j+=b' '*(-len(j)%4); open(LOCAL+name,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+B)
os.makedirs(LOCAL,exist_ok=True); S=(.5,1.05,.6); glb('chair.glb',S,(3,2,1)); glb('chairmm.glb',[v*1000 for v in S],(3000,2000,1000)); glb('draco.glb',S,draco=True); glb('extimg.glb',S,img='http://evil.example/track.png'); glb('empty.glb',S,empty=True); glb('big.glb',S,tri=510000); open(LOCAL+'broken.glb','wb').write(b'glTFxxxxgarbage'*20); open(LOCAL+'html.glb','w').write('<!doctype html><p>login')
if os.path.exists(LOCAL+'none.glb'): os.remove(LOCAL+'none.glb')
made=json.load(open(art('made2.json')))
with sync_playwright() as pw:
    b,p=page(pw,draw=False); p.set_default_timeout(9000); REQ=[]; p.on('request',lambda r:REQ.append(r.url))
    p.evaluate("c=>{ed.setConfig(c)}",made); B(p,'집 고치기'); settle(p,1500); T(p,'가구'); B(p,'내 3D 파일')
    def go(u):
        p.evaluate("ed.setTool(null)"); i=p.get_by_label('파일 주소'); i.fill(u); B(p,'불러오기'); p.wait_for_function("ed.tool?.g||(ed.sd.querySelector('p[role=status].er')?.textContent)",timeout=9000)
        return p.evaluate("[ed.tool?.g?.dm||null,ed.tool?.g?ed.hE.textContent||ed.say:ed.sd.querySelector('p[role=status].er').textContent]")
    r=go('/local/chair.glb'); ok('GLB를 읽고 실제 크기를 알려 줌',r[0] and all(abs(a-c)<.002 for a,c in zip(r[0],S)) and '0.50 × 0.60 × 1.05' in r[1],r)
    r=go('/local/chairmm.glb'); ok('밀리미터로 만든 파일은 미터로 바꿈',r[0] and all(abs(a-c)<.002 for a,c in zip(r[0],S)),r); r=go('/local/extimg.glb'); ok('밖의 그림을 가리키는 파일은 모양만 읽음',bool(r[0]),r)
    # 먼저 누른 파일이 나중에 실패해도 지금 읽는 파일의 안내를 덮지 않음. 요청을 붙들어 순서를 정함
    p.evaluate("()=>{ed.setTool(null);window.F0=fetch;window.HO={};window.fetch=(u,o)=>/late\\d/.test(u)?new Promise(r=>{HO[u]=()=>r(new Response('',{status:404}))}):F0(u,o)}"); i=p.get_by_label('파일 주소')
    for u in ('/local/late1.glb','/local/late2.glb'): i.fill(u); B(p,'불러오기'); p.wait_for_function("(u)=>!!HO[u]",arg=u)
    p.evaluate("()=>HO['/local/late1.glb']()"); settle(p,200); r=p.evaluate("ed.sd.querySelector('p[role=status]').textContent"); p.evaluate("()=>HO['/local/late2.glb']()"); p.wait_for_function("ed.sd.querySelector('p[role=status].er')"); p.evaluate("()=>{fetch=F0}"); ok('먼저 누른 파일의 늦은 실패가 지금 읽는 안내를 덮지 않음','읽고 있습니다' in r,r)
    # 주소창에서 복사한 한글 주소. 그래도 /local/ 밖은 받지 않음
    glb('의자 하나.glb',S); from urllib.parse import quote; O_=p.evaluate("location.origin"); n=len(REQ); L=[]
    for u in ('/local/의자 하나.glb','/local/'+quote('의자 하나.glb'),O_+'/local/'+quote('의자 하나.glb')): r=go(u); (r[0] and p.evaluate("ed.tool.g.url")=='/local/의자 하나.glb') or L.append((u,r))
    n=len(REQ); K=[u for u in ('/local/%2e%2e/api/x.glb','/local/%252e%252e/api/x.glb',O_+'/api/x.glb','/%6cocal/../api/x.glb') if go(u)[0] is not None or any('/api/' in x for x in REQ[n:])]; ok('주소창에서 복사한 한글 이름 3D 파일도 읽고, /local/ 밖은 여전히 받지 않음',not L and not K,(L,K))
    # 3D 파일이 부르는 그림도 /local/ 안의 것만. HA의 다른 주소는 부르지 않음
    from PIL import Image; Image.new('RGB',(4,4),(200,30,30)).save(LOCAL+'tex.png'); n=len(REQ); L=[]
    for k,x in enumerate(('/api/webhook/h3d','../api/h3d','/local/../api/h3d','/local/%2e%2e/api/h3d','/local/..%2fapi/h3d','/auth/h3d','tex.png')): glb(f'ref{k}.glb',S,img=x); r=go(f'/local/ref{k}.glb'); r[0] or L.append((x,r))
    r=[x.split('/',3)[3] for x in REQ[n:] if x.startswith('http') and '.glb' not in x]; ok('3D 파일 안의 주소로 /local/ 밖을 부르지 않고, 옆의 그림은 읽음',not L and 'local/tex.png' in r and all(x.startswith('local/') for x in r),(L,r))
    for u,w in (('/local/draco.glb','압축된'),('/local/broken.glb','읽지 못했습니다'),('/local/html.glb','읽지 못했습니다'),('/local/empty.glb','모양이 없습니다'),('/local/big.glb','너무 복잡'),('/local/none.glb','파일이 없습니다')): r=go(u); ok(f'{u}: 까닭을 알려 주고 놓지 않음',r[0] is None and w in r[1],r)
    n=len(REQ)
    for u in ('http://evil.example/a.glb','//evil.example/a.glb','/\\evil.example/a.glb','/local/a.js','javascript:alert(1)',''): r=go(u); ok(f'주소 "{u}"는 받지 않음',r[0] is None and '/local/' in r[1],r)
    ok('받지 않는 주소로는 요청도 하지 않음',REQ[n:]==[],REQ[n:])
    go('/local/chairmm.glb'); q=made['rooms'][0]['rects'][0]; n=len(made['furniture']); C=((q[0]+q[2])/2,(q[1]+q[3])/2); tap(p,*C); settle(p,300); f=lambda:p.evaluate("ed.d.furniture.at(-1)")
    v=f(); ok('누른 자리에 놓임',p.evaluate('ed.d.furniture.length')==n+1 and v['k']=='glb' and v['url']=='/local/chairmm.glb' and v['room']==made['rooms'][0]['id'] and abs(v['x']-C[0])<.05 and abs(v['z']-C[1])<.05,v)
    w=p.get_by_label('폭 (m)'); w.fill('1.0'); w.press('Enter'); v=f()['dm']; ok('폭을 두 배로 하면 모두 같은 비율로 커짐',all(abs(a-c)<.01 for a,c in zip(v,(1,2.1,1.2))),v); p.get_by_label('폭, 깊이, 높이를 따로 바꾸기').check(); h=p.get_by_label('높이 (m)'); h.fill('0.9'); h.press('Enter'); v=f()['dm']; ok('따로 바꾸기를 켜면 높이만 바뀜',all(abs(a-c)<.01 for a,c in zip(v,(1,.9,1.2))),v); p.screenshot(path=TMP+'g1.png')
    p.evaluate("ed.edit(()=>{ed.d.furniture.push({k:'glb',url:'/local/none.glb',x:ed.d.furniture.at(-1).x+1.2,z:ed.d.furniture.at(-1).z,dm:[.5,.8,.5]})})"); p.evaluate("ed.pick({t:'fur',i:ed.d.furniture.length-1})"); settle(p,600); r=p.locator('.sd .er').all_text_contents(); ok('놓은 뒤 파일이 없어지면 옆 칸에서 알려 줌',any('none.glb' in x and '파일이 없습니다' in x for x in r),r)
    B(p,'3D로 보기'); p.wait_for_function('ed.v3&&ed.v3.v&&ed.v3.v.up',timeout=120000); settle(p,1500); p.screenshot(path=TMP+'g2.png')
    ok('파일이 하나 없어도 집은 뜸',p.evaluate("!!ed.v3.v.up")); json.dump(p.evaluate('ed.out()'),open(TMP+'glbhouse.json','w'))
    # 빈 방에 둘만 놓고 그려진 크기를 잼 (정적인 것은 재질별로 합쳐지므로 꼭짓점으로)
    r=p.evaluate("""async()=>{document.body.innerHTML='<div id=q style="width:900px;height:600px"></div>';const e=document.createElement('home-dashboard-3d'),F=[{k:'glb',url:'/local/chairmm.glb',x:1.5,z:3,dm:[1,.9,1.2]},{k:'glb',url:'/local/none.glb',x:4.5,z:3,dm:[.5,.8,.5]}];e.setConfig({type:'custom:home-dashboard-3d',rooms:[{id:'a',name:'방',rects:[[0,0,6,6]]}],walls:[],devices:[],furniture:F});e.hass=H;q.append(e);const t=performance.now();while(!e.v?.up&&performance.now()-t<60000*__h3d.F)await __h3d.wait(200);
      const R=F.map(()=>[9,9,9,-9,-9,-9]);e.v.sc.updateMatrixWorld(true);e.v.sc.traverse(o=>{const a=o.isMesh&&o.geometry.attributes.position;if(!a)return;const c=o.position.clone();for(let i=0;i<a.count;i++){c.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);if(c.y<.01||c.y>1.5)continue;F.forEach((f,k)=>{if(Math.abs(c.x-f.x)<1&&Math.abs(c.z-f.z)<1){const v=[c.x-f.x,c.y,c.z-f.z];v.forEach((n,j)=>{R[k][j]=Math.min(R[k][j],n);R[k][j+3]=Math.max(R[k][j+3],n)})}})}});return R}""")
    ok('3D에 정한 크기대로, 놓은 자리를 가운데로 그려짐',all(abs(a-c)<.02 for a,c in zip((r[0][0],r[0][3],r[0][4],r[0][2],r[0][5]),(-.5,.5,.9,-.6,.6))),r); ok('없는 파일은 같은 크기의 상자로',all(abs(a-c)<.02 for a,c in zip((r[1][0],r[1][3],r[1][4],r[1][2],r[1][5]),(-.25,.25,.8,-.25,.25))),r)
    x=[x for x in REQ if '127.0.0.1' not in x and not x.startswith(('blob:','data:'))]; ok('밖으로 나간 요청 없음',not x,x); b.close()
E_=[e for e in ERR if 'parallel' not in e and 'none.glb' not in e and 'GLTFLoader' not in e]; ok('콘솔 오류 없음',not E_,E_[:4])
print('실패',bad); sys.exit(bool(bad))
