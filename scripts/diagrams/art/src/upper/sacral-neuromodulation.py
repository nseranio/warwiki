import sys,math;sys.path.insert(0,'..')
from wstyle import *
X0,Y0,K=170,118,.36
f=lambda x,y:(round(X0+x*K,1),round(Y0+y*K,1))
defs='''<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter>
<filter id="soft2"><feGaussianBlur stdDeviation="2.2"/></filter>
<linearGradient id="can" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F4F6F7"/><stop offset=".45" stop-color="#C9D1D6"/><stop offset="1" stop-color="#8E9AA2"/></linearGradient>
<linearGradient id="hdr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3F8FA" stop-opacity=".95"/><stop offset="1" stop-color="#C5D6DE" stop-opacity=".95"/></linearGradient>
<linearGradient id="band" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6E7B84"/><stop offset=".4" stop-color="#E9EEF1"/><stop offset="1" stop-color="#77848D"/></linearGradient>
<linearGradient id="bone2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F6EAD0"/><stop offset="1" stop-color="#D3B98E"/></linearGradient>
<linearGradient id="fatl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7E3A8"/><stop offset="1" stop-color="#F3D58C"/></linearGradient>
<linearGradient id="musl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D6897A"/><stop offset="1" stop-color="#BE6C5E"/></linearGradient>
<linearGradient id="skinl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3CDB4"/><stop offset="1" stop-color="#E9B79B"/></linearGradient>'''
def lead(d,w=5.4,op=1):
    return f'<g opacity="{op}"><path d="{d}" fill="none" stroke="{INK}" stroke-width="{w+2}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#DCE9F0" stroke-width="{w}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#fff" stroke-width="{w*.28}" stroke-linecap="round" transform="translate(-.9 -.9)" opacity=".9"/></g>'
def along(P,t):
    # P: list of points of a polyline sampled; return point and angle at fraction t
    L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+math.dist(a,b))
    s=t*L[-1]
    for i in range(1,len(L)):
        if L[i]>=s:
            u=(s-L[i-1])/max(1e-9,L[i]-L[i-1]);a,b=P[i-1],P[i];return (a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])))
def bez(p0,p1,p2,p3,n=40):
    return [((1-t)**3*p0[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*p3[0],(1-t)**3*p0[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*p3[1]) for t in [i/n for i in range(n+1)]]
def pl(P): return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in P)
def electrode(x,y,a,l=9,w=7.6): return f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})"><rect x="{-l/2}" y="{-w/2}" width="{l}" height="{w}" rx="1.4" fill="url(#band)" stroke="{INK}" stroke-width=".9" transform="rotate(90)"/></g>'
def tine(x,y,a,s=1): return f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})"><path d="M0,-2.5 L-9,-9 M0,2.5 L-9,9" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/><path d="M0,-2.5 L-9,-9 M0,2.5 L-9,9" stroke="#DCE9F0" stroke-width="1.2" stroke-linecap="round"/></g>'
S3=f(906,966); ENT=(S3[0]-22,S3[1]-74)
# body wash and cleft
tip=f(640,1745)
body=f'<path d="M150,128 C420,96 760,100 960,150 C1000,300 990,560 900,792 L130,792 C96,560 100,300 150,128Z" fill="#FBEADF" filter="url(#soft)" opacity=".9"/>'
bone=f'<g filter="url(#sh)">{embed("sacrum-posterior.webp",X0,Y0,round(1400*K,1),round(1800*K,1))}</g>'
# deep part (in front of the sacrum), drawn ghosted
deep=bez(S3,(S3[0]+4,S3[1]+26),(S3[0]+14,S3[1]+52),(S3[0]+34,S3[1]+74))
g=f'<g opacity=".72">{lead(pl(deep))}'
for t in (.3,.52,.74,.96):
    x,y,a=along(deep,t);g+=electrode(x,y,a,10,9)
g+='</g>'+f'<path d="{pl(deep)}" fill="none" stroke="{INK}" stroke-width="9.5" stroke-linecap="round" stroke-dasharray="1 5" opacity=".0"/>'
# superficial part: entry site to foramen with tines
sup=bez(ENT,(ENT[0]+2,ENT[1]+26),(S3[0]-8,S3[1]-30),S3)
g+=f'<ellipse cx="{S3[0]}" cy="{S3[1]}" rx="9" ry="11" fill="#3A2622" opacity=".55"/>'
g2=lead(pl(sup))
for t in (.22,.42,.62,.82):
    x,y,a=along(sup,t);g2=tine(x,y,a)+g2
