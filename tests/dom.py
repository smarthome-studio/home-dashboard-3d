"""편집 화면의 도면 그림과 옆 칸, 옮기기·하나 더·크기 바꾸기·놓기의 결과, 자동으로 만든 집도 함께 기록.
집 네 개로 모든 탭, 방, 팝업, 되돌려보기, 대기 화면의 HTML을 기록. 기준(golden/dom.json.gz)과 다르면 실패.
일부러 바꿨을 때: SAVE=1 python3 dom.py"""
from et import *
import gzip, yaml,hashlib
GOLD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'golden','dom.json.gz')
def homes():
    L={n:json.load(open(f'fixtures/{n}.json')) for n in ('auto','made','cfg')}; L['example']=yaml.safe_load(open(ROOT+'example.yaml'))
    L['auto']['info']={**(L['auto'].get('info') or {}),'tab':['wx','ppl','u1','bat','idle'],'wx':{'pm10':'sensor.pm10','pm25':'sensor.pm25','feel':'sensor.feel'},'people':[{'e':'person.me','n':'나 <1>'}],'bat':{'hide':['sensor.b2']},'sys':[{'id':'u1','t':'전기 & "가스"','i':'mdi:flash','r':[{'e':'sensor.power','n':'지금 전력'},{'e':'sensor.none','n':'없는 센서'}]}]}
    return L
ST="""(c)=>{const A={light:['on',{supported_color_modes:['color_temp','xy'],color_mode:'color_temp',brightness:128,color_temp_kelvin:3000,min_color_temp_kelvin:2200,max_color_temp_kelvin:6500}],climate:['heat',{hvac_modes:['off','heat'],hvac_action:'heating',current_temperature:21.5,temperature:23,min_temp:5,max_temp:35,supported_features:1}],fan:['on',{percentage:66,percentage_step:33.33,supported_features:57,preset_modes:['auto','sleep'],oscillating:false}],cover:['open',{current_position:60,supported_features:15,device_class:'curtain'}],switch:['on',{}],media_player:['playing',{volume_level:.4,supported_features:152461,media_title:'곡 <b>1</b>',source_list:['HDMI1'],source:'HDMI1'}],vacuum:['docked',{fan_speed_list:['quiet','max'],fan_speed:'quiet',battery_level:80,supported_features:15996}],humidifier:['on',{humidity:50,min_humidity:30,max_humidity:70,available_modes:['auto','low'],mode:'auto',supported_features:1}],lock:['locked',{supported_features:0}],camera:['idle',{}],binary_sensor:['on',{device_class:'door'}],weather:['sunny',{temperature:3,humidity:40,wind_speed:2,wind_speed_unit:'m/s',supported_features:1}],sensor:['41',{unit_of_measurement:'%',device_class:'humidity',state_class:'measurement'}],person:['home',{}]};
 const S={},t='2026-12-28T10:00:00Z',add=(e,n)=>{const q=A[e.split('.')[0]];if(q&&!S[e])S[e]={entity_id:e,state:q[0],attributes:{friendly_name:n||('HA '+e.split('.')[1].replace(/_/g,' ')),...q[1]},last_changed:t,last_updated:t}};
 JSON.stringify(c,(k,v)=>{if(typeof v==='string'&&/^[a-z_]+\\.[a-z0-9_]+$/.test(v)&&!/^sensor\\.none$/.test(v))add(v);return v});for(let i=1;i<4;i++){add('sensor.b'+i,'문 센서 '+i+' 배터리');S['sensor.b'+i].state=String(i*7);S['sensor.b'+i].attributes.device_class='battery'}
 S['sun.sun']={entity_id:'sun.sun',state:'below_horizon',attributes:{next_rising:'2026-12-29T22:45:00Z',next_setting:'2026-12-29T08:20:00Z',elevation:20,azimuth:200},last_changed:t,last_updated:t};return S}"""
