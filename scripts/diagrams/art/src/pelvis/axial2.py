"""Axial section of the female pelvis, anterior at top, drawn by hand in the house style.
Pubic bodies and rami anteriorly, obturator membrane and ischium on each side with the obturator internus
lining them, levator ani as a sling from the sidewall behind the rectum, H-shaped vagina, urethra or bladder
base, rectum in the levator hiatus. Units are local; the slice spans about x -225..225, y -200..160."""
import math,random
INK='#3B2F2E'
def cub(p0,p1,p2,p3,n=36):
    return [tuple((1-t)**3*p0[j]+3*(1-t)**2*t*p1[j]+3*(1-t)*t*t*p2[j]+t**3*p3[j] for j in(0,1)) for t in[i/n for i in range(n+1)]]
def chain(segs,n=36):
    o=[]
    for s in segs: o+=cub(*s,n=n)[(1 if o else 0):]
    return o
D=lambda p:'M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in p)
Z=lambda p:D(p)+'Z'
def normals(p):
    o=[]
    for i in range(len(p)):
        a,b=p[max(0,i-1)],p[min(len(p)-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];m=math.hypot(dx,dy) or 1;o.append((-dy/m,dx/m))
    return o
def off(p,f):
    n=normals(p);N=len(p)-1
    return [(x+nx*f(i/N),y+ny*f(i/N)) for i,((x,y),(nx,ny)) in enumerate(zip(p,n))]
def ribbon(p,wf,fill,sw=1.1,stroke=INK):
    a=off(p,lambda t:wf(t)/2);b=off(p,lambda t:-wf(t)/2)
    return f'<path d="{D(a)}L{D(b[::-1])[1:]}Z" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
def strands(p,wf,n,cols,seed,lw=(.7,1.6),span=(.06,.2),op=(.4,.85)):
    r=random.Random(seed);o='';N=len(p)
    for _ in range(n):
        t0=r.uniform(0,1-span[0]);t1=min(1,t0+r.uniform(*span));i0=int(t0*(N-1));i1=max(i0+2,int(t1*(N-1)))
        k=r.uniform(-.4,.4);seg=p[i0:i1+1];q=off(seg,lambda t:k*wf(t0+(t1-t0)*t))
        o+=f'<path d="{D(q)}" fill="none" stroke="{r.choice(cols)}" stroke-width="{r.uniform(*lw):.1f}" stroke-linecap="round" opacity="{r.uniform(*op):.2f}"/>'
    return o
def mir(p): return [(-x,y) for x,y in p]
def lobules(inside,n,seed,size=(5,9),fill='#FCF0CA',edge='#E2C687'):
    r=random.Random(seed);o='';k=0;tries=0
    while k<n and tries<n*40:
        tries+=1;x,y=r.uniform(-225,225),r.uniform(-200,165)
        if not inside(x,y): continue
        a=r.uniform(*size);b=a*r.uniform(.6,.85);k+=1
        o+=f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a:.1f}" ry="{b:.1f}" transform="rotate({r.uniform(-50,50):.0f} {x:.1f} {y:.1f})" fill="{fill}" stroke="{edge}" stroke-width=".7"/>'
    return o
def speckle(shape_pts,n,seed,col='#D9C29A'):
    xs=[x for x,y in shape_pts];ys=[y for x,y in shape_pts];r=random.Random(seed);o=''
    def inside(x,y):
        c=False;j=len(shape_pts)-1
        for i in range(len(shape_pts)):
            xi,yi=shape_pts[i];xj,yj=shape_pts[j]
            if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/((yj-yi) or 1e-9)+xi: c=not c
            j=i
        return c
    k=0
    while k<n:
        x,y=r.uniform(min(xs),max(xs)),r.uniform(min(ys),max(ys))
        if inside(x,y):
            k+=1;o+=f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r.uniform(1.2,3):.1f}" ry="{r.uniform(.9,2):.1f}" fill="{col}" opacity=".75"/>'
    return o
# ---------- fixed sidewall anatomy (right side; mirrored for left) ----------
PUB=chain([((5,-182),(60,-186),(128,-170),(170,-128)),((170,-128),(184,-110),(190,-92),(186,-78)),((186,-78),(176,-74),(166,-76),(156,-82)),
           ((156,-82),(130,-108),(80,-128),(5,-130))])