# tunnelled lead to the generator
IP=(846,318)
tun=bez((IP[0]-64,IP[1]-28),(IP[0]-150,IP[1]-70),(ENT[0]+150,ENT[1]-120),(ENT[0]+70,ENT[1]-52))+bez((ENT[0]+70,ENT[1]-52),(ENT[0]+40,ENT[1]-26),(ENT[0]-1,ENT[1]-36),ENT)[1:]
g3=f'<g filter="url(#sh)">{lead(pl(tun))}{g2}</g>'
ipg=f'''<g filter="url(#sh)" transform="translate({IP[0]} {IP[1]}) rotate(-12)"><path d="M-62,-30 L62,-30 L62,14 C62,44 36,62 0,62 C-36,62 -62,44 -62,14Z" fill="url(#can)" stroke="{INK}" stroke-width="1.6"/>
<path d="M-62,-30 C-62,-50 -50,-58 -34,-58 L34,-58 C50,-58 62,-50 62,-30Z" fill="url(#hdr)" stroke="{INK}" stroke-width="1.6"/>
<rect x="-56" y="-47" width="30" height="9" rx="2" fill="url(#band)" stroke="{INK}" stroke-width=".8"/><circle cx="-12" cy="-42.5" r="4" fill="#B7C4CC" stroke="{INK}" stroke-width=".8"/>
<path d="M-50,-18 C-20,-24 20,-24 50,-18" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".8"/><path d="M-46,26 C-30,46 20,52 44,30" fill="none" stroke="#7B8790" stroke-width="1" opacity=".7"/></g>'''
L=''
for n,(x,y) in zip(('S1','S2','S3','S4'),((402,478),(410,738),(442,950),(446,1160))):
    p=f(x-34,y);L+=lab(120,p[1]+6,p[0],p[1],[n],a='end')
L+=lab(120,f(0,1560)[1],*f(520,1500),['Coccyx'],a='end')
L+=lab(120,214,*f(640,560),['Median','sacral crest'],a='end')
L+=lab(990,206,IP[0]+40,IP[1]-20,['Implanted pulse','generator'],['upper buttock'],blue=True)
L+=lab(990,408,*along(tun,.74)[:2],['Tunneled lead'])
x,y,_=along(sup,.42);L+=lab(990,458,x+9,y-3,['Tines'],['hold the lead in place'])
L+=lab(990,528,S3[0]+7,S3[1]-2,['S3 foramen'],blue=True)
x,y,_=along(deep,.74);L+=lab(990,578,x+5,y,['Quadripolar lead'],['four electrodes, shown','through the bone'],blue=True)
# lateral inset, patient prone: skin on top, head to the left
ix,iy,iw,ih=690,650,470,170
ins=f'<g transform="translate({ix} {iy})"><clipPath id="ic"><rect width="{iw}" height="{ih}" rx="10"/></clipPath><g clip-path="url(#ic)"><rect width="{iw}" height="{ih}" fill="#FDF4EC"/>'
ins+=f'<path d="M-5,-5 H{iw+5} V20 C340,10 150,10 -5,22Z" fill="url(#skinl)" stroke="{INK}" stroke-width="1.2"/>'
ins+=f'<path d="M-5,22 C150,10 340,10 {iw+5},20 V50 C340,34 150,30 -5,46Z" fill="url(#fatl)"/>'
ins+=f'<path d="M-5,46 C150,30 340,34 {iw+5},50 V110 C380,74 150,56 -5,84Z" fill="url(#musl)"/>'
for i in range(9): ins+=f'<path d="M-5,{52+i*4} C150,{36+i*4.4} 340,{40+i*5.6} {iw+5},{56+i*7}" fill="none" stroke="#A5584B" stroke-width=".7" opacity=".45"/>'
cen=bez((24,114),(150,88),(300,90),(446,126),80)
TS=[(.0,.24,30,27),(.258,.455,25,22),(.473,.64,20,17),(.662,.805,15,12.5),(.823,.95,10.5,8)]
def block(t0,t1,w0,w1,r=5):
    P=[]
    n=14
    for i in range(n+1):
        t=t0+(t1-t0)*i/n;x,y,an=along(cen,t);w=w0+(w1-w0)*i/n;nx,ny=-m.sin(m.radians(an)),m.cos(m.radians(an));P.append((x-nx*w,y-ny*w))
    for i in range(n,-1,-1):
        t=t0+(t1-t0)*i/n;x,y,an=along(cen,t);w=w0+(w1-w0)*i/n;nx,ny=-m.sin(m.radians(an)),m.cos(m.radians(an));P.append((x+nx*w,y+ny*w))
    return P
