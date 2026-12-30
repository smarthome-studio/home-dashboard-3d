"""직접 쓴 벽(실제 집)에서 창문 하나를 옮겨도 벽의 모양과 다른 문·창문은 그대로인지"""
from et import *
def union(L):
    xs=sorted({v for q in L for v in(q[0],q[2])});zs=sorted({v for q in L for v in(q[1],q[3])});s=0
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            x=(xs[i]+xs[i+1])/2;z=(zs[j]+zs[j+1])/2
            if any(q[0]<x<q[2] and q[1]<z<q[3] for q in L): s+=(xs[i+1]-xs[i])*(zs[j+1]-zs[j])
    return round(s,3)
bad=[]
def ok(n,c,x=''): print(('통과 ' if c else '실패 ')+n,'' if c else str(x)[:500]); c or bad.append(n)
with sync_playwright() as pw:
    b,p=page(pw,draw=False); p.set_default_timeout(8000); c=json.load(open(art('tp_a34.json'))); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); T(p,'문·창문'); w=c['windows'][4]; settle(p,200)
    U=union(c['walls']); p.evaluate("ed.pick({t:'win',i:4})"); drag(p,((w[0]+w[2])/2,(w[1]+w[3])/2),((w[0]+w[2])/2+.2,(w[1]+w[3])/2)); d=D(p); n=d['windows'][4]
    ok('창문이 벽을 따라 20cm 움직이고 크기와 높이는 그대로',abs(n[0]-w[0]-.2)<.05 and abs((n[2]-n[0])-(w[2]-w[0]))<.002 and n[1]==w[1] and n[3]==w[3] and n[4:]==w[4:],(w,n)); ok('벽을 겹치지 않게 다시 나눠도 넓이가 그대로',U>5 and abs(union(d['walls'])-U)<.01 and abs(sum((q[2]-q[0])*(q[3]-q[1]) for q in d['walls'])-U)<.01,(U,union(d['walls'])))
    H=lambda x: any(q[0]<x<q[2] and q[1]<(w[1]+w[3])/2<q[3] for q in d['walls']); ok('창문 자리는 뚫리고 떠난 자리는 메워짐',H(w[0]+.05) and not H(w[2]+.05),(w,n))
    L=[i for i,(x,y) in enumerate(zip(c['windows'],d['windows'])) if x!=y]; ok('다른 창문은 그대로',L==[4] and len(c['windows'])==len(d['windows']),L); L=[(x['k'],x.get('o'),y.get('o')) for x,y in zip(c['furniture'],d['furniture']) if x!=y]; ok('문과 가구도 그대로',not L and len(c['furniture'])==len(d['furniture']),L); ok('방과 기기도 그대로',c['rooms']==d['rooms'] and c['devices']==d['devices'])
    b.close()
E_=[e for e in ERR if 'parallel' not in e]; ok('콘솔 오류 없음',not E_,E_[:4])
print('실패',bad); sys.exit(bool(bad))
