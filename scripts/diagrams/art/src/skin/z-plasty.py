from skinlib import *
a=148;cx,cy=BW/2,BH/2
s3=math.sqrt(3)/2
def pts(k):
    """k=0 as drawn, k=1 after transposition (A and D come in, B and C move out)."""
    h=a*(s3+(0.5-s3)*k); v=a*(0.5+(s3-0.5)*k)
    return (cx-h,cy),(cx,cy-v),(cx,cy+v),(cx+h,cy)
def lerp2(p,q,t): return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
f=lambda n:f'{n:.1f}'
body=''
# ---- 1 design. The 2nd and 4th <line> of the file are one arm and the central limb (site test).
A,B,C,D=pts(0); s,e=block(1)
sc=f'M{cx-1},{cy-a*.5-40} C{cx+9},{cy-a*.5-12} {cx+16},{cy-52} {cx+12},{cy-14} C{cx+9},{cy+14} {cx+17},{cy+44} {cx+8},{cy+a*.5+10} L{cx+1},{cy+a*.5+40} C{cx-8},{cy+a*.5+8} {cx-16},{cy+46} {cx-12},{cy+12} C{cx-9},{cy-18} {cx-16},{cy-46} {cx-8},{cy-a*.5-10}Z'
g=''
import random;R=random.Random(4)
for k in range(13): # skin drawn toward the tight scar
    y=cy-a*.62+k*a*1.24/12; 
    for sgn in(-1,1):
        L=R.uniform(16,30); g+=f'<path d="M{cx+sgn*11:.1f},{y:.1f}q{sgn*L*.5:.1f},{R.uniform(-2,2):.1f} {sgn*L:.1f},{(y-cy)*.09:.1f}" fill="none" stroke="#B9775F" stroke-width="1" opacity=".45" stroke-linecap="round"/>'
g+=f'<path d="{sc}" fill="#A65A48" opacity=".45" filter="url(#b2)" transform="translate(2 3)"/><path d="{sc}" fill="url(#scar)" stroke="#B9705F" stroke-width=".9"/><path d="M{cx-5},{cy-a*.5-18} C{cx-9},{cy-40} {cx-6},{cy+30} {cx-5},{cy+a*.5+14}" fill="none" stroke="#fff" stroke-width="2.2" opacity=".55" filter="url(#b2)"/>'
g+=f'<path d="{pth([A,B,C])}" fill="{BLUE}" opacity=".10"/><path d="{pth([B,C,D])}" fill="#D98A1F" opacity=".13"/>'
ln=lambda p,q,ex:f'<line x1="{p[0]:.3f}" y1="{p[1]:.3f}" x2="{q[0]:.3f}" y2="{q[1]:.3f}" {ex}/>'
mk=f'stroke="{BLUE}" stroke-width="3.2" stroke-linecap="round"'
g+=ln((cx,26),(cx,BH-26),f'stroke="{SUB}" stroke-width="1" stroke-dasharray="3 5" opacity=".75"')
g+=ln(A,B,mk)+ln(C,D,mk)+ln(B,C,mk)
def arc(P,t0,t1,r=26):
    x0,y0=P[0]+r*math.cos(t0),P[1]+r*math.sin(t0);x1,y1=P[0]+r*math.cos(t1),P[1]+r*math.sin(t1)
    return f'<path d="M{f(x0)},{f(y0)}A{r},{r} 0 0 1 {f(x1)},{f(y1)}" fill="none" stroke="{TEXT}" stroke-width="1.2"/>'
d=math.radians
g+=arc(B,d(90),d(150))+arc(C,d(270),d(330))
g+=lab(250,34,cx+6,cy-a*.5-24,['scar'])+T(B[0]-24,B[1]+46,'60°',15,600,TEXT,'middle')+T(C[0]+25,C[1]-36,'60°',15,600,TEXT,'middle')
g+=T(cx-66,cy+9,'a',25,650,BLUE,'middle')+T(cx+66,cy+9,'b',25,650,'#A85F0B','middle')
p1=s+g+e
# ---- 2 flaps raised
A,B,C,D=pts(.12); s,e=block(2)
w=pth([A,B,D,C]); g=f'<clipPath id="w2"><path d="{w}"/></clipPath><g clip-path="url(#w2)"><use href="#tfat" x="-10" y="-14"/><path d="{w}" fill="#A9321F" opacity=".34"/>'
for dd,c in (('M70,172 C110,150 138,176 168,160 S226,146 262,160','#B4373B'),('M66,182 C108,162 136,188 170,172 S226,158 258,170','#4B6FA5'),('M168,160 C176,134 160,116 166,92','#B4373B'),('M150,176 C148,200 162,214 156,240','#4B6FA5')):
    g+=f'<path d="{dd}" fill="none" stroke="{INK}" stroke-width="3.8" opacity=".6"/><path d="{dd}" fill="none" stroke="{c}" stroke-width="2.5"/><path d="{dd}" fill="none" stroke="#fff" stroke-width=".7" opacity=".5" transform="translate(-.5 -.8)"/>'
