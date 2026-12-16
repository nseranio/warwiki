import sys,re,math,pathlib;sys.path.insert(0,'..')
import numpy as np;from PIL import Image
from xml.dom import minidom
from wstyle import *
from tex import erectile
Hh=690;S=1.82;OX=612-470.7*S;OY=128-362.4*S
P=lambda x,y:(round(OX+x*S,1),round(OY+y*S,1))
d=minidom.parse('../../commons/penis-cross-section.svg');D={p.getAttribute('id'):p.getAttribute('d') for p in d.getElementsByTagName('path')}
off='translate(438.40621,150.51273)';o32='translate(120.03265,322.35992)'
m38='matrix(0.98291616,0,0,0.98291616,7.3727167,10.201817)'
# erectile tissue raster covering both bodies and the spongiosum
R=5;X0,Y0,WX,HY=338,418,286,190;W,H=WX*R,HY*R
ys,xs=np.mgrid[0:H,0:W]/R
t=np.minimum(np.hypot(xs+X0-411,ys+Y0-494)/64,np.hypot(xs+X0-541,ys+Y0-494)/62)
thr=1.5+3.4*np.clip(t,0,1)**4
A=erectile(W,H,25,4,thr);B=erectile(W,H,15,11,1.5,web='#EBB3A2',lac='#B65A50',lac2='#D07A6A')
w=np.clip((ys+Y0-548)/3,0,1)[...,None]
lim=(np.hypot((xs+X0-470.5),(ys+Y0-579)*1.25)<50)[...,None]
im=np.where(lim&(w>0),B,A)
Image.fromarray(im.clip(0,255).astype('uint8')).save('erectile.webp',quality=82)
ink=f'stroke="{INK}" stroke-linejoin="round"'
def fib(pid,tr,clip,c,n,cx,cy,s0,s1,sw=.45,op=.7):
    g=''
    for i in range(n):
        s=s0+(s1-s0)*i/(n-1);g+=f'<path d="{D[pid]}" transform="translate({cx} {cy}) scale({s:.4f}) translate({-cx} {-cy}) {tr}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{9+i*3} {1.2+i%3} {17-i} 1.6" opacity="{op}"/>'
    return f'<g clip-path="url(#{clip})">{g}</g>'
defs=f'''
<clipPath id="kL"><path d="{D['path4110']}"/></clipPath><clipPath id="kR"><path d="{D['path4042']}"/></clipPath>
<clipPath id="kS"><path d="{D['path4038']}" transform="{m38}"/></clipPath><clipPath id="kT"><path d="{D['path4125']}"/></clipPath>
<clipPath id="kB"><path d="{D['path4032']}" transform="{o32}" clip-rule="evenodd"/></clipPath><clipPath id="kA"><path d="{D['path4030']}" transform="{off}"/></clipPath><clipPath id="kD"><path d="{D['path4028']}" transform="{off}"/></clipPath><clipPath id="kI"><path d="{D['path4024']}" transform="{off}"/></clipPath>
<radialGradient id="sk" gradientUnits="userSpaceOnUse" cx="470" cy="497" r="170"><stop offset=".86" stop-color="#F3CDB6"/><stop offset=".97" stop-color="#E9B79C"/><stop offset="1" stop-color="#D99C80"/></radialGradient>
<radialGradient id="vol" cx=".4" cy=".34" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#5A1E1A" stop-opacity=".3"/></radialGradient>
<radialGradient id="vn" cx=".45" cy=".7" r=".8"><stop offset="0" stop-color="#3D5F95"/><stop offset="1" stop-color="#223F70"/></radialGradient>
<radialGradient id="ar" cx=".45" cy=".7" r=".8"><stop offset="0" stop-color="#C5382E"/><stop offset="1" stop-color="#861A18"/></radialGradient>
<radialGradient id="nv" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="#FFF3B8"/><stop offset="1" stop-color="#E0B94D"/></radialGradient>'''
def vein(x,y,rx,ry,w,rot=0): return f'<g transform="translate({x} {y}) rotate({rot})"><ellipse rx="{rx}" ry="{ry}" fill="#A9BEDD" {ink} stroke-width=".7"/><ellipse rx="{rx-w}" ry="{ry-w}" fill="url(#vn)" stroke="#2A436E" stroke-width=".5"/><path d="M{-(rx-w)*.8},{-(ry-w)*.35} A{rx-w},{ry-w} 0 0 1 {(rx-w)*.5},{-(ry-w)*.78}" fill="none" stroke="#1B335C" stroke-width="1.1" opacity=".7"/><path d="M{-rx*.75},{-ry*.55} A{rx*.95},{ry*.92} 0 0 1 {rx*.1},{-ry*.93}" fill="none" stroke="#E6EEF9" stroke-width=".9" stroke-linecap="round"/></g>'
def art(x,y,r,w): return f'<g transform="translate({x} {y})"><circle r="{r}" fill="#F0A79A" {ink} stroke-width=".7"/><circle r="{r-w*.5}" fill="none" stroke="#D9776A" stroke-width=".5"/><circle r="{r-w}" fill="url(#ar)" stroke="#7A1715" stroke-width=".5"/><path d="M{-r*.62},{-r*.55} A{r*.86},{r*.86} 0 0 1 {r*.2},{-r*.84}" fill="none" stroke="#FCDDD4" stroke-width=".8" stroke-linecap="round"/></g>'
def nerve(x,y,rx,ry,k):
    g=f'<g transform="translate({x} {y})"><ellipse rx="{rx}" ry="{ry}" fill="#F3DFA0" {ink} stroke-width=".6"/>'
    f=[(-.45,-.1,.36),(.12,-.35,.34),(.52,.12,.32),(0,.4,.32)][:k]
    for a,b,c in f: g+=f'<ellipse cx="{a*rx:.2f}" cy="{b*ry:.2f}" rx="{c*rx:.2f}" ry="{c*ry*1.1:.2f}" fill="url(#nv)" stroke="#A98432" stroke-width=".35"/>'
    return g+'</g>'
