"""같은 이름표(customProgramCacheKey)를 단 재질은 셰이더가 정말 같은지. 다르면 먼저 만든 것을 서로 돌려 써서, 만든 순서에 따라 색과 비침이 달라짐(TV 화면이 1.6.3에서는 새까맸음).
그림 시험은 순서가 같으면 틀린 그림도 늘 같게 나와 못 잡으므로, 재질을 모두 꺼내 직접 견줌. 가구 목록 전체와 시험용 집 네 개"""
from et import *
import dom
bad=[]
def ok(n,c,x=''): print('통과' if c else '실패',n,'' if c else str(x)[:900]); c or bad.append(n)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CHK=r"""()=>{const M=new Map(),seen=new Set,src='#include <common>\n#include <begin_vertex>\n#include <project_vertex>\n#include <map_fragment>\n#include <normal_fragment_maps>\n#include <opaque_fragment>\n#include <roughnessmap_fragment>\n#include <metalnessmap_fragment>\n#include <color_fragment>\n#include <emissivemap_fragment>\n#include <dithering_fragment>\n#include <tonemapping_fragment>\n#include <alphatest_fragment>\n#include <lights_fragment_begin>\n#include <uv_vertex>\n#include <uv_pars_vertex>\n#include <clipping_planes_fragment>\nvoid main() {}',bad=[];let n=0;
 const one=(m)=>{if(!m||seen.has(m))return;seen.add(m);if(m.isShaderMaterial||m.isRawShaderMaterial)return;n++;const s={uniforms:{},vertexShader:src,fragmentShader:src};try{m.onBeforeCompile?.(s,card.v.R)}catch(e){bad.push('오류 '+e.message);return}const k=m.type+'|'+m.customProgramCacheKey(),h=s.vertexShader+'\0'+s.fragmentShader,q=M.get(k);if(!q)M.set(k,{h,c:m.color?.getHexString()});else if(q.h!==h)bad.push([k,q.c,m.color?.getHexString(),m.roughness].join(' '))};
 card.v.sc.traverse(o=>[o.material].flat().forEach(one));for(const m of Object.values(card.v.mc||{}))one(m);return [n,M.size,[...new Set(bad)]]}"""
with sync_playwright() as pw:
    b,p=page(pw,900,700,draw=False); p.set_default_timeout(120000); tot=0; keys=0; B=[]
    def see(n):
        global tot,keys; r=p.evaluate(CHK); tot+=r[0]; keys=max(keys,r[1]); B.extend(f'{n}: {x}' for x in r[2])
    for n,c in dom.homes().items():
        c['weather']='weather.home'; S=p.evaluate(dom.ST,c); p.evaluate(dom.CARD,[c,S]); p.wait_for_function('card.v?.up'); see(n)
    s=open(K+'home-dashboard-3d-assets.js').read(); IT=[json.loads(l.rstrip(',')) for l in s[s.index('ITEMS = [')+9:s.index('\n];')].strip().split('\n')]
    for g in range(0,len(IT),60):
        fu=[{**d,'k':k.split('#')[0],'x':(i%10)*3+1.5,'z':(i//10)*3+1.5} for i,(gr,k,n,d,bb,*_) in enumerate(IT[g:g+60])]
        C={'type':'custom:home-dashboard-3d','rooms':[{'id':'a','name':'a','rects':[[0,0,30,18]]}],'devices':[],'furniture':fu}
        p.evaluate("(c)=>{document.body.innerHTML='';const v=document.createElement('home-dashboard-3d');v.style.cssText='display:block;width:900px;height:700px';v.setConfig(c);v.hass=H;document.body.append(v);window.card=v}",C); p.wait_for_function('card.v?.up'); see(f'가구 {g}~')
    ok('재질을 충분히 봄',tot>800 and keys>3,[tot,keys]); ok(f'이름표가 같은 재질은 셰이더도 같음 (재질 {tot}개, 이름표 {keys}가지)',not B,B[:8]); b.close()
ok('화면 오류 없음',not [e for e in ERR if 'PAGE' in e],ERR[:3]); print('실패',bad); sys.exit(bool(bad))