ISC=chain([((176,40),(192,30),(210,42),(214,74)),((214,74),(218,110),(212,140),(200,152)),((200,152),(186,158),(174,148),(171,130)),((171,130),(167,100),(166,64),(176,40))])
OI=chain([((150,-92),(170,-50),(172,10),(165,60)),((165,60),(160,100),(156,132),(150,168))])
OIW=lambda t:8+20*math.sin(math.pi*min(1,t*1.25))**.5
ATLA=(150,-38)
LEV=chain([((-148,-40),(-122,4),(-90,48),(-56,66)),((-56,66),(-26,80),(26,80),(56,66)),((56,66),(90,48),(122,4),(148,-40))])
LEVW=lambda t:12+10*math.sin(math.pi*t)
ATFP=(-140,-80)
def bones():
    g=''
    for s in(1,-1):
        P=PUB if s==1 else mir(PUB);I=ISC if s==1 else mir(ISC)
        g+=f'<path d="{Z(P)}" fill="url(#bone2)" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'+speckle(P,60,7+s)
        g+=f'<path d="{D(off(P[:37],lambda t:-6))}" fill="none" stroke="#FFFDF6" stroke-width="2.4" opacity=".8"/>'
        g+=f'<path d="{Z(I)}" fill="url(#bone2)" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'+speckle(I,34,9+s)
        mem=chain([((s*184,-80),(s*192,-40),(s*194,0),(s*186,40))])
        g+=f'<path d="{D(mem)}" fill="none" stroke="#B9A888" stroke-width="3.2"/><path d="{D(mem)}" fill="none" stroke="{INK}" stroke-width=".8"/>'
    g+=f'<path d="M-5,-181 C-2,-166 -2,-146 -5,-131 L5,-131 C2,-146 2,-166 5,-181Z" fill="#D2DCDF" stroke="{INK}" stroke-width="1"/>'
    return g
def sidewall(seed):
    g=''
    for s in(1,-1):
        P=OI if s==1 else mir(OI)
        g+=ribbon(P,OIW,'url(#mus2)')+strands(P,OIW,55,['#A9544A','#C87A6B','#E3A595','#B5604F'],seed+s,span=(.08,.25))
    return g
def fat_bg(seed,extra_out=lambda x,y:False):
    def inside(x,y):
        if y<-128 or abs(x)>168: return False
        if y<-80 and abs(x)>150: return False
        return not extra_out(x,y)
    base='<ellipse cx="0" cy="-12" rx="240" ry="196" fill="#F1E0D4"/>'
    r=random.Random(seed+40)
    for _ in range(90):
        y=r.uniform(-120,175);x=r.choice((-1,1))*r.uniform(186,240);base+=f'<path d="M{x:.1f},{y:.1f} l{r.uniform(-6,6):.1f},{r.uniform(10,22):.1f}" stroke="#E2C4B3" stroke-width="1" opacity=".8"/>'
    fatp=chain([((-150,-100),(-60,-128),(60,-128),(150,-100)),((150,-100),(172,-60),(176,40),(168,120)),((168,120),(150,200),(-150,200),(-168,120)),((-168,120),(-176,40),(-172,-60),(-150,-100))],n=20)
    return base+f'<path d="{Z(fatp)}" fill="#FBF0D2"/>'+lobules(inside,260,seed)
def levator(seed):
    return ribbon(LEV,LEVW,'url(#mus2)')+strands(LEV,LEVW,110,['#A9544A','#DDA091','#B96356','#C77A6C'],seed,span=(.04,.12))
def rectum():
    g=f'<ellipse cx="0" cy="14" rx="42" ry="36" fill="url(#mus2)" stroke="{INK}" stroke-width="1.1"/>'
    r=random.Random(3)
    for k in range(40):
        a=k/40*2*math.pi;g+=f'<path d="M{33*math.cos(a):.1f},{14+27*math.sin(a):.1f}L{40*math.cos(a+.05):.1f},{14+34*math.sin(a+.05):.1f}" stroke="#A9544A" stroke-width="1" opacity=".6"/>'
    muc='M'+'L'.join(f'{(30+3.5*math.sin(7*a))*math.cos(a):.1f},{14+(24+3*math.sin(7*a))*math.sin(a):.1f}' for a in[i/120*2*math.pi for i in range(120)])+'Z'
    g+=f'<path d="{muc}" fill="#EDBDB1" stroke="{INK}" stroke-width=".8"/>'
    g+=f'<path d="M-17,14 C-10,8 -5,18 0,12 C5,6 10,17 17,13 C10,22 5,13 0,19 C-6,24 -11,15 -17,14Z" fill="#8E4A43" stroke="{INK}" stroke-width=".7"/>'
    return g