CARD="async([c,S])=>{document.body.innerHTML='';window.HH={...H,states:S};HH.callWS=async(q)=>q.type==='call_service'?{response:{[q.target.entity_id]:{forecast:[0,1,2].map(i=>({datetime:`2026-12-${29+i}T03:00:00Z`,condition:['sunny','rainy','snowy'][i],temperature:5-i,templow:-3-i,precipitation_probability:i*30}))}}}:q.type.startsWith('recorder')?Object.fromEntries(q.statistic_ids.map(e=>[e,Array.from({length:40},(_,i)=>({start:Date.parse('2026-12-28T12:00:00Z')+i*36e5/2,mean:20+i%7}))])):{};const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:1280px;height:860px';v.setConfig(c);v.hass=HH;document.body.append(v);window.card=v}"
STY="""()=>[...new Set([...card.v.shadowRoot.querySelectorAll('.st,.st>*,.pn *')].filter(e=>!e.closest('svg')).map(e=>{const s=getComputedStyle(e);return [e.tagName,e.className,s.display,s.position,s.flexDirection,s.fontSize,s.gridTemplateColumns.split(' ').length].join('|')}))].sort()"""
DUMP="""()=>{const W=(n)=>{if(n.nodeType===3)return n.data;if(n.nodeType!==1||/^(STYLE|CANVAS)$/.test(n.tagName)||n.classList.contains('ld'))return '';const a=[...n.attributes].filter(q=>q.name!=='id').map(q=>q.name==='style'?'':` ${q.name}=${JSON.stringify(q.value)}`).sort().join(''),s=n.getAttribute('style')||'',q=s.split(';').map(x=>x.trim()).filter(x=>x&&!/^(transform|width|height|left|right|top|opacity|translate|--ml|--mr|--h|z-index|display)\\b/.test(x)).join(';'),st=q?` style=${JSON.stringify(q)}`:'';return `<${n.tagName.toLowerCase()}${a}${st}>${n.tagName==='HA-ICON'?'':[...n.childNodes].map(W).join('')}</>`};return [...card.v.shadowRoot.childNodes].map(W).join('')}"""
OPS="""()=>{ed.off3();clearTimeout(ed.p3);ed.prev=()=>{};const O=JSON.stringify(ed.d),R={},J=(v)=>JSON.stringify(v),dif=(a,b,p='')=>{if(J(a)===J(b))return [];if(a&&b&&typeof a==='object'&&typeof b==='object'&&!(Array.isArray(a)&&a.every(x=>typeof x!=='object')))return [...new Set([...Object.keys(a),...Object.keys(b)])].flatMap(k=>dif(a[k],b[k],p+'/'+k));return [p+' '+J(a)+' → '+J(b)]};
 const go=(k,f)=>{ed.d=JSON.parse(O);ed.und=[];ed.red=[];ed.tool=null;ed.sel=null;ed.say='';ed.sync();const B=structuredClone(ed.d);try{f()}catch(e){R[k]='오류 '+e.message;return}R[k]=dif(B,ed.d).join('\\n')+'\\n말 '+ed.say+'\\n고른 것 '+J(ed.sel)};
 const D=JSON.parse(O),L=[...D.rooms.map((r,i)=>({t:'room',i,n:0})),...D.windows.map((w,i)=>({t:'win',i})),...D.furniture.map((f,i)=>({t:f.o?'door':'fur',i})),...D.plan.pass.map((w,i)=>({t:'pass',i})),...D.devices.map((v,i)=>({t:'dev',i,n:0}))].filter((s,k,A)=>s.t==='room'||s.t==='win'||s.t==='door'||s.t==='pass'||A.filter(q=>q.t===s.t).indexOf(s)%4===0);
 for(const s of L){const n=s.t+s.i,sel={...s};for(const [dx,dz] of [[.6,.35],[-.5,-.4]])go(`옮기기 ${n} ${dx}`,()=>{ed.sel=sel;ed.shift(sel,dx,dz,ed.d);ed.sync()});go(`하나 더 ${n}`,()=>{ed.sel=sel;ed.dup()});go(`지우기 ${n}`,()=>{ed.sel=sel;ed.del()});
  if(s.t==='room')for(const h of ['l','r','t','b','br','tl'])go(`크기 ${n} ${h}`,()=>{ed.sel=sel;ed.resize(sel,h,[0,0],.45,.3);ed.sync()})}
 const Q=D.rooms.slice(0,4).map(r=>r.rects[0]);for(const o of ['door','win','big','pass'])Q.forEach((q,i)=>{for(const [x,z] of [[q[0]+1.2,q[1]+.1],[q[2]-.1,(q[1]+q[3])/2]])go(`놓기 ${o} ${i} ${x<q[2]-.5?'위':'옆'}`,()=>{ed.tab='open';ed.tool={k:'open',o};ed.put([x,z])})});
 for(const f of ['sofa','bed','tvw','plant','rug'])Q.forEach((q,i)=>go(`놓기 가구 ${f} ${i}`,()=>{ed.tab='fur';ed.tool={k:'fur',f};ed.put([q[0]+.5,q[1]+.7])}));
 for(const e of ['light.living','fan.x','camera.x'])go(`놓기 기기 ${e}`,()=>{ed.tab='dev';ed.tool={k:'dev',e};ed.put([Q[0][0]+1,Q[0][1]+1])});go('놓기 바깥',()=>{ed.tab='dev';ed.tool={k:'dev',e:'light.living'};ed.put([-50,-50])});ed.d=JSON.parse(O);ed.all();return R}"""
