"""계절과 이벤트의 3D 장식을 미리 줄여 src/season/props.bin.gz로. src/season/props.js의 모양을 바꿨을 때만 돌림.
   npm i --no-save meshoptimizer 뒤에 python3 tools/bake.py [허용 오차(m), 기본 0.002]. 끝나면 npm run build
   면을 줄이는 도구(meshoptimizer, MIT)는 여기서만 쓰고 카드에는 들어가지 않음"""
import subprocess,sys,base64,gzip,threading,http.server,tempfile,shutil,os
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; D=tempfile.mkdtemp()+'/'; shutil.copy(R+'dist/home3d-three.min.js',D)
subprocess.run([R+'node_modules/.bin/esbuild',R+'tools/bake.js','--bundle','--format=esm','--charset=utf8','--loader:.gz=binary','--loader:.webp=binary','--alias:three=./home3d-three.min.js','--external:./home3d-three.min.js','--outfile='+D+'b.js','--log-level=warning'],check=True,cwd=R); open(D+'i.html','w').write('<script type=module src=./b.js></script>')
L=[['buddha',[1],False,.6],['moktak',[1],False,.5],['pole',[0]],['pole',[1]],['hibiscus',[0]],['hibiscus',[1]],['lounge',[1]],['picnic',[1]],['pinwheels',[1]],['teddy',[1]],['carnations',[1,0],False,3],['carnations',[.8,1],False,3],['nuts',[1,0]],['nuts',[.82,1]],['persimmon',[0]],['persimmon',[1]],['jack',[1.12,1]],['jack',[.66,2,.32]],['jack',[.86,3]],['jack',[.7,2]],['wine',[1.5,0]],['wine',[1.4,1]],['trolley',[1,0]],['trolley',[.8,1]],['bunch',[.86,3]],['bunch',[.7,8]],['bunch',[.62,5]],['wreath',[True],False,3],['wreath',[False],False,3],['magpie',[1],True],['magpie',[2],True],['magpie',[3],True]]
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=D,**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); p=b.new_page(); p.set_default_timeout(0); p.on('pageerror',lambda e:print('오류',e)); p.goto('http://127.0.0.1:%d/i.html'%srv.server_port); p.wait_for_function('!!window.bake'); r=p.evaluate('([L,e])=>bake(L,e)',[L,float(sys.argv[1]) if len(sys.argv)>1 else .002]); b.close()
shutil.rmtree(D); x=base64.b64decode(r['b']); open(os.environ.get('OUT') or R+'src/season/props.bin.gz','wb').write(gzip.compress(x,9,mtime=0))
for s in r['S']: print('%-22s 조각 %3d→%2d  면 %6d→%5d'%tuple(s))
print('면 합계',sum(s[3] for s in r['S']),'→',sum(s[4] for s in r['S']),' 압축',os.path.getsize(os.environ.get('OUT') or R+'src/season/props.bin.gz')//1024,'KB')
