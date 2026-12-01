import math
def f(v): return ("%.1f"%v).rstrip('0').rstrip('.')
def R(x,y,w,h,r=0): return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"'+(f' rx="{f(r)}"' if r else '')+'/>'
def C(cx,cy,r): return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}"/>'
def E(cx,cy,rx,ry): return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}"/>'
def P(d): return f'<path d="{d}"/>'
def L(*pts):
    return P('M'+'L'.join(f(a)+' '+f(b) for a,b in pts))
def Z(*pts):
    return P('M'+'L'.join(f(a)+' '+f(b) for a,b in pts)+'Z')
def T(*items): return '<g stroke-width="1.2">'+''.join(items)+'</g>'
def D(*items): return '<g stroke-width="1.2" stroke-dasharray="2.5 3.5">'+''.join(items)+'</g>'
def star(cx,cy,R_,r,n=5,rot=-90):
    pts=[]
    for i in range(n*2):
        a=math.radians(rot+i*180/n); rr=R_ if i%2==0 else r
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    return Z(*pts)
def poly(cx,cy,r,n,rot=-90):
    return Z(*[(cx+r*math.cos(math.radians(rot+i*360/n)),cy+r*math.sin(math.radians(rot+i*360/n))) for i in range(n)])
def rays(cx,cy,r1,r2,n=8,rot=-90):
    out=[]
    for i in range(n):
        a=math.radians(rot+i*360/n)
        out.append(f'M{f(cx+r1*math.cos(a))} {f(cy+r1*math.sin(a))}L{f(cx+r2*math.cos(a))} {f(cy+r2*math.sin(a))}')
    return P(''.join(out))
def gear(cx,cy,ro,ri,n=8,hole=0):
    pts=[]
    for i in range(n):
        a0=math.radians(-90+i*360/n); step=2*math.pi/n
        for k,(da,rr) in enumerate([(-0.28,ri),(-0.18,ro),(0.18,ro),(0.28,ri)]):
            a=a0+da*step*1.6
            pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    s=Z(*pts)
    if hole: s+=C(cx,cy,hole)
    return s
def heart(cx,cy,s=1.0):
    return P(f'M{f(cx)} {f(cy+22*s)}C{f(cx-28*s)} {f(cy+2*s)} {f(cx-34*s)} {f(cy-12*s)} {f(cx-28*s)} {f(cy-22*s)}C{f(cx-22*s)} {f(cy-32*s)} {f(cx-6*s)} {f(cy-32*s)} {f(cx)} {f(cy-20*s)}C{f(cx+6*s)} {f(cy-32*s)} {f(cx+22*s)} {f(cy-32*s)} {f(cx+28*s)} {f(cy-22*s)}C{f(cx+34*s)} {f(cy-12*s)} {f(cx+28*s)} {f(cy+2*s)} {f(cx)} {f(cy+22*s)}Z')
def led(cx,cy,r=4):  # кружок с лучиками
    return C(cx,cy,r)+rays(cx,cy,r+3,r+7,8)
def usb(x,y):  # штекер, горизонтально
    return R(x,y,12,8,1.5)+L((x+12,y+3),(x+16,y+3))+L((x+12,y+5),(x+16,y+5))
def pins(x,y,n,vertical=False,gap=5,ln=4):
    o=''
    for i in range(n):
        if vertical: o+=f'M{f(x)} {f(y+i*gap)}h{f(ln)}'
        else: o+=f'M{f(x+i*gap)} {f(y)}v{f(ln)}'
    return P(o)
def svg(body):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" fill="none" stroke="#1f1c17" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'+body+'</svg>'