AUTO="""()=>{const R={},N=['거실','주방','안방','침실 1','침실 2','욕실 1','욕실 2','현관','베란다','서재','드레스룸','다용도실'],S={},E={},A={};N.forEach((n,i)=>{A['a'+i]={name:n,area_id:'a'+i};for(const [d,a] of [['light',{}],['climate',{current_temperature:20}],...(i===0?[['media_player',{device_class:'tv'}],['cover',{}],['vacuum',{}]]:[])]){const e=d+'.q'+i;S[e]={entity_id:e,state:'off',attributes:{friendly_name:n+' '+d,...a}};E[e]={entity_id:e,area_id:'a'+i}}});
 ed.dg&&ed.shut();ed.setConfig({type:'custom:home-dashboard-3d',rooms:[],devices:[]});ed.hass={...H,states:S,entities:E,areas:A,devices:{}};const J=(o)=>o.rooms.concat(o.walls,o.windows,o.furniture,o.devices).map(x=>JSON.stringify(x)).join('\\n')+JSON.stringify(o.plan)+JSON.stringify(o.info||0);
 for(const T of ed.TPLS())for(const f of [0,1]){const t=f?ed.flipTT(T):T,L=ed.arList();L.forEach((x,i)=>{x.to=i%t.r.length});try{R[`자동 ${T.id}${f?' 뒤집음':''}`]=J(ed.arMake(L,t)||{})}catch(e){R[`자동 ${T.id}${f}`]='오류 '+e.message}}
 for(const n of [[0],[0,1,2],[0,1,2,5,7,8],[0,1,2,3,4,5,6,7,8,9,10,11],[1,2,7],[2,3,4,5,8]]){const L=ed.arList().filter(x=>n.includes(N.indexOf(x.name)));try{R['이름만 '+n.join()]=J(ed.arMake(L)||{})}catch(e){R['이름만 '+n.join()]='오류 '+e.message}}return R}"""
