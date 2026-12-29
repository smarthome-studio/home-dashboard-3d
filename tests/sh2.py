import re
from e18 import *
from PIL import Image
import io
G='../home-dashboard-3d/images/'
def sv(p,f,clip=None): Image.open(io.BytesIO(p.screenshot(**({'clip':clip} if clip else {})))).convert('RGB').save(G+f,quality=88)
et.HASS['states'].pop('light.living',None)
with sync_playwright() as pw:
    b,p=page(pw,1280,800); p.set_default_timeout(20000); p.evaluate("""()=>{document.body.innerHTML='';H.callWS=async(q)=>q.type=='lovelace/config'?{strategy:{type:'custom:home-dashboard-3d'}}:{value:[]};const v=document.createElement('home-dashboard-3d');v.setConfig({type:'custom:home-dashboard-3d',rooms:[],start:true});v.hass=H;document.body.append(v);window.cd=v}"""); p.wait_for_function("cd.bE&&cd.bE.shadowRoot.textContent.includes('자동으로')"); p.wait_for_timeout(300)
    sv(p,'guide/6-start.jpg',{'x':380,'y':0,'width':520,'height':400}); p.get_by_role('button',name='자동으로 만들기').click(); p.wait_for_timeout(200); sv(p,'guide/6-areas.jpg',{'x':380,'y':0,'width':520,'height':800}); b.close()
    b,p=page(pw,1280,800); p.set_default_timeout(20000); c=json.load(open('/tmp/auto.json')); p.evaluate("c=>ed.setConfig(c)",c); B(p,'집 고치기'); p.wait_for_function('ed.sd.textContent.length>5'); p.wait_for_timeout(900)
    T(p,'가구'); p.wait_for_timeout(600); sv(p,'editor.jpg'); T(p,'문·창문'); p.evaluate("ed.pick({t:'win',i:0,n:0})"); p.wait_for_timeout(300)
    p.get_by_role('button',name='입체',exact=True).click(); p.wait_for_timeout(400); sv(p,'height-3d.jpg'); p.get_by_role('button',name='벽 정면',exact=True).click(); p.wait_for_timeout(400); sv(p,'height-wall.jpg')
    p.get_by_role('button',name='평면',exact=True).click(); T(p,'색'); p.wait_for_function('ed.v3&&ed.v3.v&&ed.v3.v.up',timeout=120000); p.get_by_role('button',name='크림색').click(); p.wait_for_timeout(2500); sv(p,'theme.jpg')
    p.evaluate("()=>{ed.shut();document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:100vw;height:100vh';v.setConfig({...out.at(-1)??ed.c});v.hass=H;document.body.append(v);window.card=v}"); p.wait_for_function("card.v?.up",timeout=90000); p.wait_for_timeout(2500); sv(p,'auto.jpg'); b.close()
