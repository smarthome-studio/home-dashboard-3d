# 다른 집 환경: 다른 회사 기기, 다른 날씨 통합, 없는 정보
from et import *
import sys
NAV=dict(temperature=3,humidity=50)
def day(i): return f'2026-12-{28+i:02d}T00:00:00+09:00'
W={'met(하루, km/h)':(dict(temperature=-1.5,humidity=60,wind_speed=14.4,wind_speed_unit='km/h',wind_bearing=315.2,supported_features=3,temperature_unit='°C'),'daily'),
'시간별만':(dict(temperature=5,wind_speed=2,wind_speed_unit='m/s',wind_bearing='NW',supported_features=2),'hourly'),
'하루 두 번':(dict(temperature=5,supported_features=4),'twice_daily'),'예보 없음':(dict(temperature=5,supported_features=0),''),'최저기온 없음':(dict(temperature=5,supported_features=1),'nolow')}
dev=[('light.hue','on',dict(supported_color_modes=['xy','color_temp'],color_mode='xy',brightness=100,rgb_color=[255,0,0],min_color_temp_kelvin=2000,max_color_temp_kelvin=6500)),('light.simple','off',dict(supported_color_modes=['brightness'])),
('climate.samsung','cool',dict(hvac_modes=['off','cool','dry','fan_only','heat_cool'],fan_modes=['Auto','Low','High','turbo'],swing_modes=['off','both'],preset_modes=['none','windFree'],current_temperature=27,temperature=24,min_temp=16,max_temp=30,target_temp_step=1,supported_features=441)),
('climate.trv','heat',dict(hvac_modes=['heat','off'],current_temperature=20.5,temperature=21.5,min_temp=5,max_temp=30,target_temp_step=.5,supported_features=1)),('climate.range','heat_cool',dict(hvac_modes=['heat_cool','off'],current_temperature=22,target_temp_low=20,target_temp_high=25,supported_features=2)),
('fan.dyson','on',dict(percentage=40,percentage_step=10,oscillating=False,supported_features=7,preset_modes=['auto','normal'],preset_mode='normal')),('fan.onoff','off',dict(supported_features=0)),
('vacuum.roborock','docked',dict(fan_speed_list=['quiet','balanced','turbo'],fan_speed='balanced',battery_level=88,supported_features=14204)),('vacuum.basic','cleaning',dict(supported_features=12288)),
('cover.tilt','open',dict(current_position=60,current_tilt_position=30,supported_features=255)),('cover.nopos','closed',dict(supported_features=3)),
('media_player.lg','playing',dict(source_list=['HDMI1','넷플릭스'],source='HDMI1',volume_level=.3,media_title='곡',supported_features=152461)),('media_player.sonos','idle',{}),('humidifier.lv','on',dict(humidity=50,min_humidity=30,max_humidity=80,available_modes=['auto','sleep'],mode='auto',supported_features=1)),('switch.plug','on',{}),('lock.door','locked',{}),('binary_sensor.door','on',dict(device_class='door')),('sensor.pm','23',dict(device_class='pm25',unit_of_measurement='µg/m³'))]
with sync_playwright() as pw:
    b,p=page(pw,1300,800)
    for name,(a,ty) in W.items():
        ERR.clear()
        r=p.evaluate("""async([dev,a,ty])=>{const S={...H.states};for(const k in S)delete S[k];for(const [e,s,at] of dev)S[e]={entity_id:e,state:s,attributes:{friendly_name:e,...at},last_changed:new Date().toISOString()};S['weather.w']={entity_id:'weather.w',state:'partlycloudy',attributes:a,last_changed:''};S['sensor.b1']={entity_id:'sensor.b1',state:'12',attributes:{device_class:'battery',friendly_name:'도어 배터리',unit_of_measurement:'%'}};S['person.a']={entity_id:'person.a',state:'home',attributes:{friendly_name:'가'},last_changed:new Date(0).toISOString()};window.asked=[];
         const fc=(t)=>{const L=[];if(t=='nolow'||t=='daily')for(let i=0;i<4;i++)L.push({datetime:new Date(Date.UTC(2026,11,28+i)).toISOString(),condition:'rainy',temperature:5+i,...(t=='nolow'?{}:{templow:-i}),precipitation_probability:30});if(t=='hourly')for(let i=0;i<48;i++)L.push({datetime:new Date(Date.UTC(2026,11,28,i)).toISOString(),condition:i%2?'cloudy':'sunny',temperature:i%24});if(t=='twice_daily')for(let i=0;i<6;i++)L.push({datetime:new Date(Date.UTC(2026,11,28,i*12)).toISOString(),is_daytime:i%2==0,condition:'cloudy',temperature:i%2?1:9});return L};
         const h={...H,states:S,entities:{},callWS:async(q)=>{if(q.service=='get_forecasts'){asked.push(q.service_data.type);const t=q.service_data.type;if(!ty||(ty!='nolow'&&t!=ty))throw new Error('unsupported');return {response:{'weather.w':{forecast:fc(ty)}}}}return H.callWS(q)}};
         const c={x_:JSON.stringify(a)+ty,type:'custom:home-dashboard-3d',weather:'weather.w',rooms:[{id:'a',name:'거실',rects:[[0,0,6,6]]}],walls:[],windows:[],furniture:[],devices:dev.filter(d=>!/^(lock|sensor|binary)/.test(d[0])).map(([e],i)=>({e,r:'a',n:e.split('.')[1],p:[.5+i%5,.5+(i/5|0)]}))};
         document.body.innerHTML='<div id=q style="width:1300px;height:800px"></div>';const e=document.createElement('home-dashboard-3d');e.setConfig(c);e.hass=h;q.append(e);await new Promise(r=>setTimeout(r,2500));const v=e.v,o={};
         const tx=[];for(const d of c.devices){try{v.open?v.open(v.devs.find(x=>x.e==d.e)):0;v.popOpen?.(v.devs.find(x=>x.e==d.e))}catch(x){tx.push(d.e+x)}}
         o.wx=v.S.querySelector('.wxc')?.textContent;v.goTab('info');await new Promise(r=>setTimeout(r,900));o.info=[...v.ic.querySelectorAll('section')].map(s=>s.dataset.id+': '+s.textContent.slice(0,230));o.asked=asked;o.tx=tx;window.vv=v;return o}""",[dev,a,ty])
        print('##',name,json.dumps(r,ensure_ascii=False)[:900]); print('  ERR',[x for x in ERR if 'parallel' not in x][:3])
    p.screenshot(path='/tmp/i1.png')
    # 기기마다 창 열기
    ERR.clear()
    print(p.evaluate("""async()=>{const v=vv,o={};v.goTab('room','');for(const d of v.devs){try{const fn=['openPop','pp','popup','ctlPop','detail'].find(n=>typeof v[n]=='function');(v.act2||v.more).call(v,d.e);await new Promise(r=>setTimeout(r,120));o[d.e]=(v.S.querySelector('.pp')?.innerText||v.S.querySelector('.pp')?.textContent||'없음').replace(/\\s+/g,' ').slice(0,170);v.popEnd()}catch(x){o[d.e]='ERR '+x.message}}return JSON.stringify(o,null,1)}""")); print('ERR',ERR[:6])
    b.close()