# ---------- vagina (H shape) with optional left sag ----------
Y0=-58
def sagf(x,drop): return drop*max(0,min(1,(-x-6)/52))**1.25 if x<0 else 0
def vagina(drop=0,seed=1):
    def T(p): return (p[0]+ (drop*.12 if p[0]<0 else 0)*max(0,min(1,(-p[0])/52)),p[1]+sagf(p[0],drop))
    out=chain([((-50,Y0-11),(-20,Y0-13),(20,Y0-13),(50,Y0-11)),((50,Y0-11),(55,Y0-12),(58,Y0-19),(62,Y0-20)),((62,Y0-20),(67,Y0-20),(68,Y0-10),(67,Y0)),
               ((67,Y0),(68,Y0+10),(67,Y0+20),(62,Y0+20)),((62,Y0+20),(58,Y0+19),(55,Y0+12),(50,Y0+11)),((50,Y0+11),(20,Y0+14),(-20,Y0+14),(-50,Y0+11)),
               ((-50,Y0+11),(-55,Y0+12),(-58,Y0+19),(-62,Y0+20)),((-62,Y0+20),(-67,Y0+20),(-68,Y0+10),(-67,Y0)),((-67,Y0),(-68,Y0-10),(-67,Y0-20),(-62,Y0-20)),
               ((-62,Y0-20),(-58,Y0-19),(-55,Y0-12),(-50,Y0-11))],n=16)
    out=[T(p) for p in out]
    lum=chain([((-56,Y0-9),(-56,Y0-3),(-54,Y0),(-48,Y0)),((-48,Y0),(-20,Y0+1.5),(20,Y0+1.5),(48,Y0)),((48,Y0),(54,Y0),(56,Y0-3),(56,Y0-9))],n=20)
    lum=[T(p) for p in lum];lum2=[T(p) for p in [(-56,Y0+9),(-56,Y0+3),(-54,Y0)]];lum3=[T(p) for p in [(56,Y0+9),(56,Y0+3),(54,Y0)]]
    g=f'<path d="{Z(out)}" fill="url(#vag2)" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
    inner=[(x*.9+0,(y-Y0)*.72+Y0) for x,y in out]
    r=random.Random(seed)
    for k in range(70):
        i=r.randrange(len(out)-3);a,b=out[i],out[i+3];m=r.uniform(.8,.93)
        g+=f'<path d="M{a[0]*m:.1f},{Y0+(a[1]-Y0)*m:.1f}L{b[0]*m:.1f},{Y0+(b[1]-Y0)*m:.1f}" stroke="#B86E62" stroke-width="{r.uniform(.7,1.4):.1f}" opacity=".55"/>'
    for L in(lum,lum2,lum3):
        g+=f'<path d="{D(L)}" fill="none" stroke="#F7DCD3" stroke-width="5" stroke-linecap="round"/><path d="{D(L)}" fill="none" stroke="#7E3A35" stroke-width="1.3" stroke-linecap="round"/>'
    A=dict(sulcusL=T((-63,Y0-19)),sulcusR=(63,Y0-19),mid=T((-30,Y0+12)),midR=(30,Y0+13),wallL=T((-36,Y0-8)))
    return g,A
def fascia(a,b,torn=False):
    """endopelvic fascia from the arcus a to the vaginal sulcus b"""
    p=chain([(a,(a[0]*.7+b[0]*.3,a[1]+2),(a[0]*.3+b[0]*.7,b[1]-2),b)],n=24)
    if not torn:
        return ribbon(p,lambda t:7-2*math.sin(math.pi*t),'#EEDFC0',.9,'#BFA676')+strands(p,lambda t:5,10,['#D8C49A','#FFF8E6'],5,span=(.2,.5),lw=(.5,.9))
    st=p[:7];fr=p[-9:]
    o=ribbon(st,lambda t:7-3*t,'#EEDFC0',.9,'#BFA676')+ribbon(fr,lambda t:4+3*t,'#EEDFC0',.9,'#BFA676')
    for (ex,ey),sg in((st[-1],1),(fr[0],-1)):
        for k in(-2.6,0,2.6): o+=f'<path d="M{ex:.1f},{ey+k:.1f} l{sg*6:.1f},{k*.9+sg*.8:.1f}" stroke="#A98F5E" stroke-width=".9" stroke-linecap="round" fill="none"/>'
    return o