rng=np.random.default_rng(3)
# loose areolar strands
wisp=''
for i in range(150):
    a=rng.uniform(0,2*math.pi);r=rng.uniform(.80,.965);L=rng.uniform(.04,.1);q=[]
    for u in (0,.33,.66,1):
        b=a+L*u;k=r+rng.uniform(-.012,.012);q.append((470.7+k*155*math.cos(b),497+k*(127 if math.sin(b)<0 else 128)*math.sin(b)))
    wisp+='<path d="M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f"/>'%sum(q,())
wisp2=''
for i in range(70):
    x=rng.uniform(385,560);y=rng.uniform(400,425);wisp2+=f'<path d="M{x:.1f},{y:.1f} q{rng.uniform(3,8):.1f},{rng.uniform(-2.5,2.5):.1f} {rng.uniform(8,15):.1f},{rng.uniform(-1.5,2.5):.1f}"/>'
for i in range(60):
    x=rng.uniform(365,580);y=rng.uniform(535,590);wisp2+=f'<path d="M{x:.1f},{y:.1f} q{rng.uniform(3,8):.1f},{rng.uniform(-2.5,2.5):.1f} {rng.uniform(8,15):.1f},{rng.uniform(-1.5,2.5):.1f}"/>'
img=embed('erectile.webp',X0,Y0,WX,HY)
def heli(x,y,s): # helicine branches
    return f'<g transform="translate({x} {y}) scale({s},1)" fill="none" stroke-linecap="round">'+''.join(f'<path d="{p}" stroke="#7A1715" stroke-width="2.5"/><path d="{p}" stroke="#CE4A3C" stroke-width="1.5"/>' for p in ('M6,-4 q5,-2 6,-7 q3,-4 7,-3','M7,1 q6,3 9,0 q5,-2 8,2','M3,7 q2,6 7,6 q4,1 5,6','M-7,2 q-6,1 -8,6 q-2,4 -7,3'))+'</g>'
