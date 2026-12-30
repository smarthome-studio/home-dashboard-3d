"""AI로 고치기: 문서가 말하는 센서가 자료에 들어 있고, 답이 잘렸거나 일부만 오면 적용 전에 알리고, 없는 엔티티도 알림"""
from et import *
bad=[]
def ok(n,c,x=''):
    print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:400]); c or bad.append(n)
G="const m=await import('/hacsfiles/home-dashboard-3d/home-dashboard-3d-guide.js');"
B="rooms: [{id: a, name: 거실, rects: [[0,0,4,4]]}]\ntype: custom:home-dashboard-3d\n"
FULL={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'거실','rects':[[0,0,4,4]]},{'id':'b','name':'침실','rects':[[4,0,8,4]]}],'furniture':[{'k':'box','x':i,'z':1} for i in range(8)],'devices':[{'e':'light.living','n':'거실 메인등','r':'a','p':[1,1]}],'theme':{'preset':'gray'}}
with sync_playwright() as pw:
    b,p=page(pw,1300,900,draw=False)
    p.evaluate("""()=>{const S={...H.states},A=(e,s,k)=>S[e]={entity_id:e,state:s,attributes:{friendly_name:e+' 이름',device_class:k}};A('binary_sensor.front','off','door');A('binary_sensor.sofa','on','occupancy');A('binary_sensor.upd','off','update');A('sensor.co2','500','carbon_dioxide');A('sensor.pw','3','power');A('sensor.pm10','3','pm10');A('sensor.junk','x');ed.hass={...H,states:S}}""")
    t=p.evaluate("async()=>{%sreturn ed.pack(m).slice(m.GUIDE.length+m.EXAMPLE.length)}"%G)
    for e in ['binary_sensor.front','binary_sensor.sofa','sensor.co2','sensor.pw','sensor.pm10','light.living']: ok('자료에 있음 '+e,e+' |' in t)
    for e in ['binary_sensor.upd','sensor.junk']: ok('자료에 없음 '+e,e+' |' not in t)
    r=p.evaluate("async(y)=>{%sreturn ed.vet(m.parse(y))}"%G,B+"weather: weather.nope\nfurniture: [{k: tv, x: 1, z: 1, e: media_player.nope}]\ndevices: [{e: light.nope, n: 등, r: a, p: [1,1]}]\ninfo: {air: {a: {co2: sensor.nope}}, check: {off: [light.gone]}}")
    w=[x for x in r['wa'] if '없는 센서' in x]; ok('없는 엔티티를 알림',not r['er'] and len(w)==1 and '3개' in w[0] and 'light.gone' not in str(r['wa']) and any('light.nope' in x for x in r['wa']),r)
    # 화면에서 실제로 붙여 넣음
    msg=[]; ans=[False]; p.on('dialog',lambda d:(msg.append(d.message),d.accept() if ans[0] else d.dismiss()))
    def paste(y):
        msg.clear(); p.evaluate("(c)=>{out.length=0;ed.setConfig(c);ed.aO=true;ed.small()}",FULL); p.evaluate("(y)=>{const r=ed.shadowRoot;r.querySelector('.ai').open=true;r.querySelector('.ai textarea').value=y;[...r.querySelectorAll('.ai button')].find(b=>/붙여 넣은/.test(b.textContent)).click()}",y); p.wait_for_function("()=>{const t=ed.shadowRoot.querySelector('.ai [role=status]')?.textContent;return t&&!/준비/.test(t)}"); return p.evaluate("()=>[out.length,ed.c.furniture?.length||0,ed.shadowRoot.querySelector('.ai [role=status]').textContent]")
    r=paste('```yaml\n'+B+'```'); ok('일부만 온 답은 무엇이 줄었는지 알리고, 취소하면 그대로',len(msg)==1 and all(x in msg[0] for x in ['방 2개 → 1개','가구 8개 → 0개','기기 1개 → 0개','화면 색 없어짐']) and r[:2]==[0,8],(msg,r))
    n=json.loads(json.dumps(FULL)); n['furniture'][0]['c']='#ff0000'; ans[0]=True; r=paste('```json\n'+json.dumps(n,ensure_ascii=False)+'\n```'); ok('온전한 답에는 그 말이 없고 적용됨',len(msg)==1 and '줄어듭니다' not in msg[0] and r[0]>=1 and r[1]==8,(msg,r))
    r=paste(json.dumps(n,ensure_ascii=False)[:-60]); ok('중간에 끊긴 JSON은 적용하지 않음',r[0]==0 and '형식이 맞지' in r[2],r); b.close()
print('실패',bad); sys.exit(bool(bad))
