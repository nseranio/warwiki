import sys,pathlib
H=pathlib.Path(__file__).parent; sys.path.insert(0,str(H.parent))
from wstyle import *
GRID='#E9E3DF';AX='#3B2F2E';RED='#B5352D';GREY='#6F6763'
f=lambda n:f'{n:.1f}'
class Plot:
    def __init__(s,x0,y0,x1,y1,xmax,ymax,xmin=0,ymin=0): s.x0,s.y0,s.x1,s.y1,s.xmax,s.ymax,s.xmin,s.ymin=x0,y0,x1,y1,xmax,ymax,xmin,ymin
    def X(s,v): return s.x0+(v-s.xmin)/(s.xmax-s.xmin)*(s.x1-s.x0)
    def Y(s,v): return s.y1-(v-s.ymin)/(s.ymax-s.ymin)*(s.y1-s.y0)
    def frame(s,xt,yt,xl=None,yl=None,xlabels=True,bg='#FFFFFF'):
        o=f'<rect x="{s.x0}" y="{s.y0}" width="{s.x1-s.x0}" height="{s.y1-s.y0}" fill="{bg}"/>'
        for v in yt: o+=f'<path d="M{s.x0},{f(s.Y(v))}H{s.x1}" stroke="{GRID}" stroke-width="1"/>'+T(s.x0-12,f(s.Y(v)+5),str(v),15,400,SUB,'end')
        for v in xt:
            o+=f'<path d="M{f(s.X(v))},{s.y1}v7" stroke="{AX}" stroke-width="1.2"/>'
            if xlabels: o+=T(f(s.X(v)),s.y1+26,str(v),15,400,SUB,'middle')
        if xl: o+=T((s.x0+s.x1)/2,s.y1+56,xl,16.5,600,TEXT,'middle')
        if yl: o+=f'<text transform="translate({s.x0-58} {(s.y0+s.y1)/2}) rotate(-90)" text-anchor="middle" font-size="16.5" font-weight="600" fill="{TEXT}" {F}>{yl}</text>'
        return o
    def axes(s): return f'<path d="M{s.x0},{s.y0}V{s.y1}H{s.x1}" fill="none" stroke="{AX}" stroke-width="1.6"/>'
    def curve(s,fn,a,b,step,col,w=3.2,fill=None):
        p=[];v=a
        while v<=b+1e-9: p.append((s.X(v),s.Y(fn(v))));v+=step
        d='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in p); o=''
        if fill: o+=f'<path d="{d} L{p[-1][0]:.1f},{s.Y(s.ymin):.1f} L{p[0][0]:.1f},{s.Y(s.ymin):.1f}Z" fill="{fill}"/>'
        return o+f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def halo(x,y,s,size=16,w=400,c=TEXT,a='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{a}" stroke="#fff" stroke-width="4.5" stroke-linejoin="round" paint-order="stroke" {F}>{s}</text>'
def dot(x,y,c,r=6.5): return f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{c}" stroke="#fff" stroke-width="2"/>'
def write(name,svg):
    p=H/f'{name}.svg'; p.write_text(svg); print(name,p.stat().st_size//1024,'KB')
