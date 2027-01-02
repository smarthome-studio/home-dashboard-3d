"""지난 릴리즈와 지금에서 같은 순서로 모든 단추, 밀대, 집 위의 아이콘을 눌러 나간 명령, 알림, 창의 글자를 견줌. 까닭은 vs.py와 같음.
  python3 vs_cmd.py 태그 크기 상태   예) python3 vs_cmd.py v1.6.3 PC 켜짐     크기: PC 폰 / 상태: 켜짐 꺼짐 끊김 모름"""
import sys,os,re,json,subprocess; HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
if __name__=='__main__' and len(sys.argv)==4:
    tag,size,mode=sys.argv[1:]; R='/tmp/h3d-vs/'; old=R+tag+'/'; os.makedirs(old,exist_ok=True); subprocess.run(f'git -C {HERE}/.. archive {tag} dist | tar -x -C {old}',shell=True,check=True); F=[R+f'cmd_{k}.json' for k in ('old','new')]
    P=[subprocess.Popen([sys.executable,__file__,f],env={**os.environ,'SIZE':size,'MODE':mode,**e}) for f,e in zip(F,({'DIST':old+'dist/'},{}))]
    if any([q.wait() for q in P]): sys.exit('누르다가 멈춤')
    A,B=[json.load(open(f)) for f in F]; d=[k for k in {**A,**B} if A.get(k)!=B.get(k)]
    for k in d: print('다름',k,'\n   옛  ',json.dumps(A.get(k),ensure_ascii=False)[:600],'\n   지금',json.dumps(B.get(k),ensure_ascii=False)[:600])
    print(f'견준 누르기 {len({**A,**B})}, 명령이 나간 것 {sum(bool(v[0]) for k,v in B.items() if "#" in k or "아이콘" in k)}, 다른 것 {len(d)}'); sys.exit()