ur='M-13.5,1.5 C-13.8,-2 -11,-4.6 -7,-4.2 C-3.6,-5.4 3.6,-5.4 7,-4.2 C11,-4.6 13.8,-2 13.5,1.5 C13,4.2 9.6,4.4 7,2.8 C3.4,1.6 -3.4,1.6 -7,2.8 C-9.6,4.4 -13,4.2 -13.5,1.5Z'
sept='<g clip-path="url(#kT)" fill="none" stroke="#B9AC9B" stroke-width=".5" opacity=".85">'+''.join(f'<path d="M{470+i*1.6:.1f},428 C{474+i*1.1:.1f},460 {475+i*.9:.1f},500 {471+i*2.2:.1f},552"/>' for i in range(-3,5))+'</g>'
body=f'''<g transform="translate({OX:.2f} {OY:.2f}) scale({S})">
<path d="{D['path4026']}" fill="url(#sk)" {ink} stroke-width="1.1"/>
<path d="{D['path4028']}" transform="{off}" fill="#E2AE9C" {ink} stroke-width=".7"/>{fib('path4028',off,'kD','#C2836F',5,470.7,497,.968,.995,.5,.75)}
<path d="{D['path4030']}" transform="{off}" fill="#FAEBD3" {ink} stroke-width=".6"/><g clip-path="url(#kA)" fill="none" stroke="#DDBE92" stroke-width=".5" opacity=".85">{wisp}</g>
<path d="{D['path4032']}" transform="{o32}" fill="#CFDDE3" fill-rule="evenodd" {ink} stroke-width=".8"/>{fib('path4032',o32,'kB','#8FA8B3',4,470.7,497,.965,.992,.45,.8)}{fib('path4032',o32,'kB','#fff',3,470.7,497,.972,.988,.5,.8)}
<g clip-path="url(#kI)"><path d="{D['path4024']}" transform="{off}" fill="#F8E6C8"/><g fill="none" stroke="#D9B988" stroke-width=".45" opacity=".85">{wisp2}</g></g><path d="{D['path4024']}" transform="{off}" fill="none" {ink} stroke-width=".6"/>
<path d="{D['path4125']}" fill="#F4EEE4" {ink} stroke-width=".9"/>
{fib('path4110','','kT','#B9AC9B',6,411,494,1.015,1.085,.5,.8)}{fib('path4042','','kT','#B9AC9B',6,541,494,1.015,1.085,.5,.8)}
{sept}<g clip-path="url(#kL)">{img}</g><g clip-path="url(#kR)"><use href="#eimg"/></g>
<path d="{D['path4110']}" fill="url(#vol)" stroke="#8A4A3F" stroke-width=".7"/><path d="{D['path4042']}" fill="url(#vol)" stroke="#8A4A3F" stroke-width=".7"/>
<g transform="{m38}"><path d="{D['path4038']}" fill="#fff" stroke="#F4EEE4" stroke-width="2.6"/></g><g clip-path="url(#kS)"><use href="#eimg"/></g><g transform="{m38}"><path d="{D['path4038']}" fill="url(#vol)" {ink} stroke-width=".8"/></g>
<g transform="translate(471 563.5)"><path d="{ur}" transform="scale(1.32,1.75)" fill="#F3C9BC" stroke="#B9796B" stroke-width=".5"/><path d="{ur}" fill="#8A2F2E" {ink} stroke-width=".7"/><path d="M-10,-1 C-5,-3.6 5,-3.6 10,-1" fill="none" stroke="#5E1718" stroke-width="1.2" opacity=".7"/></g>
{heli(401.6,494.9,-1)}{heli(538.1,496.3,1)}{art(401.6,494.9,7.4,2.3)}{art(538.1,496.3,7.4,2.3)}
{vein(464.5,389.4,20,7.6,2,0)}{vein(477,422.6,16,11.4,2.6,0)}{art(450,415,7.4,2.4)}{art(504,416,7.9,2.5)}
{nerve(431.5,412.4,7,4.6,4)}{nerve(418.6,413.6,4.6,3.6,3)}{nerve(409,417,3.4,2.8,2)}{nerve(523,413.9,7,4.6,4)}{nerve(536,414.6,4.6,3.6,3)}{nerve(545.4,417.6,3.4,2.8,2)}
</g>'''.replace('<image ','<image id="eimg" ',1)
L=''
def l(side,ty,pt,lines,sub=()):
    global L;x,y=P(*pt);L+=lab(958 if side=='r' else 300,ty,x,y,lines,sub,'start' if side=='r' else 'end')
L+=T(300,158,'Dorsal neurovascular bundle',17.5,700,TEXT,'end')
l('l',194,(430.5,409.6),['Dorsal nerve']);l('l',238,(445.6,420.6),['Dorsal artery']);l('l',282,(467,429.5),['Deep dorsal vein'])
l('l',420,(401,496),['Deep cavernosal','artery']);l('l',356,(383,468),['Corpus cavernosum'])
l('l',540,(466,563),['Urethra']);l('l',600,(455,588),['Corpus spongiosum'])
l('r',176,(480,389),['Superficial dorsal vein']);
l('r',290,(629.5,470.2),['Skin']);l('r',338,(625,488.4),['Dartos fascia']);l('r',390,(608,504.7),['Buck\'s fascia']);l('r',442,(599.3,520),['Tunica albuginea'])
l('r',560,(474,490),['Intercavernosal septum'])
svg=page(Hh,'Penile cross-section, mid-shaft','Transverse section, dorsal side up.',body+L+T(612,116,'Dorsal',15,400,SUB,'middle')+T(612,Hh-42,'Ventral',15,400,SUB,'middle'),defs)
pathlib.Path('penile-cross-section.svg').write_text(svg)
