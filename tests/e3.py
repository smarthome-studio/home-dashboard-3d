from et import *
def union(L):
    xs=sorted({v for q in L for v in(q[0],q[2])});zs=sorted({v for q in L for v in(q[1],q[3])});s=0
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            x=(xs[i]+xs[i+1])/2;z=(zs[j]+zs[j+1])/2
            if any(q[0]<x<q[2] and q[1]<z<q[3] for q in L): s+=(xs[i+1]-xs[i])*(zs[j+1]-zs[j])
    return round(s,3)
with sync_playwright() as pw:
    b,p=page(pw); p.set_default_timeout(8000); c=json.load(open('/tmp/tp_a34.json')); p.evaluate("c=>{out.length=0;ed.setConfig(c)}",c); B(p,'집 고치기'); T(p,'문·창문'); w=c['windows'][4]; p.wait_for_timeout(200)
    print('원래 벽 합집합',union(c['walls'])); p.evaluate("ed.pick({t:'win',i:4})"); drag(p,((w[0]+w[2])/2,(w[1]+w[3])/2),((w[0]+w[2])/2+.2,(w[1]+w[3])/2)); d=D(p); print(w[:4],d['windows'][4][:4],'옮긴 뒤',union(d['walls']))
    for i,(x,y) in enumerate(zip(c['windows'],d['windows'])):
        if x!=y: print(' 창',i,x[:4],y[:4])
    for i,(x,y) in enumerate(zip(c['furniture'],d['furniture'])):
        if x!=y: print(' 문',i,x['k'],x.get('o'),y.get('o'))
    b.close()
print(ERR)
