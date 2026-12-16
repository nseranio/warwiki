from skinlib import *
import random
W=470;DX,DY=62,-46;Y0=340;BT=150;GT=32
f=lambda n:f'{n:.1f}'
def sh(p,t=1): return (p[0]+DX*t,p[1]+DY*t)
def poly(p): return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in p)+'Z'
def line(p): return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in p)
def vessel(d,c,w=2.6):
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w+1.1}" stroke-linecap="round" opacity=".55"/><path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#fff" stroke-width="{w*.25}" opacity=".45" transform="translate(-.4 -.6)"/>'
RED,BLU='#B8343A','#4A6FA8'
TIPS={}
def bedblock(pid,R,sprouts=()):
    TIPS[pid]=[]
    """Vascularised bed: front section, top surface and right side."""
    low=wavy(0,Y0+BT,W,Y0+BT,4,40,ord(pid))
    front=f'M0,{Y0} H{W} V{Y0+BT} '+' '.join(f'L{x:.1f},{y:.1f}' for x,y in reversed(low))+'Z'
    s=f'<path d="M6,{Y0+BT+4} H{W+DX} l-10,14 H0Z" fill="#6B4034" opacity=".3" filter="url(#b9)"/>'
    side=poly([(W,Y0),sh((W,Y0)),sh((W,Y0+BT-6)),(W,Y0+BT)]); top=poly([(0,Y0),(W,Y0),sh((W,Y0)),sh((0,Y0))])
    s+=f'<path d="{side}" fill="#B86455"/><path d="{side}" fill="url(#sideg)"/><path d="{side}" fill="none" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>'
    s+=f'<path d="{top}" fill="url(#bedtop)" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>'
    s+=f'<clipPath id="bf{pid}"><path d="{front}"/></clipPath><g clip-path="url(#bf{pid})"><use href="#tbed" x="-20" y="{Y0-4}"/>'
    # deep plexus with arcades rising toward the surface
    a1=f'M-10,{Y0+112} C60,{Y0+98} 120,{Y0+124} 190,{Y0+108} S330,{Y0+96} {W+10},{Y0+112}'
    v1=f'M-10,{Y0+124} C70,{Y0+112} 130,{Y0+136} 200,{Y0+121} S340,{Y0+110} {W+10},{Y0+125}'
    s+=vessel(v1,BLU,4.2)+vessel(a1,RED,3.6)
    for k in range(7):
        x=34+k*66+R.uniform(-12,12); c=RED if k%2==0 else BLU; yb=Y0+(108 if c==RED else 121)
        def tree(x,y,ang,L,w,depth):
            """Branching vessel climbing toward the surface."""
            out='';ex=x+math.sin(ang)*L;ey=max(Y0+7,y-math.cos(ang)*L)
            if depth==0: ey=Y0+R.uniform(4,9); ex=x+math.sin(ang)*(y-ey)*.8; TIPS[pid].append((ex,ey,c))
            bend=R.uniform(-.5,.5)*L*.5
            out+=vessel(f'M{f(x)},{f(y)} Q{f((x+ex)/2+bend)},{f((y+ey)/2)} {f(ex)},{f(ey)}',c,w)
            if depth>0 and ey>Y0+12:
                for sg in (-1,1):
                    out+=tree(ex,ey,ang*.4+sg*R.uniform(.35,.8),L*R.uniform(.5,.7),max(.8,w*.62),depth-1)
            return out
        s+=tree(x,yb,R.uniform(-.25,.25),R.uniform(40,52),2.1,2)
    s+='</g>'
    s+=f'<path d="{front}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>'
    return s
