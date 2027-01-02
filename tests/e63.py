"""팝업의 모든 조작: HA처럼 명령을 받아 상태를 바꿔 주는 모의 기기로, 단추·밀대·−/+를 하나씩 눌러
① 기기가 받을 수 있는 값으로 알맞은 명령이 한 번 나가는지 ② 화면이 그 상태를 보이는지 ③ 잘 됐는데 실패했다고 알리지 않는지(기기는 값을 반올림해 돌려줌) ④ 거절하면 되돌아가는지"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:700]); c or bad.append(n)
T='2026-12-28T10:00:00Z'; D={'light.full':('on',dict(supported_color_modes=['color_temp','hs'],color_mode='color_temp',brightness=128,color_temp_kelvin=3003,min_color_temp_kelvin=2000,max_color_temp_kelvin=6535)),
 'fan.six':('on',dict(supported_features=59,percentage=50,percentage_step=100/6,preset_modes=['sleep','nature'],preset_mode=None,oscillating=False)),'fan.three':('on',dict(supported_features=57,percentage=33,percentage_step=100/3,preset_modes=['auto'],preset_mode=None)),'fan.five':('on',dict(supported_features=49,percentage=40,percentage_step=20)),
 'humidifier.h':('on',dict(humidity=50,min_humidity=30,max_humidity=70,target_humidity_step=5,current_humidity=41.3,available_modes=['auto','low','sleep'],mode='auto',supported_features=1)),
 'media_player.tv':('on',dict(supported_features=152461,volume_level=.33,is_volume_muted=False,device_class='tv',source_list=['HDMI 1','넷플릭스','유튜브'],source='HDMI 1')),
 'climate.ac':('cool',dict(hvac_modes=['off','cool','dry','fan_only','heat'],temperature=24,current_temperature=26.4,min_temp=18,max_temp=30,target_temp_step=.5,fan_modes=['low','medium','high','auto'],fan_mode='auto',preset_modes=['none','sleep'],preset_mode='none',swing_modes=['on','off'],swing_mode='off',swing_horizontal_modes=['on','off'],swing_horizontal_mode='off',supported_features=441)),
 'climate.boiler':('heat',dict(hvac_modes=['off','heat'],temperature=22,current_temperature=20.1,min_temp=5,max_temp=40,target_temp_step=1,hvac_action='heating',supported_features=385)),
 'climate.two':('heat_cool',dict(hvac_modes=['off','heat_cool'],target_temp_low=20,target_temp_high=25,temperature=None,current_temperature=22,min_temp=10,max_temp=32,target_temp_step=1,supported_features=386)),
 'cover.c':('open',dict(current_position=60,supported_features=15)),'cover.blind':('open',dict(current_tilt_position=40,supported_features=240)),
 'vacuum.v':('docked',dict(supported_features=14332,fan_speed='standard',fan_speed_list=['quiet','standard','turbo'],battery_level=80)),'switch.s':('on',{}),'lock.l':('unlocked',{})}
C={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,5,4]]}],'devices':[{'e':e,'r':'a','n':e.split('.')[1],'p':[1,1]} for e in D]}
SIM=r"""([c,D,T])=>{const S={};for(const [e,[s,a]] of Object.entries(D))S[e]={entity_id:e,state:s,attributes:{friendly_name:e,...a},last_changed:T,last_updated:T};H.states={...H.states,...S};
 const st0=window.setTimeout;window.setTimeout=(f,d,...a)=>st0(f,d>=10000&&!window.REAL15?d/30:d,...a); /* 15초짜리 기다림만 0.5초로 */
 window.NG=null;window.LOG=[];window.TO=[];const q=(v,n)=>Math.round(v/n)*n;
 H.formatEntityAttributeValue=(s,at,x)=>String(x);H.formatEntityState=(s,x)=>String(x??s.state);
 const AP={light:{turn_on(s,a,x){s.state='on';if(x.brightness_pct!=null)a.brightness=Math.round(Math.round(x.brightness_pct*2.54)*255/254);if(x.color_temp_kelvin)a.color_temp_kelvin=Math.round(1e6/Math.round(1e6/x.color_temp_kelvin));if(x.hs_color)a.hs_color=x.hs_color},turn_off(s){s.state='off'}},
  fan:{turn_on(s){s.state='on'},turn_off(s){s.state='off'},set_percentage(s,a,x){const n=Math.ceil(x.percentage/a.percentage_step-1e-6);a.percentage=Math.floor(n*a.percentage_step+1e-6);a.preset_mode=null},set_preset_mode(s,a,x){a.preset_mode=x.preset_mode},oscillate(s,a,x){a.oscillating=x.oscillating}},
  humidifier:{turn_on(s){s.state='on'},turn_off(s){s.state='off'},set_humidity(s,a,x){a.humidity=x.humidity},set_mode(s,a,x){a.mode=x.mode}},
  media_player:{turn_on(s){s.state='on'},turn_off(s){s.state='off'},volume_set(s,a,x){a.volume_level=Math.fround(x.volume_level)},volume_mute(s,a,x){a.is_volume_muted=x.is_volume_muted},select_source(s,a,x){a.source=x.source},media_play_pause(){},media_previous_track(){},media_next_track(){}},
  climate:{turn_off(s){s.state='off'},turn_on(s){s.state='heat'},set_hvac_mode(s,a,x){s.state=x.hvac_mode},set_temperature(s,a,x){for(const k of ['temperature','target_temp_low','target_temp_high'])if(x[k]!=null)a[k]=x[k]},set_fan_mode(s,a,x){a.fan_mode=x.fan_mode},set_preset_mode(s,a,x){a.preset_mode=x.preset_mode},set_swing_mode(s,a,x){a.swing_mode=x.swing_mode},set_swing_horizontal_mode(s,a,x){a.swing_horizontal_mode=x.swing_horizontal_mode}},
  cover:{open_cover(s,a){a.current_position=100;s.state='open'},close_cover(s,a){a.current_position=0;s.state='closed'},stop_cover(){},set_cover_position(s,a,x){a.current_position=x.position;s.state=x.position?'open':'closed'},open_cover_tilt(s,a){a.current_tilt_position=100},close_cover_tilt(s,a){a.current_tilt_position=0},stop_cover_tilt(){},set_cover_tilt_position(s,a,x){a.current_tilt_position=x.tilt_position}},
  vacuum:{start(s){s.state='cleaning'},pause(s){s.state='paused'},return_to_base(s){s.state='docked'},locate(){},set_fan_speed(s,a,x){a.fan_speed=x.fan_speed}},switch:{turn_on(s){s.state='on'},turn_off(s){s.state='off'}},lock:{lock(s){s.state='locked'},unlock(s){s.state='unlocked'}}};
 const run=(d,s,x)=>{const e=[x?.entity_id].flat()[0],f=AP[d]?.[s];if(d==='system_log')return Promise.resolve();LOG.push({d,s,x:{...x},known:!!f});if(NG)return Promise.reject(new Error(NG));if(f)st0(()=>{const o=H.states[e],n={...o,attributes:{...o.attributes},last_updated:new Date().toISOString()};f(n,n.attributes,x);H={...H,states:{...H.states,[e]:n}};card.hass=H},30);return Promise.resolve({})};
 H.callService=(d,s,x,t)=>run(d,s,{...x,...t});H.callWS=async(m)=>m.type==='call_service'?run(m.domain,m.service,{...m.service_data,...m.target}):/^(history|recorder)/.test(m.type)?{}:{value:[]};
 document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='position:fixed;inset:0;display:block';window.card=v;v.addEventListener('hass-notification',e=>TO.push(e.detail.message));v.setConfig(c);v.hass=H;document.body.append(v)}"""
# 받을 수 있는 값인지
def fits(c,a):
    x=c['x']; s=c['s']; r=lambda k,lo,hi:k in x and isinstance(x[k],(int,float)) and lo<=x[k]<=hi
    return {'set_percentage':lambda:r('percentage',0,100),'volume_set':lambda:r('volume_level',0,1),'set_humidity':lambda:r('humidity',a['min_humidity'],a['max_humidity']),'set_cover_position':lambda:r('position',0,100),'set_cover_tilt_position':lambda:r('tilt_position',0,100),
      'set_temperature':lambda:all(a['min_temp']<=x[k]<=a['max_temp'] for k in x if 'temp' in k) and any('temp' in k for k in x),'set_hvac_mode':lambda:x['hvac_mode'] in a['hvac_modes'],'set_fan_mode':lambda:x['fan_mode'] in a['fan_modes'],'set_preset_mode':lambda:x['preset_mode'] in a['preset_modes'],'set_mode':lambda:x['mode'] in a['available_modes'],'select_source':lambda:x['source'] in a['source_list'],'set_fan_speed':lambda:x['fan_speed'] in a['fan_speed_list'],
      'set_swing_mode':lambda:x['swing_mode'] in a['swing_modes'],'set_swing_horizontal_mode':lambda:x['swing_horizontal_mode'] in a['swing_horizontal_modes'],'oscillate':lambda:isinstance(x['oscillating'],bool)}.get(s,lambda:True)()
LIST="()=>[...card.v.S.querySelectorAll('.pp button,.pp input')].map((b,i)=>({i,t:(b.getAttribute('aria-label')||b.textContent).trim(),r:b.type==='range',h:!b.offsetParent,d:b.disabled,min:+b.min,max:+b.max})).filter(b=>!b.h&&!b.d&&!/닫기|자세히|되돌리기|취소|크게/.test(b.t))"
with sync_playwright() as pw:
    b,p=page(pw,393,852,True,draw=False); p.set_default_timeout(30000); N=0
    for e,(s0,a0) in D.items():
        F=[]; p.evaluate(SIM,[C,D,T]); p.wait_for_function("()=>card.v?.up"); settle(p,200); op=lambda:(p.evaluate("(e)=>{card.v.popEnd?.(true);card.v.more(e)}",e),settle(p,150)); op()
        for it in p.evaluate(LIST):
            for val in ([.07,.5,.83] if it['r'] else [None]):
                # 누를 때마다 처음 상태에서
                p.evaluate("([e,s,a])=>{const o=H.states[e];H={...H,states:{...H.states,[e]:{...o,state:s,attributes:{friendly_name:e,...a},last_updated:new Date().toISOString()}}};card.hass=H;LOG.length=0;TO.length=0}",[e,s0,a0]); op()
                was=p.evaluate("(i)=>[...card.v.S.querySelectorAll('.pp button,.pp input')][i]?.getAttribute('aria-pressed')",it['i'])
                hold='길게 눌러' in it['t']; sel="([i])=>[...card.v.S.querySelectorAll('.pp button,.pp input')][i]"
                if it['r']: v=round(it['min']+(it['max']-it['min'])*val); p.evaluate("([i,v])=>{const r=[...card.v.S.querySelectorAll('.pp button,.pp input')][i];r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}))}",[it['i'],v]); nm=f"{it['t']}={v}"
                else:
                    p.evaluate("(i)=>[...card.v.S.querySelectorAll('.pp button,.pp input')][i].scrollIntoView({block:'center'})",it['i']); settle(p,60); q=p.evaluate("(i)=>{const r=[...card.v.S.querySelectorAll('.pp button,.pp input')][i].getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",it['i']); nm=it['t']
                    touch(p,*q,ms=1500) if hold else p.touchscreen.tap(*q)
                N+=1; settle(p,900); p.wait_for_function("()=>!Object.values(card.v.pop?.wt||{}).some(w=>w.s)",timeout=5000); real(p,650,'15초를 줄인 기다림이 끝날 때까지'); L=p.evaluate('LOG'); A=p.evaluate("(e)=>({...H.states[e].attributes,_s:H.states[e].state})",e); to=p.evaluate('TO')
                same=p.evaluate("(e)=>true",e)
                if len(L)>1: F.append((nm,'명령이 여러 번',L))
                elif L and not (L[0]['known'] and L[0]['x'].get('entity_id')==e and fits(L[0],a0)): F.append((nm,'받을 수 없는 명령',L))
                elif not L and not p.evaluate("(i)=>[...card.v.S.querySelectorAll('.pp button,.pp input')][i]?.getAttribute('aria-pressed')==='true'",it['i']): F.append((nm,'아무 일도 없음',to))
                if to: F.append((nm,'알림',to,{k:v2 for k,v2 in A.items() if k in ('percentage','brightness','color_temp_kelvin','volume_level')}))
                w=p.evaluate("()=>Object.keys(card.v.pop?.wt||{})")
                if w: F.append((nm,'아직 기다리는 표시',w))
                if not w and p.evaluate("()=>/보내는 중/.test(card.v.pop?.el.textContent||'')"): F.append((nm,'됐는데도 머리에 보내는 중이 남음'))
                # 고르지 않았던 것을 눌렀으면, 기기가 답한 뒤에 그것이 골라져 있어야 함(다른 단이 켜지면 안 됨)
                if was=='false' and L and p.evaluate("(i)=>[...card.v.S.querySelectorAll('.pp button,.pp input')][i]?.getAttribute('aria-pressed')",it['i'])!='true': F.append((nm,'눌렀는데 그것이 골라지지 않음',L,A))
        ok(f'{e}: 모든 조작이 알맞게 나가고 실패했다고 하지 않음',not F,F[:6])
        # 거절: 화면이 되돌아가고 까닭을 알림
        its=[x for x in p.evaluate(LIST) if not x['r'] and '길게' not in x['t']]; R=[]
        for it in its[:8]:
            p.evaluate("([e,s,a])=>{const o=H.states[e];H={...H,states:{...H.states,[e]:{...o,state:s,attributes:{friendly_name:e,...a}}}};card.hass=H;LOG.length=0;TO.length=0;NG='기기가 거절함'}",[e,s0,a0]); op(); b4=p.evaluate("(i)=>{const x=[...card.v.S.querySelectorAll('.pp button,.pp input')][i];return x?.getAttribute('aria-pressed')}",it['i'])
            p.evaluate("(i)=>[...card.v.S.querySelectorAll('.pp button,.pp input')][i].click()",it['i']); settle(p,1000); real(p,200,'거절이 돌아올 때까지'); g=p.evaluate("(i)=>({n:LOG.length,to:[...TO],w:Object.keys(card.v.pop?.wt||{}),a:[...card.v.S.querySelectorAll('.pp button,.pp input')][i]?.getAttribute('aria-pressed')})",it['i'])
            if g['n'] and (g['w'] or g['a']!=b4 or not any('거절' in t for t in g['to'])): R.append((it['t'],b4,g))
            p.evaluate("NG=null")
        ok(f'{e}: 거절하면 처음 모습으로 돌아가고 까닭을 알림',not R,R[:3])
    # 기기가 반올림해 답한 것은 15초를 기다리지 않고 바로 된 것으로 봄 (여기서는 기다림을 줄이지 않음)
    for e,i,v,k in (('light.full','색온도',4268,'k'),('light.full','밝기',37,'b'),('fan.five','바람 세기',2,'sp')):
        p.evaluate(SIM,[C,D,T]); p.wait_for_function("()=>card.v?.up"); p.evaluate("(e)=>{window.REAL15=1;card.v.more(e)}",e); settle(p,300); p.evaluate("([i,v])=>{const r=card.v.S.querySelector(`.pp input[aria-label='${i}']`);r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}))}",[i,v])
        try: p.wait_for_function("(k)=>LOG.length&&!card.v.pop.wt[k]",arg=k,timeout=9000); g=True
        except Exception: g=False
        ok(f'{e} {i}: 기기가 답하면 바로 된 것으로 봄',g,p.evaluate("()=>[LOG,Object.keys(card.v.pop.wt)]")); p.evaluate('window.REAL15=0')
    print('누른 횟수',N); ok('화면 오류 없음',not [x for x in ERR if 'PAGE' in x],ERR[:3]); b.close()
print('실패',bad); sys.exit(bool(bad))