g+=f'<path d="{w}" fill="none" stroke="#4A1A10" stroke-width="26" opacity=".38" filter="url(#b5)"/>'
def wall(p,q,t): # cut edge of the skin facing the viewer
    return f'<path d="M{f(p[0])},{f(p[1])}L{f(q[0])},{f(q[1])}L{f(q[0])},{f(q[1]+t)}L{f(p[0])},{f(p[1]+t)}Z" fill="url(#derm)"/><path d="M{f(p[0])},{f(p[1]+t)}L{f(q[0])},{f(q[1]+t)}" stroke="#8E4A3A" stroke-width="1"/><path d="M{f(p[0])},{f(p[1]+2)}L{f(q[0])},{f(q[1]+2)}" stroke="#F9E2D2" stroke-width="3.4"/>'
g+=wall(A,B,13)+wall(B,D,13)
g+=f'</g><path d="{w}" fill="none" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
def flap(P,Q,tip,fr,idc,letter,col,tint):
    """Flap hinged on P-Q, its tip folded back to show the fatty underside."""
    bx,by=(P[0]+Q[0])/2,(P[1]+Q[1])/2; L=math.hypot(Q[0]-P[0],Q[1]-P[1]); ux,uy=(Q[0]-P[0])/L,(Q[1]-P[1])/L
    nx,ny=uy,-ux
    if (tip[0]-P[0])*nx+(tip[1]-P[1])*ny<0: nx,ny=-nx,-ny
    H_=(tip[0]-P[0])*nx+(tip[1]-P[1])*ny
    p1,q1=lerp2(P,tip,fr),lerp2(Q,tip,fr)
    tr=(tip[0]-2*(1-fr)*H_*nx,tip[1]-2*(1-fr)*H_*ny)
    bul=9
    c1=(p1[0]+nx*bul,p1[1]+ny*bul);c2=(q1[0]+nx*bul,q1[1]+ny*bul)
    trap=f'M{f(P[0])},{f(P[1])}L{f(p1[0])},{f(p1[1])}C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(q1[0])},{f(q1[1])}L{f(Q[0])},{f(Q[1])}Z'
    t1=lerp2(p1,tr,.9);t2=lerp2(q1,tr,.9)
    und=f'M{f(p1[0])},{f(p1[1])}C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(q1[0])},{f(q1[1])}Q{f(lerp2(q1,tr,.5)[0]+ux*4)},{f(lerp2(q1,tr,.5)[1]+uy*4)} {f(t2[0])},{f(t2[1])}Q{f(tr[0])},{f(tr[1])} {f(t1[0])},{f(t1[1])}Q{f(lerp2(p1,tr,.5)[0]-ux*4)},{f(lerp2(p1,tr,.5)[1]-uy*4)} {f(p1[0])},{f(p1[1])}Z'
    hx,hy=(p1[0]+q1[0])/2,(p1[1]+q1[1])/2
    g=f'<path d="{und}" fill="#4A2016" opacity=".5" filter="url(#b5)" transform="translate(3 7)"/>'
    g+=f'<linearGradient id="{idc}r" gradientUnits="userSpaceOnUse" x1="{f(bx)}" y1="{f(by)}" x2="{f(hx+nx*bul)}" y2="{f(hy+ny*bul)}"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".55" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#7B3A22" stop-opacity=".45"/></linearGradient>'
    g+=f'<clipPath id="{idc}t"><path d="{trap}"/></clipPath><g clip-path="url(#{idc}t)"><use href="#tskin" x="-8" y="-8"/><path d="{trap}" fill="{tint}" opacity=".12"/><path d="{trap}" fill="url(#{idc}r)"/></g><path d="{trap}" fill="none" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
    g+=f'<clipPath id="{idc}u"><path d="{und}"/></clipPath>'
    g+=f'<linearGradient id="{idc}g" gradientUnits="userSpaceOnUse" x1="{f(hx+nx*9)}" y1="{f(hy+ny*9)}" x2="{f(tr[0])}" y2="{f(tr[1])}"><stop offset="0" stop-color="#8A4A2C" stop-opacity=".55"/><stop offset=".22" stop-color="#FFF6E4" stop-opacity=".75"/><stop offset="1" stop-color="#F6DDBE" stop-opacity=".62"/></linearGradient>'
    g+=f'<g clip-path="url(#{idc}u)"><use href="#tfat" x="{f(-20+nx*9)}" y="-30"/><path d="{und}" fill="url(#{idc}g)"/><path d="{und}" fill="none" stroke="#E9A896" stroke-width="12"/><path d="{und}" fill="none" stroke="#F9E2D2" stroke-width="4.6"/></g><path d="{und}" fill="none" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
    ox,oy=lerp2((hx,hy),tr,.5)
    g+=f'<circle cx="{f(ox)}" cy="{f(oy)}" r="14" fill="#fff" opacity=".88"/>'+T(f(ox),f(oy+7.5),letter,22,650,col,'middle')
    return g
