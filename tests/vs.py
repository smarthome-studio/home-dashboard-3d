"""지난 릴리즈와 지금을 같은 조건으로 찍어 한 장씩 견줌. 기준 그림(golden)은 만들 때 이미 틀려 있으면 틀린 채로 기준이 되므로, 이미 쓰이고 있는 릴리즈를 기준으로 봄.
다른 것이 나오면 모두 까닭을 말할 수 있어야 함(일부러 바꿨거나, 오류거나).
  python3 vs.py 태그 집 크기   예) python3 vs.py v1.6.3 auto PC     집: auto made cfg example user / 크기: PC 폰. 다른 그림은 /tmp/h3d-vs에 옛것, 지금, 차이 순으로 둠"""
import sys,os,subprocess; HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
if __name__=='__main__' and len(sys.argv)==4:
    tag,home,size=sys.argv[1:]; R='/tmp/h3d-vs/'; old=R+tag+'/'; os.makedirs(old,exist_ok=True)
    subprocess.run(f'git -C {HERE}/.. archive {tag} dist | tar -x -C {old}',shell=True,check=True)
    P=[subprocess.Popen([sys.executable,__file__,R+k,size],env={**os.environ,'HOMES':home,**e}) for k,e in (('old',{'DIST':old+'dist/'}),('new',{}))]
    if any([q.wait() for q in P]): sys.exit('찍다가 멈춤')
    from PIL import Image,ImageChops; A,B=[{f for f in os.listdir(R+k) if f.startswith(f'{size}_{home}_')} for k in ('old','new')]; n=0
    print('한쪽에만:',sorted(A^B)); os.makedirs(R+'diff',exist_ok=True)
    for f in sorted(A&B):
        a,b=[Image.open(R+k+'/'+f).convert('RGB') for k in ('old','new')]; r,g,c=ImageChops.difference(a,b).split(); m=ImageChops.lighter(ImageChops.lighter(r,g),c); top=m.getextrema()[1]; m=m.point(lambda v:255*(v>12)); w=m.histogram()[255]/(a.width*a.height)*100
        if w>.01:
            n+=1; print(f'다름 {f} {w:.2f}% 최대 {top} 자리 {m.getbbox()}',flush=True); S=Image.new('RGB',(a.width*3,a.height)); [S.paste(q,(i*a.width,0)) for i,q in enumerate((a,b,m.convert('RGB')))]; S.save(R+'diff/'+f)
    print(f'견준 그림 {len(A&B)}, 다른 것 {n}'); sys.exit()