def atfp(s=1):
    x,y=ATFP[0]*-s if s==1 else ATFP[0],ATFP[1]
    return f'<ellipse cx="{x}" cy="{y}" rx="7" ry="5.5" fill="#FBF7EA" stroke="{INK}" stroke-width="1.1"/><ellipse cx="{x-1.6}" cy="{y-1.4}" rx="2.4" ry="1.7" fill="#fff"/>'
def urethra(dy=0,open_=False,dx=0):
    cx,cy=dx,-86+dy;rx,ry=(22,18) if not open_ else (20,20)
    g=f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#mus2)" stroke="{INK}" stroke-width="1.1"/>'
    for k in range(30):
        a=k/30*2*math.pi;g+=f'<path d="M{cx+(rx-6)*math.cos(a):.1f},{cy+(ry-6)*math.sin(a):.1f}L{cx+(rx-1)*math.cos(a+.08):.1f},{cy+(ry-1)*math.sin(a+.08):.1f}" stroke="#A04E44" stroke-width=".9" opacity=".7"/>'
    g+=f'<ellipse cx="{cx}" cy="{cy}" rx="{rx-7}" ry="{ry-7}" fill="#EDBDB1" stroke="{INK}" stroke-width=".7"/>'
    if open_: g+=f'<circle cx="{cx}" cy="{cy}" r="6" fill="#F3E99A" stroke="{INK}" stroke-width=".9"/>'
    else: g+=f'<path d="M{cx-10},{cy} C{cx-4},{cy-1.8} {cx+4},{cy-1.8} {cx+10},{cy} C{cx+4},{cy+1.8} {cx-4},{cy+1.8} {cx-10},{cy}Z" fill="#8E4A43" stroke="{INK}" stroke-width=".7"/>'
    return g,(cx,cy,rx,ry)
def bladder(drop=0):
    def T(p): return (p[0],p[1]+sagf(p[0],drop)*.85)
    sh=chain([((-46,-74),(-58,-100),(-44,-124),(0,-126)),((0,-126),(44,-124),(58,-100),(46,-74)),((46,-74),(30,-69),(-30,-69),(-46,-74))],n=30)
    sh=[T(p) for p in sh]
    cx=sum(x for x,y in sh)/len(sh);cy=sum(y for x,y in sh)/len(sh)
    sc=lambda k:[(cx+(x-cx)*k,cy+(y-cy)*k) for x,y in sh]
    g=f'<path d="{Z(sh)}" fill="url(#mus2)" stroke="{INK}" stroke-width="1.1" stroke-linejoin="round"/>'
    r=random.Random(2)
    for k in range(60):
        i=r.randrange(len(sh)-4);a,b=sc(.9)[i],sc(.9)[i+4];g+=f'<path d="M{a[0]:.1f},{a[1]:.1f}L{b[0]:.1f},{b[1]:.1f}" stroke="#A04E44" stroke-width="{r.uniform(.7,1.4):.1f}" opacity=".55"/>'
    g+=f'<path d="{Z(sc(.8))}" fill="#EDBDB1" stroke="{INK}" stroke-width=".7"/><path d="{Z(sc(.7))}" fill="url(#urine2)" stroke="{INK}" stroke-width=".6"/>'
    return g,(cx,cy)
DEFS='''<linearGradient id="bone2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F8EFDA"/><stop offset="1" stop-color="#EADBB8"/></linearGradient>
<linearGradient id="mus2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#D8907F"/><stop offset="1" stop-color="#BF6D5E"/></linearGradient>
<linearGradient id="vag2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E5A89B"/><stop offset="1" stop-color="#D18E81"/></linearGradient>
<radialGradient id="urine2" cx=".5" cy=".45" r=".7"><stop offset="0" stop-color="#FAF5C4"/><stop offset="1" stop-color="#F0E38E"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".46" r=".56"><stop offset=".78" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'''
def slice_(cid,content):
    """clip the slice to a soft-edged oval so it reads as a cut specimen"""
    return f'<mask id="{cid}" maskUnits="userSpaceOnUse" x="-250" y="-215" width="500" height="400"><ellipse cx="0" cy="-10" rx="246" ry="198" fill="url(#vig)"/></mask><g mask="url({"#"+cid})">{content}</g>'