g+=flap(A,C,B,.16,'zfa','a',BLUE,BLUE)
g+=flap(B,D,C,.16,'zfb','b','#A85F0B','#D98A1F')
g+=arrow(f'M{cx-52},{cy+52} C{cx-10},{cy+50} {cx+40},{cy+52} {D[0]-22},{cy+12}')+arrow(f'M{cx+52},{cy-52} C{cx+10},{cy-50} {cx-40},{cy-52} {A[0]+22},{cy-12}')
p2=s+g+e
# ---- 3 closed
A,B,C,D=pts(1); s,e=block(3)
g=f'<path d="{pth([A,D,C])}" fill="{BLUE}" opacity=".10"/><path d="{pth([A,B,D])}" fill="#D98A1F" opacity=".13"/>'
g+=f'<path d="M{cx},26V{BH-26}" stroke="{SUB}" stroke-width="1" stroke-dasharray="3 5" opacity=".75"/>'
g+=seam([B,A,D,C])+stitches(B,A,6,1)+stitches(A,D,6,-1)+stitches(D,C,6,1)
g+=T(cx,cy+58,'a',25,650,BLUE,'middle')+T(cx,cy-42,'b',25,650,'#A85F0B','middle')
p3=s+g+e
X=[60,440,820];Y=152
for x,p,t in zip(X,(p1,p2,p3),('1. Incisions on the scar','2. Flaps raised and swapped','3. Closure')):
    body+=T(x,Y-16,t,18.5,650)+f'<g transform="translate({x} {Y})">{p}</g>'
def dim(x,k,lbl,col):
    _,B,C,_=pts(k); y0,y1=Y+B[1],Y+C[1]
    xl=x-BW-16+cx
    return f'<path d="M{xl+8},{f(y0)}H{x+7}M{xl+8},{f(y1)}H{x+7}" stroke="{col}" stroke-width="1" stroke-dasharray="4 4" opacity=".85"/><path d="M{x},{f(y0)}V{f(y1)}M{x-6},{f(y0)}h12M{x-6},{f(y1)}h12" stroke="{col}" stroke-width="2" fill="none"/><text transform="translate({x+20} {f((y0+y1)/2)}) rotate(-90)" text-anchor="middle" font-size="15.5" font-weight="600" fill="{col}" {F}>{lbl}</text>'
body+=dim(396,0,'original length',TEXT)+dim(1156,1,'new length',BLUE)
# ---- key to parts
yk=Y+BH+62+34
cap=[['The central limb lies along the scar.','All three limbs are equal.'],['Each flap stays attached at its base.','Flap a and flap b trade places.'],['The scar line has turned 90°.','The original axis is longer.']]
for x,c in zip(X,cap):
    for j,l in enumerate(c): body+=T(x,yk+j*21,l,15.5,400,'#443B39')
# ---- angle table
yt=yk+62
body+=f'<path d="M40,{yt}H1160" stroke="{RULE}"/>'+T(40,yt+32,'Calculated gain in length by limb angle (equal limbs)',17,650)
gain=lambda q:(math.sqrt(5-4*math.cos(math.radians(q)))-1)*100
for i,q in enumerate((30,45,60,75,90)):
    x=40+i*226; hot=q==60; m=44; mx,my=x+48,yt+98; t=math.radians(q); c=BLUE if hot else '#6B5F5C'
    B_=(mx,my-m/2);C_=(mx,my+m/2);A_=(mx-m*math.sin(t),B_[1]+m*math.cos(t));D_=(mx+m*math.sin(t),C_[1]-m*math.cos(t))
    if hot: body+=f'<rect x="{x-14}" y="{yt+52}" width="212" height="92" rx="8" fill="#EAF2F9"/>'
    body+=f'<path d="{pth([A_,B_,C_,D_],False)}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
    body+=T(x+106,my-6,f'{q}°',17,650 if hot else 500,c if hot else TEXT)+T(x+106,my+18,f'about {round(gain(q))}%',17,650 if hot else 400,c if hot else TEXT)
body+=T(40,yt+178,'These are ideal geometric values. Actual gain depends on tissue mobility.',15.5,400,SUB)
defs=tex_defs()+'<linearGradient id="scar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#D98D7E"/><stop offset=".35" stop-color="#F6D3C9"/><stop offset="1" stop-color="#CB7B6C"/></linearGradient>'
write('z-plasty',page(yt+200,'Z-plasty: transposition of two flaps','60-degree example. Two triangular flaps swap across the central limb, which reorients the scar and lengthens the original axis.',body,defs))
