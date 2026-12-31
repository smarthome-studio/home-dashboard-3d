"""대시보드 추가 목록에서 만든 새 대시보드: 편집 화면이 바로 나오고, 예시 집으로 시작하면 일반 대시보드로 저장됨"""
from et import *
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,1200,800,draw=False); p.set_default_timeout(9000)
    p.evaluate("""async()=>{window.saved=[];history.replaceState(0,'','/my-3d/home');window.LV={strategy:{type:'custom:home-dashboard-3d'}};const h={...H,callWS:async q=>{if(q.type=='lovelace/config')return LV;if(q.type=='lovelace/config/save'){saved.push(q);return new Promise(()=>{})/* 저장이 끝나면 카드가 화면을 새로 고쳐 기록이 사라지므로 여기서 멈춤 */}return H.callWS(q)}};const S=customElements.get('ll-strategy-dashboard-home-dashboard-3d');const g=await S.generate({},h);window.g=g;window.MK=()=>{document.body.innerHTML='';const e=document.createElement('home-dashboard-3d');e.setConfig(g.views[0].cards[0]);e.hass=h;document.body.append(e);window.cd=e};MK()}""")
    settle(p,1500); p.screenshot(path=TMP+'st1.png'); g,cs=p.evaluate('[g,customStrategies]'); k=g['views'][0]['cards'][0]; ok('새 대시보드는 카드 한 장짜리 패널, 날씨는 HA에서 찾음',len(g['views'])==1 and g['views'][0]['type']=='panel' and len(g['views'][0]['cards'])==1 and k['type']=='custom:home-dashboard-3d' and k['rooms']==[] and k['start'] is True and k['weather']=='weather.home',g)
    ok('대시보드 추가 목록에 한 번만 이름과 설명이 나옴',len(cs)==1 and cs[0]['strategyType']=='dashboard' and cs[0]['type']=='home-dashboard-3d' and cs[0]['name'] and cs[0]['description'],cs); ok('열면 시작하는 화면이 바로 보이고 아무것도 저장하지 않음',p.get_by_role('button',name='자동으로 만들기').count()==1 and p.evaluate('saved.length')==0)
    # 그사이 다른 대시보드로 바뀌었으면 덮어쓰지 않음
    p.evaluate("LV={views:[{title:'다른 것',cards:[]}]}"); p.get_by_text('다른 방법으로 시작하기').click(); p.get_by_role('button',name='예시 집으로 시작하기').click(); settle(p,500); r=p.locator('p[role=alert]').first.text_content(); ok('이미 바뀐 대시보드는 덮어쓰지 않고 알려 줌',p.evaluate('saved.length')==0 and '저장하지 못했습니다' in r,r)
    p.evaluate("LV={strategy:{type:'custom:home-dashboard-3d'}};MK()"); p.get_by_text('다른 방법으로 시작하기').click(); p.get_by_role('button',name='예시 집으로 시작하기').click(); p.wait_for_function('saved.length',timeout=5000); q=p.evaluate("saved[0]"); n=p.evaluate("saved.length"); v=q['config']['views']; k=v[0]['cards'][0]
    ok('예시 집이 이 대시보드에 한 번 저장됨',n==1 and q['url_path']=='my-3d' and len(v)==1 and v[0]['type']=='panel' and len(v[0]['cards'])==1,(n,q['url_path'],len(v))); ok('저장한 카드에 예시 집의 방과 가구, 날씨가 들어 있음',k['type']=='custom:home-dashboard-3d' and len(k['rooms'])==5 and len(k['furniture'])>5 and k['weather']=='weather.home',{a:len(c) if hasattr(c,'__len__') else c for a,c in k.items()}); ok('시작 화면 표시와 자동 대시보드 표시는 남지 않음','start' not in k and 'strategy' not in q['config'],list(k)); b.close()
E_=[e for e in ERR if 'parallel' not in e]; ok('콘솔 오류 없음',not E_,E_[:4])
print('실패',bad); sys.exit(bool(bad))