def graft(pid,xa,xb,under,R,dusk=False,flat=False):
    """Free graft: epithelium over lamina propria, extruded back as a sheet."""
    n=120; xs=[xa+(xb-xa)*i/n for i in range(n+1)]
    def edge(x): # thickness tapers at the cut margins
        return GT
    bot=[(x,under(x)) for x in xs]; top=[(x,under(x)-edge(x)) for x in xs]
    s=''
    # top surface as strips so the light follows the slope
    for i in range(n):
        p,q=top[i],top[i+1]; sl=(q[1]-p[1])/(q[0]-p[0]); t=(p[0]-xa)/(xb-xa)
        L=max(0,min(1,.5-sl*.55)); r,g,b=[int(a+(c-a)*L) for a,c in zip((214,140,128),(250,214,202))]
        if dusk:
            k=math.exp(-((t-.5)/.26)**2)*.75; r,g,b=[int(v+(m-v)*k) for v,m in zip((r,g,b),(172,150,160))]
        s+=f'<path d="{poly([p,q,sh(q),sh(p)])}" fill="rgb({r},{g},{b})" stroke="rgb({r},{g},{b})" stroke-width=".8"/>'
    s+=f'<path d="{line([sh(p,.45) for p in top[8:-8]])}" fill="none" stroke="#fff" stroke-width="5" opacity=".42" filter="url(#b2)"/>'
    s+=f'<path d="{line([top[0]]+[sh(p) for p in top]+[top[-1]])}" fill="none" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>'
    end=poly([top[-1],sh(top[-1]),sh(bot[-1]),bot[-1]])
    s+=f'<path d="{end}" fill="#C98374" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/><path d="M{f(top[-1][0])},{f(top[-1][1]+8)}L{f(sh(top[-1])[0])},{f(sh(top[-1])[1]+8)}" stroke="#B06A5C" stroke-width=".9"/>'
    sec=poly(bot+top[::-1]); ep=[(x,y+min(8,(by-y)*.3)) for (x,y),(_,by) in zip(top,bot)]
    s+=f'<clipPath id="gs{pid}"><path d="{sec}"/></clipPath><g clip-path="url(#gs{pid})"><path d="{sec}" fill="url(#lp{pid})"/>'
    for k in range(60):
        x=R.uniform(xa+6,xb-20);t_=R.uniform(.35,.9);y=under(x)-edge(x)*(1-t_)
        s+=f'<path d="M{f(x)},{f(y)}q5,{f(R.uniform(-2,2))} {f(R.uniform(9,16))},{f(under(x+12)-under(x))}" fill="none" stroke="{R.choice(["#F3C4B8","#C67C6E"])}" stroke-width=".7" opacity=".7"/>'
    # epithelium with rete ridges
    rr=[(x,y+1.5*math.sin(x*.42)+.8*math.sin(x*.17)) for x,y in ep]
    s+=f'<path d="{poly(top+rr[::-1])}" fill="url(#epi{pid})"/><path d="{line(rr)}" fill="none" stroke="#B86F62" stroke-width=".9"/></g>'
    s+=f'<path d="{sec}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>'
    return s,top,bot
def loop(x,yt,depth,c='#1D4E86',w=10):
    """One quilting stitch in section: through the graft into the bed and back, tied on top."""
    d=f'M{x-w},{f(yt)} C{x-w},{f(yt+depth*.7)} {x-w+2},{f(yt+depth)} {x},{f(yt+depth)} S{x+w},{f(yt+depth*.7)} {x+w},{f(yt)}'
    k=f'M{x-w},{f(yt)} C{x-w},{f(yt-9)} {x+w},{f(yt-9)} {x+w},{f(yt)}'
    s=f'<path d="{d}" fill="none" stroke="#fff" stroke-width="3.8" opacity=".5"/><path d="{d}" fill="none" stroke="{c}" stroke-width="1.9" stroke-linecap="round"/>'
    s+=f'<path d="{k}" fill="none" stroke="{INK}" stroke-width="3.4" opacity=".3" transform="translate(.6 1.4)"/><path d="{k}" fill="none" stroke="{c}" stroke-width="2.2"/>'
    return s+knot(x,yt-7,c)
def knot(x,y,c='#1D4E86',k=1):
    return f'<path d="M{f(x)},{f(y)}l{f(-6*k)},{f(-7*k)}M{f(x)},{f(y)}l{f(7*k)},{f(-5*k)}" stroke="{c}" stroke-width="{1.5*k}" stroke-linecap="round"/><circle cx="{f(x)}" cy="{f(y)}" r="{3*k}" fill="{c}" stroke="{INK}" stroke-width=".6"/>'
def surf_stitch(x,y,c='#1D4E86',k=.9):
    """A stitch seen on the graft surface, with the dimple it makes."""
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="17" ry="6.5" fill="#9B5548" opacity=".3" filter="url(#b2)"/><path d="M{f(x-9)},{f(y+1)} L{f(x+9)},{f(y-1)}" stroke="{c}" stroke-width="2" stroke-linecap="round"/>'+knot(x+1,y-.5,c,k)
# ---------- panel A: fluid under the graft
R=random.Random(7)
uA=lambda x: Y0-(48*math.sin(math.pi*(x-96)/282)**1.25 if 96<x<378 else 0)
A=bedblock('a',R)
g,top,bot=graft('a',38,432,uA,R,dusk=True)
lens=poly([(x,y) for x,y in bot if 96<=x<=378]+[(378,Y0),(96,Y0)])
A+=f'<clipPath id="hm"><path d="{lens}"/></clipPath><g clip-path="url(#hm)"><use href="#tblood" x="80" y="{Y0-56}"/><path d="M110,{Y0-6} C180,{Y0-52} 300,{Y0-52} 366,{Y0-6}" fill="none" stroke="#F3B3A8" stroke-width="3" opacity=".5" filter="url(#b2)" transform="translate(0 8)"/><rect x="90" y="{Y0-9}" width="300" height="10" fill="#3D070B" opacity=".4" filter="url(#b2)"/></g><path d="{lens}" fill="none" stroke="{INK}" stroke-width="1.2"/>'
A+=g
for t in (.2,.5,.8): # the graft is fixed at its margins only
    for x in (50,420): px,py=sh((x,Y0-GT*.55),t); A+=surf_stitch(px,py)