def norm(s): return re.sub(r'\bhg\b|\bpf\b| {2,}|(?<=class="na gl [lr]) show|(?<=CANVAS\|px) in(?=\|)','',s) # CANVAS|px의 in은 멈춘 화면을 보관했다는 표시라 그린 때에 따라 바뀜
def run():
    out={}
    with sync_playwright() as pw:
        b,p=page(pw,1300,900,draw=False); p.set_default_timeout(90000); fixed_time(p,'2026-12-29T03:00:00Z')
        for n,c in homes().items():
            c.setdefault('weather','weather.home'); S=p.evaluate(ST,c); p.evaluate(CARD,[c,S]); p.wait_for_function("card.v?.up"); settle(p,900)
            def snap(k):
                out[f'{n}/{k}']=norm(p.evaluate(DUMP))
                if k.startswith('탭 ') : out[f'{n}/{k} 배치']=norm('\n'.join(p.evaluate(STY)))
            N=p.evaluate("card.v.segB.map(b=>b.k)")
            for k in N:
                p.evaluate("(k)=>card.v.segB.find(b=>b.k===k).click()",k); settle(p,500); snap('탭 '+k)
                for q in p.evaluate("()=>(card.v.sgB||[]).map(b=>b.k)"): p.evaluate("(q)=>card.v.sgB.find(b=>b.k===q)?.click()",q); settle(p,350); snap(f'탭 {k} {q}')
            p.evaluate("card.v.segB[0].click()"); settle(p,300)
            for r in c['rooms']: p.evaluate("(r)=>card.v.pick(r)",r['id']); settle(p,250); snap('방 '+str(r['id']))
            p.evaluate("card.v.pick(null)")
            for e in p.evaluate("card.v.devs.map(d=>d.e)"): p.evaluate("(e)=>card.v.more(e)",e); settle(p,160); out[f'{n}/팝업 {e}']=norm(p.evaluate("()=>{const r=card.v.pop?.el;return r?(%s)():'없음'}"%DUMP.replace('[...card.v.shadowRoot.childNodes].map(W)','[card.v.pop.el].map(W)'))); p.evaluate("card.v.popEnd()")
            if n=='auto':
                p.evaluate("card.v.ckStart()"); settle(p,300); snap('하나씩 확인'); p.evaluate("card.v.pick(null)"); p.evaluate("card.v.rpOpen(0)"); settle(p,700); snap('되돌려보기'); p.evaluate("card.v.rpClose()"); p.evaluate("card.v.sleep()"); settle(p,400); snap('대기 화면')
        for n in ('made','auto'):
            b.close(); b,p=page(pw,1300,900,draw=False); p.set_default_timeout(60000); c=homes()[n]; p.evaluate("(c)=>{ed.setConfig(c);ed.sp3=false;return ed.open()}",c); p.wait_for_function("ed.sv&&ed.d"); settle(p,1500)
            for v in ('평면','입체','벽 정면'):
                p.evaluate("(v)=>[...ed.dg.querySelectorAll('button')].find(b=>b.textContent.trim()===v)?.click()",v); settle(p,200)
                for t in ('room','win','dev','fur'):
                    m=p.evaluate("(t)=>({room:ed.d.rooms,win:ed.d.windows,dev:ed.d.devices,fur:ed.d.furniture})[t].length",t)
                    for i in range(0,m,max(1,m//5)): p.evaluate("([t,i])=>{ed.tab=t;ed.sel=t==='room'?{t,i,n:0}:t==='dev'?{t,i,n:0}:{t,i};ed.all()}",[t,i]); settle(p,60); out[f'편집 {n}/{v} {t}{i}']=p.evaluate("()=>{const W=n=>n.nodeType===3?n.data:`<${n.nodeName} ${[...n.attributes||[]].map(a=>a.name+'='+a.value).sort().join(' ')}>${[...n.childNodes].map(W).join('')}</>`;return [...ed.dg.querySelectorAll('svg')].map(W).join('\\n')+'\\n옆 칸 '+[...ed.sd.querySelectorAll('*')].filter(e=>!e.closest('svg,select')&&e.offsetParent).map(e=>(/^(INPUT|TEXTAREA)$/.test(e.tagName)?'['+(e.type==='checkbox'?e.checked:e.value)+'|'+(e.min||'')+'~'+(e.max||'')+']':'')+[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.data).join('')).filter(Boolean).join('/')}")
            # 고치는 일마다 집의 어디가 어떻게 바뀌는지
            out.update({f'편집 {n}/{k}':v for k,v in p.evaluate(OPS).items()})
        out.update(p.evaluate(AUTO))
        bad=[e for e in ERR if not re.search('404|parallel_shader',e)]; b.close()
    return out,bad
if __name__=='__main__':
    out,bad=run(); f=os.environ.get('OUT') or GOLD
    if os.environ.get('SAVE') or os.environ.get('OUT'): os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(gzip.compress(json.dumps(out,ensure_ascii=False).encode(),mtime=0)) if f.endswith('.gz') else json.dump(out,open(f,'w'),ensure_ascii=False); print('기록',len(out),'장면',bad[:3]); sys.exit()
    G=json.loads(gzip.open(GOLD).read()); d=[k for k in {**G,**out} if G.get(k)!=out.get(k)]
    for k in d[:12]:
        a,c=G.get(k,''),out.get(k,''); i=next((i for i,(x,y) in enumerate(zip(a,c)) if x!=y),min(len(a),len(c))); print('실패 다름:',k,'\n   기준 …'+a[max(0,i-60):i+90],'\n   지금 …'+c[max(0,i-60):i+90])
    for e in bad[:5]: print('실패 화면 오류',e[:200])
    print(f'{len(out)}장면, 다른 것 {len(d)}'); sys.exit(bool(d or bad))
