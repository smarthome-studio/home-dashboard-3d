"""다른 집 환경: 날씨 통합마다 다른 예보, 다른 회사 기기. 기기 창에는 기기가 지원하는 것만 나오고, 누르면 그 기기가 아는 값만 보냄"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:600]); c or bad.append(n)
W={'하루 예보, km/h':(dict(temperature=-1.5,humidity=60,wind_speed=14.4,wind_speed_unit='km/h',wind_bearing=315.2,supported_features=3,temperature_unit='°C'),'daily'),
'시간별만':(dict(temperature=5,wind_speed=2,wind_speed_unit='m/s',wind_bearing='NW',supported_features=2),'hourly'),
'하루 두 번':(dict(temperature=5,supported_features=4),'twice_daily'),'예보 없음':(dict(temperature=5,supported_features=0),''),'최저기온 없음':(dict(temperature=5,supported_features=1),'nolow')}
dev=[('light.hue','on',dict(supported_color_modes=['xy','color_temp'],color_mode='xy',brightness=100,rgb_color=[255,0,0],min_color_temp_kelvin=2000,max_color_temp_kelvin=6500)),('light.simple','off',dict(supported_color_modes=['brightness'])),
('climate.samsung','cool',dict(hvac_modes=['off','cool','dry','fan_only','heat_cool'],fan_modes=['Auto','Low','High','turbo'],swing_modes=['off','both'],preset_modes=['none','windFree'],current_temperature=27,temperature=24,min_temp=16,max_temp=30,target_temp_step=1,supported_features=441)),
('climate.trv','heat',dict(hvac_modes=['heat','off'],current_temperature=20.5,temperature=21.5,min_temp=5,max_temp=30,target_temp_step=.5,supported_features=1)),('climate.range','heat_cool',dict(hvac_modes=['heat_cool','off'],current_temperature=22,target_temp_low=20,target_temp_high=25,supported_features=2)),('climate.auto','off',dict(hvac_modes=['off','auto'],current_temperature=20,temperature=21,min_temp=5,max_temp=30,supported_features=1)),
('fan.dyson','on',dict(percentage=40,percentage_step=10,oscillating=False,supported_features=11,preset_modes=['auto','normal'],preset_mode='normal')),('fan.onoff','off',dict(supported_features=0)),
('vacuum.roborock','docked',dict(fan_speed_list=['quiet','balanced','turbo'],fan_speed='balanced',battery_level=88,supported_features=14204)),('vacuum.basic','cleaning',dict(supported_features=12288)),
('cover.tilt','open',dict(current_position=60,current_tilt_position=30,supported_features=255)),('cover.nopos','closed',dict(supported_features=3)),
('media_player.lg','playing',dict(source_list=['HDMI1','넷플릭스'],source='HDMI1',volume_level=.3,media_title='곡',supported_features=152461|2048)),('media_player.sonos','idle',{}),('humidifier.lv','on',dict(humidity=50,min_humidity=30,max_humidity=80,available_modes=['auto','sleep'],mode='auto',supported_features=1)),('switch.plug','on',{}),('lock.door','locked',{}),('binary_sensor.door','on',dict(device_class='door')),('sensor.pm','23',dict(device_class='pm25',unit_of_measurement='µg/m³'))]
with sync_playwright() as pw:
    b,p=page(pw,1300,800,draw=False); p.set_default_timeout(30000); n=0
    for name,(a,ty) in W.items():
        ERR.clear(); n+=1
        r=p.evaluate("""async([dev,a,ty,n])=>{const S={};for(const [e,s,at] of dev)S[e]={entity_id:e,state:s,attributes:{friendly_name:e,...at},last_changed:new Date().toISOString()};S['weather.w']={entity_id:'weather.w',state:'partlycloudy',attributes:a,last_changed:''};S['sensor.b1']={entity_id:'sensor.b1',state:'12',attributes:{device_class:'battery',friendly_name:'도어 배터리',unit_of_measurement:'%'}};S['person.a']={entity_id:'person.a',state:'home',attributes:{friendly_name:'가'},last_changed:new Date(0).toISOString()};window.asked=[];
         const N=new Date(),D=(d,h=0)=>new Date(N.getFullYear(),N.getMonth(),N.getDate()+d,h).toISOString(),fc=(t)=>{const L=[];if(t=='nolow'||t=='daily')for(let i=0;i<4;i++)L.push({datetime:D(i),condition:'rainy',temperature:5+i,...(t=='nolow'?{}:{templow:-i}),precipitation_probability:30});if(t=='hourly')for(let i=0;i<72;i++)L.push({datetime:D(0,i),condition:i%2?'cloudy':'sunny',temperature:i%24});if(t=='twice_daily')for(let i=0;i<6;i++)L.push({datetime:D(0,6+i*12),is_daytime:i%2==0,condition:'cloudy',temperature:i%2?1:9});return L};
         const h={...H,states:S,entities:{},callWS:async(q)=>{if(q.service=='get_forecasts'){asked.push(q.service_data.type);const t=q.service_data.type;if(!ty||(ty!='nolow'&&t!=ty))throw new Error('unsupported');return {response:{'weather.w':{forecast:fc(ty)}}}}return H.callWS(q)}};
         const c={type:'custom:home-dashboard-3d',face:100+n,weather:'weather.w',rooms:[{id:'a',name:'거실',rects:[[0,0,6,6]]}],walls:[],windows:[],furniture:[],devices:dev.filter(d=>!/^(lock|sensor|binary)/.test(d[0])).map(([e],i)=>({e,r:'a',n:e.split('.')[1],p:[.5+i%5,.5+(i/5|0)]}))};
         document.body.innerHTML='<div id=q style="width:1300px;height:800px"></div>';const e=document.createElement('home-dashboard-3d');e.setConfig(c);e.hass=h;q.append(e);const t0=performance.now();while(!e.v?.up&&performance.now()-t0<20000)await __h3d.wait(100);await __h3d.wait(500);const v=e.v,o={};
         o.wx=v.S.querySelector('.wxc')?.textContent||'';v.goTab('info');await __h3d.wait(900);o.info=Object.fromEntries([...v.ic.querySelectorAll('section')].map(s=>[s.dataset.id,s.textContent]));o.asked=asked;window.vv=v;const wd=i=>'일월화수목금토'[new Date(D(i)).getDay()];o.day=[0,1,2,3].map(i=>new Date(D(i)).getDate()+' '+wd(i));return o}""",[dev,a,ty,n]); x=r['info'].get('wx',''); T1=f"{a['temperature']}°"
        ok(name+': 지금 온도와 날씨가 홈과 정보 탭에',T1 in r['wx'] and '구름 조금' in r['wx'] and T1 in x and '구름 조금' in x,(r['wx'],x)); ok(name+': 되는 예보만 한 번 물어봄',r['asked']==([{'nolow':'daily'}.get(ty,ty)] if ty else []),r['asked']); ok(name+': 깨진 값이 글자로 새지 않음',not re.search(r'undefined|NaN|null|Infinity',json.dumps(r['info'],ensure_ascii=False)),r['info'])
        day=lambda i:'오늘' if i==0 else r['day'][i]; exp={'daily':[('30%',f'{-i}°' if i else '0°',f'{5+i}°') for i in range(4)],'nolow':[('30%',f'{5+i}°') for i in range(4)],'hourly':[('0°','23°')]*3,'twice_daily':[('1°','9°')]*3,'':[]}[ty]; j=x.find('오늘'); t=x[j:] if j>=0 else ''; q=0; miss=[]
        for i,V in enumerate(exp):
            k=t.find(day(i),q); e=t.find(day(i+1),k+1) if i+1<len(exp) else len(t); s=t[k+len(day(i)):e]
            if k<0 or e<0 or re.sub(r'\s','',s)!=''.join(V).replace('-0°','0°'): miss.append((day(i),V,s))
            q=max(k,0)
        ok(name+(': 오늘부터 날마다 최저·최고가 맞음' if exp else ': 예보 줄이 없음'),not miss and (bool(exp) or '오늘' not in x),(miss,x))
        if 'wind_speed' in a: ok(name+': 바람은 m/s와 한국어 방위로',re.search(r'북서\s*'+('4' if n==1 else '2')+'m/s',x),x)
        E_=[e for e in ERR if 'parallel' not in e]; ok(name+': 콘솔 오류 없음',not E_,E_[:3])
        if n==1: ok('배터리 카드에 부족한 것, 가족 카드에 사람','12%' in r['info'].get('bat','') and '도어' in r['info']['bat'] and '가' in r['info'].get('ppl',''),r['info'])
    p.screenshot(path=TMP+'i1.png')
    # 기기마다 창 열기: [상태에 있어야 할 말, 보여야 할 단추·항목, 없어야 할 것]
    ERR.clear(); R=p.evaluate("""async()=>{const v=vv,o={};v.goTab('room','');for(const d of v.devs){v.more(d.e);await __h3d.wait(120);const P=v.S.querySelector('.pp'),L=[];if(P)for(const e of P.querySelectorAll('*'))for(const t of e.childNodes)if(t.nodeType==3&&t.data.trim()&&e.getClientRects().length)L.push(t.data.trim());if(P)for(const e of P.querySelectorAll('button[aria-label]'))if(e.getClientRects().length)L.push(e.getAttribute('aria-label'));o[d.e]=L;v.popEnd()}return o}""")
    X={'light.hue':('켜짐 · 39%',['밝기','색온도','색'],[]),'light.simple':('꺼짐',['밝기'],['색온도','색']),'climate.samsung':('냉방',['설정 온도','운전','냉방','제습','송풍','자동','끔','바람 세기','방식'],['난방']),'climate.trv':('난방',['설정 온도','끔'],['운전','바람 세기','방식']),'climate.range':('자동',['최저 온도','최고 온도','끔'],['설정 온도','바람 세기']),'climate.auto':('꺼져 있음',['설정 온도','끔'],['바람 세기']),
       'fan.dyson':('켜짐 · 40%',['바람 세기','회전','바람 종류'],[]),'fan.onoff':('꺼져 있음',['켜기','끄기'],['바람 세기','회전','바람 종류']),'vacuum.roborock':('충전대에서 쉬는 중',['흡입 세기','조용','보통','최대','집 전체 청소 시작','길게 눌러 소리로 찾기'],['잠시 멈춤']),'vacuum.basic':('청소 중',[],['흡입 세기','집 전체 청소 시작','잠시 멈춤','충전대로 보내기','길게 눌러 소리로 찾기']),'cover.tilt':('60%',['열기','멈춤','닫기','열린 정도'],[]),'cover.nopos':('닫힘',['열기','닫기'],['멈춤','열린 정도']),
       'media_player.lg':('곡',['켜기','끄기','소리','입력','넷플릭스','음소거'],['다음','이전']),'media_player.sonos':('켜져 있음',[],['켜기','소리','입력','음소거']),'humidifier.lv':('가습 중',['목표 습도','가습 방식','켜기','끄기'],[]),'switch.plug':('켜짐',['켜기','끄기'],[])}
    ok('기기마다 창이 열림',set(R)==set(X) and all(len(v)>3 for v in R.values()),{k:len(v) for k,v in R.items()})
    for e,(st,Y,N) in X.items(): L=R.get(e,[]); m=[y for y in Y if y not in L]; u=[y for y in N if y in L]; ok(f'{e}: 지원하는 것만 나옴',st in ' '.join(L) and not m and not u,{'없음':m,'있으면 안 됨':u,'화면':L})
    # 켤 때 보내는 운전 모드는 그 기기가 아는 것
    r=p.evaluate("""async()=>{const o={};for(const [e,t] of [['climate.auto','난방'],['climate.samsung','제습']]){calls.length=0;vv.more(e);await __h3d.wait(150);[...vv.S.querySelectorAll('.pp button')].find(b=>b.textContent.trim()==t||(t=='난방'&&/^(난방|자동|켜기)$/.test(b.textContent.trim())))?.click();await __h3d.wait(700);o[e]=calls.map(c=>[].concat(c).find(q=>q&&q.hvac_mode)?.hvac_mode||c.service_data?.hvac_mode).filter(Boolean);vv.popEnd()}return o}"""); ok('운전 모드는 기기가 가진 것만 보냄',r=={'climate.auto':['auto'],'climate.samsung':['dry']},r)
    E_=[e for e in ERR if 'parallel' not in e]; ok('콘솔 오류 없음',not E_,E_[:4]); b.close()
print('실패',bad); sys.exit(bool(bad))