A+=loop(50,Y0-GT+3,GT+14)+loop(420,Y0-GT+3,GT+14)
# ---------- panel B: quilted
R=random.Random(11)
B=bedblock('b',R)
g,topB,botB=graft('b',38,432,lambda x:Y0,R)
B+=g
for ex,ey,c in TIPS['b']: # vessels of the bed grow on into the graft
    if 50<ex<420 and c==RED:
        h=R.uniform(15,23); m=R.uniform(-5,5)
        B+=vessel(f'M{f(ex)},{f(ey+1)} C{f(ex+m)},{f(ey-6)} {f(ex-m)},{f(Y0-h+6)} {f(ex+m*.5)},{f(Y0-h)}',RED,1.2)+vessel(f'M{f(ex)},{f(Y0-h*.45)} q{f(-5+m*.3)},-4 -7,-9',RED,.85)+vessel(f'M{f(ex+m*.3)},{f(Y0-h*.55)} q5,-3 8,-7',RED,.85)
xsB=[66+k*62 for k in range(6)]
for t,off in ((.82,31),(.5,0),(.2,31)):
    for x in xsB:
        if x+off>410: continue
        px,py=sh((x+off,Y0-GT),t); B+=surf_stitch(px,py)
for x in xsB: B+=loop(x,Y0-GT+2,GT+R.uniform(15,22),w=R.uniform(8.5,10.5))
body=''
XA,XB=56,650
body+=T(XA,132,'Graft fixed at its edges only',19,650)+T(XB,132,'Graft quilted to the bed',19,650)
body+=f'<g transform="translate({XA} 0)">{A}</g><g transform="translate({XB} 0)">{B}</g>'
body+=lab(XA+150,196,XA+222,Y0-GT-56,['Graft'],a='end')
body+=lab(XA+402,196,XA+332,Y0-27,['Hematoma or seroma'],a='start') if 0 else ''
body+=lab(XA+86,552,XA+200,Y0-18,['Hematoma or seroma'],a='start')
body+=lab(XA+330,552,XA+312,Y0+74,['Vascularized bed'],a='start')
body+=lab(XB+118,196,XB+181,Y0-GT-34,['Quilting sutures'],a='end',blue=True)
body+=lab(XB+372,196,XB+330,Y0-GT-16,['Graft'],a='start')
body+=lab(XB+60,552,XB+[e for e,_,c in TIPS['b'] if c==RED and 120<e<230][0]+1,Y0-10,['Plasma and new vessels','reach the graft'],a='start')
body+=lab(XB+330,552,XB+312,Y0+74,['Vascularized bed'],a='start')
body+=f'<path d="M40,612H1160" stroke="{RULE}"/>'
body+=T(XA,646,'Fluid or shear separates the graft from the bed.',16.5,600)+T(XA,669,'Separation threatens graft take.',16.5,400,SUB)
body+=T(XB,646,'Sutures hold the graft against the bed and limit dead space.',16.5,600)+T(XB,669,'Close contact supports graft take.',16.5,400,SUB)
defs=f'''<image id="tbed" width="560" height="190" preserveAspectRatio="none" href="{b64('bed.webp')}"/><image id="tblood" width="360" height="70" preserveAspectRatio="none" href="{b64('blood.webp')}"/>
<filter id="b2" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2"/></filter><filter id="b9" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>
<linearGradient id="bedtop" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#E9A99A"/><stop offset="1" stop-color="#D28776"/></linearGradient>
<linearGradient id="sideg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E09C8C" stop-opacity=".7"/><stop offset="1" stop-color="#8A3F33" stop-opacity=".45"/></linearGradient>
<linearGradient id="lpa" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#EDB9AC"/><stop offset=".5" stop-color="#C9AEB3"/><stop offset="1" stop-color="#EDB9AC"/></linearGradient>
<linearGradient id="epia" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#F8DACF"/><stop offset=".5" stop-color="#DDCDD2"/><stop offset="1" stop-color="#F8DACF"/></linearGradient>
<linearGradient id="lpb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F1BFB2"/><stop offset="1" stop-color="#E5A697"/></linearGradient>
<linearGradient id="epib" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE2D8"/><stop offset="1" stop-color="#F5CFC3"/></linearGradient>'''
write('quilting-stitch',page(700,'Quilting stitch: graft contact with the bed','A free graft has no blood supply at first. It needs contact with a suitable bed during imbibition, inosculation and neovascularization.',body,defs))
