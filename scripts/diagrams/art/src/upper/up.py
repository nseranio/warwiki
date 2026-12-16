"""Helpers shared by the upper-tract figures."""
import sys,math;sys.path.insert(0,'..')
from wstyle import *
def bez(p0,p1,p2,p3,n=40):
    return [((1-t)**3*p0[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*p3[0],(1-t)**3*p0[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*p3[1]) for t in [i/n for i in range(n+1)]]
def pl(P,close=False): return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in P)+('Z' if close else '')
def along(P,t):
    L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+math.dist(a,b))
    s=max(0,min(1,t))*L[-1]
    for i in range(1,len(L)):
        if L[i]>=s:
            u=(s-L[i-1])/max(1e-9,L[i]-L[i-1]);a,b=P[i-1],P[i];return (a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])))
def length(P): return sum(math.dist(a,b) for a,b in zip(P,P[1:]))
def offset(P,d):
    out=[]
    for i,(x,y) in enumerate(P):
        a=P[max(0,i-1)];b=P[min(len(P)-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy) or 1;out.append((x-dy/L*d,y+dx/L*d))
    return out
PAL={'ureter':('#B97F47','#DEA56C','#F6D9AE'),'artery':('#9E3F3A','#C9605A','#EFA59B'),'vein':('#4F6C9C','#7896C4','#BCD0EC'),'sick':('#9C8E84','#C4B6AA','#E6DDD4'),
     'stent':('#3F78A4','#8FC0DE','#EAF5FB'),'bowel':('#BF7F72','#E3A99A','#F8D9CC'),'cath':('#8E9BA4','#DDE4E8','#FFFFFF')}
UDEFS='<filter id="tb" filterUnits="userSpaceOnUse" x="-50" y="-50" width="1300" height="1500"><feGaussianBlur stdDeviation="1.3"/></filter><filter id="tb2" filterUnits="userSpaceOnUse" x="-50" y="-50" width="1300" height="1500"><feGaussianBlur stdDeviation="2.6"/></filter>'
def fills(items,cap='round'):
    s='';f=lambda w:'tb2' if w>30 else 'tb'
    for d,w,k in items: s+=f'<path d="{d}" fill="none" stroke="{PAL[k][0]}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
    for d,w,k in items: s+=f'<path d="{d}" fill="none" stroke="{PAL[k][1]}" stroke-width="{w*.6:.1f}" stroke-linecap="{cap}" stroke-linejoin="round" transform="translate({-w*.1:.1f} {-w*.1:.1f})" filter="url(#{f(w)})"/>'
    for d,w,k in items: s+=f'<path d="{d}" fill="none" stroke="{PAL[k][2]}" stroke-width="{w*.17:.1f}" stroke-linecap="{cap}" stroke-linejoin="round" transform="translate({-w*.2:.1f} {-w*.2:.1f})" opacity=".8" filter="url(#{f(w)})"/>'
    return s
def tubes(items,cap='round',ink=INK,ow=2.6):
    """items: list of (d, width, palette key). Outlines first so branches merge."""
    s=''
    for d,w,k in items: s+=f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{w+ow}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
    return s+fills(items,cap)
def step(x,y,n,text,size=18): return T(x,y,f'{n}. {text}',size,650)
def arrow(x1,y1,x2,y2,c=SUB,w=2.2):
    a=math.atan2(y2-y1,x2-x1);h=10
    p=lambda da,l:(x2-l*math.cos(a+da),y2-l*math.sin(a+da))
    (ax,ay),(bx,by)=p(.42,h),p(-.42,h)
    return f'<path d="M{x1},{y1} L{x2-4*math.cos(a):.1f},{y2-4*math.sin(a):.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" fill="none"/><path d="M{x2},{y2} L{ax:.1f},{ay:.1f} L{bx:.1f},{by:.1f}Z" fill="{c}"/>'
def sutures(P,n,l=7,c='#1F5F9E',w=1.6,t0=.04,t1=.96):
    s=''
    for i in range(n):
        x,y,a=along(P,t0+(t1-t0)*i/max(1,n-1));r=math.radians(a+90);dx,dy=math.cos(r)*l/2,math.sin(r)*l/2
        s+=f'<path d="M{x-dx:.1f},{y-dy:.1f} L{x+dx:.1f},{y+dy:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
    return s
