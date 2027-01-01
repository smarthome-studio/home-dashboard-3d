"""손가락으로 민 것은 누른 것이 아님: 폰 화면 곳곳에서 네 방향으로 짧게·길게 밀어 보고, 방·탭·팝업·기기가 바뀌지 않는지.
카드(시트)의 높이와 집의 각도, 목록의 넘김은 바뀌어도 됨. 브라우저는 15px쯤까지 밀린 것도 누른 것으로 쳐 주므로 13px이 가장 까다로움."""
from et import *
import time, os, json
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:900]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,393,852,True,draw=False); c=json.load(open(ROOT+'tests/fixtures/auto.json'))
    p.evaluate("""(c)=>{for(const v of c.devices)H.states[v.e]||={entity_id:v.e,state:'on',attributes:{friendly_name:v.n||v.e},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v;window.RR=c.rooms[3].id;
      window.ST=()=>{const v=card.v;return JSON.stringify({방:v.sel?.id||v.sel||null,탭:v.layer,팝업:!!v.pop,단추:v.sub?.[v.layer]||null,명령:calls.filter(c=>!/forecast|system_log/.test(JSON.stringify(c))).length})}}""",c)
    p.wait_for_function("card.v?.up",timeout=60000); settle(p,500); p.evaluate("()=>{card.v.R.render=()=>{}}"); cd=p.context.new_cdp_session(p)
    def sw(x,y,dx,dy,ms=90):
        T=time.time(); t=lambda k,P,at: cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':a,'y':q} for a,q in P],'timestamp':T+at/1000}); n=5; t('touchStart',[(x,y)],0)
        for i in range(1,n+1): t('touchMove',[(x+dx*i/n,y+dy*i/n)],ms*i/n)
        t('touchEnd',[],ms); settle(p,60)
    SET="""([lay,room,lv,pop])=>{const v=card.v;v.popEnd?.(true);if(v.layer!==lay)v.segB.find(b=>b.k===lay).click();const r=room?RR:null;if((v.sel?.id||v.sel||null)!==r)v.pick(r);v.setLv(lv);v.navE.scrollLeft=0;v.bd.scrollTop=0;if(pop){const d=v.devs.find(d=>d.d==='light');v.more(d.e)}}"""
    L=p.evaluate("()=>card.v.segB.map(b=>b.k)"); S=[(l,False,1,False) for l in L]+[('home' if 'home' in L else L[0],True,1,False),(L[0],False,0,False),(L[0],True,2,False),(L[1],False,1,True)]
    K=int(os.environ.get('E61','0') or 0); WIDE=bool(K); S=S[K-1::4] if K else S; N=0 # E61=1~4: 넷으로 나눠 촘촘하게. 평소에는 성긴 격자
    YS=range(40,845,46) if WIDE else (64,180,304,345,420,560,700,820); XS=(60,200,330) if WIDE else (90,250); MV=((0,13),(0,-13),(0,60),(0,-60),(13,0),(-13,0)) if WIDE else ((0,13),(0,-13),(13,0))
    for st in S:
        F=[]; p.evaluate(SET,list(st)); settle(p,420); s0=p.evaluate("ST()")
        for y in YS:
            for x in XS:
                for dx,dy in MV:
                    if not 5<y+dy<848 or p.evaluate("([x,y])=>{const e=card.shadowRoot?card.shadowRoot.elementFromPoint(x,y):document.elementFromPoint(x,y);return !!e?.closest?.('input,.tk,.rp,.spk')}",[x,y]): continue
                    N+=1; w=p.evaluate("([x,y])=>{const e=(card.shadowRoot||document).elementFromPoint(x,y);return (e?.closest('button')||e)?.className+'|'+(e?.textContent||'').trim().slice(0,14)}",[x,y]); sw(x,y,dx,dy); s1=p.evaluate("ST()")
                    if s1!=s0 and not (st[3] and s1==s0.replace('"팝업":true','"팝업":false')): F.append((x,y,dx,dy,w,s1))
                    if s1!=s0 or p.evaluate("card.v.lv")!=st[2]: p.evaluate(SET,list(st)); settle(p,420); s0=p.evaluate("ST()")
        ok(f'{st}: 밀어서 눌리는 것이 없음',not F,(len(F),F[:6]))
    print('민 횟수',N); ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); b.close()
# 마우스: 누르다 조금 밀린 것(12px)은 누른 것, 같은 단추 안이라도 멀리 끈 것(45px)은 누른 것이 아님
with sync_playwright() as pw:
    b,p=page(pw,1100,760,draw=False); c=json.load(open(ROOT+'tests/fixtures/auto.json'))
    p.evaluate("""(c)=>{for(const v of c.devices)H.states[v.e]||={entity_id:v.e,state:'on',attributes:{friendly_name:v.n||v.e},last_changed:'2026-12-28T10:00:00Z',last_updated:'2026-12-28T10:00:00Z'};document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v}""",c)
    p.wait_for_function("card.v?.up",timeout=60000); settle(p,400); p.evaluate("()=>{card.v.R.render=()=>{};card.v.segB.find(b=>b.k==='조명').click()}"); settle(p,500)
    q=p.evaluate("()=>{const r=card.v.S.querySelector('.bd .tp').getBoundingClientRect();return [r.x+30,r.y+r.height/2,r.width]}"); N=lambda: p.evaluate("calls.filter(c=>!/forecast|system_log/.test(JSON.stringify(c))).length")
    for d,w in ((45,0),(12,1),(0,1)):
        p.evaluate("calls.length=0"); p.mouse.move(q[0],q[1]); p.mouse.down(); p.mouse.move(q[0]+d,q[1],steps=4); p.mouse.up(); settle(p,300); ok(f'마우스로 {d}px 밀면 {"누른 것" if w else "누르지 않은 것"}',N()==w and q[2]>90,(N(),q))
    b.close()
print('실패',bad); sys.exit(bool(bad))