from et import *
import dom
out,size=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True); W,Hh=(1300,900) if size=='PC' else (393,852)
H3=".pn,.seg,.nav,.lk,.ov,.ic,.na,.tt,.bn,.ld,.hd,.lkb{visibility:hidden!important}"
L=dom.homes(); L['user']=json.load(open(FX+'old/v1.6.3-user.json')); L['user']=L['user'].get('config',L['user'])
n9=0; L={k:v for k,v in L.items() if k in os.environ.get('HOMES',k).split(',')}
with sync_playwright() as pw:
    b,p=page(pw,W,Hh,size!='PC'); p.set_default_timeout(120000); fixed_time(p,'2026-12-29T03:00:00Z')
    p.evaluate("()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647}")
    for n,c in L.items():
        c['weather']='weather.home'; S=p.evaluate(dom.ST,c); p.evaluate(dom.CARD,[c,S])
        p.wait_for_function("card.v?.up"); settle(p,900)
        p.evaluate("(s)=>{const q=document.createElement('style');q.id='h3';q.textContent=s;q.media='not all';card.v.S.append(q);window.h3=q;const v=card.v,f=v.fxTick,cs=v.csD;if(cs)v.csD=function(...a){const n=performance.now;performance.now=()=>4e4;try{return cs.apply(this,a)}finally{performance.now=n}};for(const k in v.wxL||{})/* 눈, 비, 안개, 아지랑이는 무작위로 뿌리므로 뺌 */v.wxL[k].traverse(q=>q.layers.disableAll());v.fxTick=function(){this.fxT=3;f.call(this,0);return false};v.probe=async()=>{};v.fanV=()=>false;(v.fans||[]).forEach(f=>f.H.rotation[f.ax||'y']=.4);window.SW=(f)=>{const S=structuredClone(HH.states);f(S);card.hass={...HH,states:S}}}",H3)
        def shot(k):
            global n9; settle(p,500); p.evaluate("()=>{const v=card.v;if(v.R&&v.up){(v.fans||[]).forEach(f=>f.H.rotation[f.ax||'y']=.4);v.kept=false;v.dirty()}}"); settle(p,350); p.screenshot(path=f"{out}/{size}_{n}_{re.sub(r'[^0-9A-Za-z가-힣.]+','_',k)}.png"); n9+=1
        def sw(wx,el,on): p.evaluate("([w,e,on])=>SW(S=>{S['weather.home']&&(S['weather.home'].state=w);S['sun.sun'].state=e>0?'above_horizon':'below_horizon';S['sun.sun'].attributes={...S['sun.sun'].attributes,elevation:e,azimuth:200};for(const k in S)if(/^(light|switch|cover|climate|fan|media_player)/.test(k))S[k].state=k.startsWith('cover')?(on?'open':'closed'):on?(k.startsWith('climate')?'heat':k.startsWith('media')?'playing':'on'):'off'})",[wx,el,on])
        def tr(f,k):
            try: f()
            except Exception as e: print('못 찍음',n,k,str(e)[:160],flush=True)
        for hid in (1,0):
            p.evaluate("(m)=>{h3.media=m}", 'all' if hid else 'not all'); t='3D ' if hid else '화면 '
            for wx,el,on in ([('sunny',40,0),('sunny',40,1),('sunny',3,1),('sunny',-20,1),('sunny',-20,0),('cloudy',30,1),('rainy',30,1),('snowy',30,1),('fog',30,1),('windy',30,1),('lightning-rainy',-20,1)] if hid else [('sunny',40,0),('sunny',-20,1),('snowy',30,1)]):
                tr(lambda:(sw(wx,el,on),shot(f'{t}{wx} {el} {on}')),wx)
            sw('sunny',40,1)
            if hid:
                for i,(a,ph,r) in enumerate([(1.57,0,1),(3.14,0,1),(4.71,0,1),(0,-.5,1),(0,.3,.5),(2.2,.2,.35)]):
                    def go(): p.evaluate("([a,ph,r])=>{const v=card.v,g=v.goal;window.G0??={};G0.v===v||(G0={v,g:{...g}});const z=G0.g;for(const o of [g,v.view]){o.th=z.th+a;o.ph=Math.max(.05,z.ph+ph);o.r=z.r*r}v.dirty()}",[a,ph,r]); shot(f'{t}시점{i}')
                    tr(go,'시점')
                p.evaluate("()=>{Object.assign(card.v.goal,G0.g);Object.assign(card.v.view,G0.g);card.v.dirty()}")
            for r in c['rooms']: tr(lambda:(p.evaluate("(r)=>card.v.pick(r)",r['id']),shot(f"{t}방 {r['id']}")),'방')
            p.evaluate("card.v.pick(null)")
            for k in p.evaluate("card.v.segB.map(b=>b.k)")[1:]: tr(lambda:(p.evaluate("(k)=>card.v.segB.find(b=>b.k===k).click()",k),shot(f'{t}탭 {k}')),'탭')
            p.evaluate("card.v.segB[0].click()")
        for e in p.evaluate("card.v.devs.map(d=>d.e)"): tr(lambda:(p.evaluate("(e)=>card.v.more(e)",e),shot(f'팝업 {e}'),p.evaluate("card.v.popEnd()")),'팝업')
        if n in('auto','user'):
            tr(lambda:(p.evaluate("card.v.rpOpen(0)"),shot('되돌려보기'),p.evaluate("card.v.rpClose()")),'rp'); tr(lambda:(p.evaluate("card.v.sleep()"),shot('대기'),p.evaluate("card.v.wake()")),'대기')
        print(n,n9,flush=True)
    print('끝',n9,[e for e in ERR if 'PAGE' in e][:4]); b.close()