import math as m
for i,(t0,t1,w0,w1) in enumerate(TS):
    P=block(t0,t1,w0,w1);d=pl(P)+'Z'
    ins+=f'<path d="{d}" fill="url(#bone2)" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#fff" stroke-width="3.2" stroke-linejoin="round" opacity=".0"/>'
    P2=block(t0+.012,t1-.012,w0-4.5,w1-4.5);ins+=f'<path d="{pl(P2)}Z" fill="#E7D2A6" stroke="#C9AE80" stroke-width=".8" stroke-dasharray="1.5 2.5" stroke-linejoin="round"/>'
    x,y,_=along(cen,(t0+t1)/2);ins+=T(round(x,1),round(y+4.5,1),'S%d'%(i+1),12 if i<4 else 10.5,600,'#6B5540','middle')
gx,gy,ga=along(cen,(TS[2][1]+TS[3][0])/2)
nerve=bez((gx-6,gy-10),(gx+6,gy+12),(gx+40,gy+30),(gx+130,gy+48))
ins+=f'<path d="{pl(nerve)}" fill="none" stroke="#9C7421" stroke-width="6.4" stroke-linecap="round"/><path d="{pl(nerve)}" fill="none" stroke="#F1D36D" stroke-width="4.2" stroke-linecap="round"/>'
ld=bez((gx-150,34),(gx-110,26),(gx-76,24),(gx-58,34),14)+bez((gx-58,34),(gx-40,62),(gx-20,gy-34),(gx-3,gy-6),30)[1:]+bez((gx-3,gy-6),(gx+10,gy+14),(gx+34,gy+30),(gx+74,gy+39),30)[1:]
ins+=lead(pl(ld),3.8)
for t in (.72,.80,.88,.96):
    x,y,a=along(ld,t);ins+=electrode(x,y,a,7,6)
for t in (.38,.44,.50,.56):
    x,y,a=along(ld,t);ins+=f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})"><path d="M0,-1.8 L-6,-6.5 M0,1.8 L-6,6.5" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/></g>'
ins+=f'</g><rect width="{iw}" height="{ih}" rx="10" fill="none" stroke="{RULE}" stroke-width="1.4"/>'
ins+=T(12,-10,'Lateral view, patient prone',15,650,SUB)
ins+=T(iw-10,36,'Skin and fat',12.5,500,'#5A4530','end')+T(10,ih-10,'Head',12.5,400,SUB)+T(iw-10,ih-10,'Feet',12.5,400,SUB,'end')
x,y,_=along(nerve,.5);ins+=f'<path d="M{gx-40:.1f},{ih-22} L{x:.1f},{y:.1f}" stroke="{TEXT}" stroke-width="1"/>'+T(round(gx-44,1),ih-17,'S3 nerve',12.5,500,TEXT,'end')
ins+='</g>'
# responses
R=f'<path d="M40,836H1160" stroke="{RULE}"/>{T(40,866,"S3 responses on test stimulation",16.5,650,SUB)}'
for i,(h,ls) in enumerate([('Bellows',['Inward contraction of the levator','ani and perineum']),('Great toe',['Plantar flexion of the great toe','on the same side']),('Sensation',['Pulling in the rectum, perineum','or genitals'])]):
    x=40+i*384;R+=f'<circle cx="{x+8}" cy="{899}" r="5" fill="{BLUE}"/>'+T(x+24,905,h,18,650)
    for j,l in enumerate(ls): R+=T(x+24,930+j*21,l,15.5,400,'#443B39')
R+=T(40,996,'Responses overlap. Lead position is confirmed with imaging together with motor and sensory responses.',15,400,SUB)
svg=page(1024,'Sacral neuromodulation: tined lead in the S3 foramen','Posterior view. A quadripolar tined lead passes through the S3 foramen and is tunneled to a pulse generator in the upper buttock.',body+bone+g+g3+ipg+L+ins+R,defs)
open('sacral-neuromodulation.svg','w').write(svg)