src=open('e63.py').read(); pre=src[:src.index('# 받을 수 있는 값인지')]; exec(pre)
import dom
D2=dict(D); MORE={'light.onoff':('on',dict(supported_color_modes=['onoff'],color_mode='onoff')),'light.dim':('on',dict(supported_color_modes=['brightness'],color_mode='brightness',brightness=77)),'cover.door':('closed',dict(device_class='garage',supported_features=11)),'cover.nopos':('open',dict(supported_features=11)),'valve.gas':('open',dict(device_class='gas',supported_features=3)),'lock.door':('locked',{}),'button.b':('unknown',{}),'scene.s':('unknown',{}),'script.s':('off',{}),'input_boolean.i':('off',{}),'binary_sensor.m':('on',dict(device_class='motion')),'sensor.t':('21.5',dict(unit_of_measurement='°C',device_class='temperature')),'water_heater.w':('eco',dict(temperature=50,current_temperature=47,min_temp=40,max_temp=60,operation_list=['eco','off'],supported_features=3)),'lawn_mower.l':('docked',dict(supported_features=7)),'camera.c':('idle',{}),'siren.s':('off',{}),'alarm_control_panel.a':('disarmed',dict(supported_features=3)),'remote.r':('on',{}),'automation.a':('on',{})}
D2.update(MORE); C2={**C,'devices':[{'e':e,'r':'a','n':e.split('.')[1]+' '+e.split('.')[0],'p':[.4+(i%8)*.6,.4+(i//8)*.7]} for i,e in enumerate(D2)]}
OFF={e:('unavailable' if 0 else {'light':'off','fan':'off','humidifier':'off','media_player':'off','climate':'off','cover':'closed','switch':'off','lock':'locked','vacuum':'cleaning','valve':'closed','input_boolean':'on','script':'on'}.get(e.split('.')[0],s)) for e,(s,a) in D2.items()}
out={}
with sync_playwright() as pw:
    for size,(w,h,t) in {'PC':(1300,900,False),'폰':(393,852,True)}.items():
        if size!=os.environ.get('SIZE',size): continue
        b,p=page(pw,w,h,t,draw=False); p.set_default_timeout(20000); fixed_time(p,'2026-12-29T03:00:00Z')
        for mode in ('켜짐','꺼짐','끊김','모름'):
            if mode!=os.environ.get('MODE',mode): continue
            DD={e:(s if mode=='켜짐' else OFF[e] if mode=='꺼짐' else {'끊김':'unavailable','모름':'unknown'}[mode],a) for e,(s,a) in D2.items()}
            p.evaluate(SIM,[C2,DD,T]); p.wait_for_function("()=>card.v?.up"); settle(p,400); L=p.evaluate("()=>card.v.devs.map(d=>d.e)"); out[f'{size} {mode} 기기']=L
            p.evaluate("()=>{window.S0=structuredClone(H.states);window.RS=()=>{LOG.length=0;TO.length=0;card.v.pend={};H={...H,states:structuredClone(S0)};card.hass=H}}")
            for e in L:
                p.evaluate("(e)=>{RS();card.v.more(e)}",e); settle(p,120); Q="()=>{const r=card.v.pop?.el;return r?[...r.querySelectorAll('button,input,select,[role=slider],[role=switch],.sl,.bar')]:[]}"
                N=p.evaluate("()=>{const A=(%s)();return A.map(x=>[x.tagName,x.className,(x.getAttribute('aria-label')||x.textContent||'').trim().slice(0,24),x.disabled||false])}"%Q); out[f'{size} {mode} {e} 창']=[N,p.evaluate("()=>card.v.pop?.el.innerText.replace(/\\s+/g,' ')||''")]
                if size=='폰' and mode in('끊김','모름'): p.evaluate("card.v.popEnd()"); continue
                for i,(tg,cl,nm,ds) in enumerate(N):
                    if re.search('닫기|기록',nm): continue
                    wide=[.5]
                    r0=p.evaluate("(i)=>{if(!card.v.pop)return null;const x=(%s)()[i];x?.scrollIntoView({block:'center'});const r=x?.getBoundingClientRect();return r&&[r.x,r.y,r.width,r.height]}"%Q,i)
                    if r0 and r0[2]>150 and ('sl' in cl or tg=='INPUT' or 'slider' in cl): wide=[.12,.5,.88]
                    for f in wide:
                        p.evaluate("(e)=>{card.v.popEnd?.();RS();card.v.more(e)}",e); settle(p,60); r=p.evaluate("(i)=>{const x=(%s)()[i];x?.scrollIntoView({block:'center'});const r=x?.getBoundingClientRect();return r&&[r.x,r.y,r.width,r.height]}"%Q,i)
                        if not r or r[2]<2: continue
                        x,y=r[0]+r[2]*f,r[1]+r[3]/2; (p.touchscreen.tap(x,y) if t else p.mouse.click(x,y)); settle(p,700)
                        out[f'{size} {mode} {e} #{i} {nm} @{f}']=[p.evaluate("()=>LOG.filter(q=>q.d!=='system_log').map(q=>[q.d,q.s,q.x])"),p.evaluate("()=>TO.slice()"),p.evaluate("()=>card.v.pop?.el.innerText.replace(/\\s+/g,' ')||'닫힘'")]
                p.evaluate("()=>card.v.popEnd?.()")
            # 집 위의 아이콘: 짧게, 길게
            p.evaluate("()=>{RS();card.v.segB[0].click();card.v.pick('a')}"); settle(p,900); M=p.evaluate("()=>[...card.v.ov.querySelectorAll('.mk')].map((m,i)=>{const r=m.getBoundingClientRect();return [i,m.getAttribute('aria-label')||m.textContent,r.x+r.width/2,r.y+r.height/2,r.width>4&&r.x>0&&r.right<innerWidth&&getComputedStyle(m).visibility!=='hidden']})")
            for i,nm,x,y,v in M:
                if not v: continue
                for ms in (60,1300):
                    p.evaluate("()=>{card.v.popEnd?.();RS()}"); settle(p,60)
                    if t:
                        cd=globals().setdefault('CD_'+size,p.context.new_cdp_session(p)); cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); p.wait_for_timeout(ms); cd.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
                    else: p.mouse.move(x,y); p.mouse.down(); p.wait_for_timeout(ms); p.mouse.up()
                    settle(p,500); out[f'{size} {mode} 아이콘 {nm[:30]} {ms}']=[p.evaluate("()=>LOG.filter(q=>q.d!=='system_log').map(q=>[q.d,q.s,q.x])"),p.evaluate("()=>TO.slice()"),p.evaluate("()=>card.v.pop?.el.innerText.replace(/\\s+/g,' ')||'닫힘'")]
            print(size,mode,len(out),flush=True)
        b.close()
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False); print('끝',len(out),sum(len(v[0])>0 for k,v in out.items() if '#' in k or '아이콘' in k),[e for e in ERR if 'PAGE' in e][:3])
