from up import *
import random
defs=UDEFS+'''<filter id="b2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter><filter id="b4" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4"/></filter>
<linearGradient id="ser" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D79A8B"/><stop offset=".18" stop-color="#F7D8CC"/><stop offset=".5" stop-color="#EBB5A6"/><stop offset="1" stop-color="#B57468"/></linearGradient>
<linearGradient id="muc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EDB0A4"/><stop offset="1" stop-color="#D98B80"/></linearGradient>
<radialGradient id="lumr" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#6E2C28"/><stop offset=".7" stop-color="#B45F56"/><stop offset="1" stop-color="#DB9186"/></radialGradient>
<linearGradient id="mes" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F8E6C2" stop-opacity=".96"/><stop offset="1" stop-color="#EFCB96" stop-opacity=".96"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3CFC2"/><stop offset="1" stop-color="#C98877"/></linearGradient>'''
RED,BLU='#B4514B','#5F79A8'
def mesentery(x0,x1,ya,ax,ay,seed=1,n=None):
    """Fan from the bowel edge (x0..x1 at ya) down to a pedicle at (ax,ay), with an arcade and vasa recta."""
    rnd=random.Random(seed);w=x1-x0;n=n or max(5,int(w/22))
    d=f'M{x0},{ya} C{x0+4},{ya+(ay-ya)*.5} {ax-44},{ay-44} {ax-24},{ay-4} q6,7 12,2 q6,-6 12,1 q6,7 12,0 q5,-5 12,1 C{ax+44},{ay-44} {x1-4},{ya+(ay-ya)*.5} {x1},{ya}Z'
    s=f'<path d="{d}" fill="url(#mes)" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>'
    cid=f'mc{seed}';s+=f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">'
    for k in range(int(w*.5)):
        x=x0+rnd.random()*w;y=ya+6+rnd.random()*(ay-ya-8);r=rnd.uniform(3.5,7.5);s+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#F7DC97" fill-opacity=".45" stroke="#CFA451" stroke-opacity=".3" stroke-width=".7"/>'
    yarc=ya+(ay-ya)*.34
    arc=bez((x0+10,yarc-4),(x0+w*.3,yarc+12),(x0+w*.7,yarc+12),(x1-10,yarc-4),30)
    for col,off,sw in ((BLU,3.2,2.6),(RED,0,2.2)):
        A=offset(arc,off);s+=f'<path d="{pl(A)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
        m=along(A,.5);s+=f'<path d="M{ax+off*1.2:.1f},{ay+4} C{ax+off*1.2:.1f},{ay-(ay-yarc)*.5:.1f} {m[0]:.1f},{m[1]+26:.1f} {m[0]:.1f},{m[1]:.1f}" fill="none" stroke="{col}" stroke-width="{sw+.8}" stroke-linecap="round"/>'
        for k in range(n):
            t=(k+.5)/n;x,y,_=along(A,t);xe=x0+w*(.04+.92*t)+off;s+=f'<path d="M{x:.1f},{y:.1f} C{x:.1f},{y-12:.1f} {xe:.1f},{ya+14:.1f} {xe:.1f},{ya-1}" fill="none" stroke="{col}" stroke-width="{1.3 if col==RED else 1.5}" stroke-linecap="round"/>'
    return s+'</g>'
def vasa(x0,x1,yb,h,seed=2,up=True):
    """Fine vessels climbing the bowel wall from the mesenteric border."""
    rnd=random.Random(seed);s='';n=max(4,int((x1-x0)/22))
    for k in range(n):
        x=x0+(x1-x0)*(.05+.9*(k+.5)/n)
        for col,dx in ((RED,0),(BLU,3)):
            hh=h*rnd.uniform(.55,.95);sg=-1 if up else 1
            s+=f'<path d="M{x+dx:.1f},{yb} c{rnd.uniform(-3,3):.1f},{sg*hh*.4:.1f} {rnd.uniform(-5,5):.1f},{sg*hh*.7:.1f} {rnd.uniform(-6,6):.1f},{sg*hh:.1f}" fill="none" stroke="{col}" stroke-width=".9" opacity=".6"/>'
            s+=f'<path d="M{x+dx:.1f},{yb+sg*hh*.45:.1f} q{rnd.choice((-1,1))*7:.1f},{sg*6:.1f} {rnd.choice((-1,1))*9:.1f},{sg*hh*.35:.1f}" fill="none" stroke="{col}" stroke-width=".7" opacity=".5"/>'
    return s
def pedicle(cx,ya,ay,seed,w=30):
    rnd=random.Random(seed)
    d=f'M{cx-w-6},{ya} C{cx-w+4},{ya+34} {cx-w+6},{ay-50} {cx-w-2},{ay-4} q6,7 12,1 q6,-6 12,1 q6,7 12,0 q6,-6 {2*w-32},1 C{cx+w-6},{ay-50} {cx+w-4},{ya+34} {cx+w+6},{ya}Z'
    s=f'<path d="{d}" fill="url(#mes)" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/><clipPath id="pc{seed}"><path d="{d}"/></clipPath><g clip-path="url(#pc{seed})">'
    for k in range(40):
        x=cx-w+rnd.random()*2*w;y=ya+6+rnd.random()*(ay-ya-8);r=rnd.uniform(3.5,7.5);s+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#F7DC97" fill-opacity=".45" stroke="#CFA451" stroke-opacity=".3" stroke-width=".7"/>'
    for col,off,sw in ((BLU,4,3),(RED,-3,2.6)):
        s+=f'<path d="M{cx+off},{ay+4} C{cx+off+3},{ay-(ay-ya)*.4:.0f} {cx+off-3},{ya+(ay-ya)*.4:.0f} {cx+off},{ya-2}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
        for sg in (-1,1): s+=f'<path d="M{cx+off},{ya+(ay-ya)*.45:.0f} C{cx+off+sg*8},{ya+(ay-ya)*.3:.0f} {cx+off+sg*(w-8)},{ya+22} {cx+off+sg*(w-9)},{ya-2}" fill="none" stroke="{col}" stroke-width="{sw-1.2:.1f}" stroke-linecap="round"/>'
    return s+'</g>'
def spread(cx,yb,h,L,seed):
    """Vessels leaving a central pedicle and running out along the wall."""
    rnd=random.Random(seed);s=''
    for sg in (-1,1):
        for k in range(3):
            for col,dy in ((RED,0),(BLU,2.4)):
                hh=h*(.3+.24*k);ln=L*(.95-.22*k)*rnd.uniform(.85,1)
                s+=f'<path d="M{cx+sg*(4+k*4)},{yb} C{cx+sg*(8+k*5)},{yb-hh*.9+dy:.1f} {cx+sg*ln*.5:.1f},{yb-hh+dy:.1f} {cx+sg*ln:.1f},{yb-hh*rnd.uniform(.7,1.1)+dy:.1f}" fill="none" stroke="{col}" stroke-width="{1.2-k*.12:.2f}" opacity=".62"/>'
    return s
B=''
# ---------- 1. short ileal segment
x0,x1,cy,ry,rx=110,270,300,63,30
body=f'M{x0},{cy-ry} L{x1},{cy-ry} A{rx},{ry} 0 0 1 {x1},{cy+ry} L{x0},{cy+ry} A{rx},{ry} 0 0 1 {x0},{cy-ry}Z'
B+=mesentery(x0+6,x1+18,cy+ry-10,(x0+x1)/2+10,cy+ry+150,1)
B+=f'<g filter="url(#sh)"><path d="{body}" fill="url(#ser)" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/></g>'
B+=f'<clipPath id="c1"><path d="{body}"/></clipPath><g clip-path="url(#c1)">{vasa(x0+16,x1+22,cy+ry,ry*1.5,3)}</g>'
# open end facing the viewer
B+=f'<ellipse cx="{x0}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#edge)" stroke="{INK}" stroke-width="1.5"/><ellipse cx="{x0}" cy="{cy}" rx="{rx-7}" ry="{ry-9}" fill="url(#lumr)" stroke="{INK}" stroke-width="1.1"/>'
for k,(a0,a1) in enumerate(((20,170),(200,330),(-40,100),(120,260))):
    rr=(rx-9-k*4.2,ry-12-k*10);P=[(x0+1+k+rr[0]*math.cos(math.radians(a)),cy+rr[1]*math.sin(math.radians(a))) for a in range(a0,a1,6)]
    B+=f'<path d="{pl(P)}" fill="none" stroke="#EDB3A8" stroke-width="{2.2-k*.3:.1f}" stroke-linecap="round" opacity="{.8-k*.13:.2f}"/>'
# incision line on the antimesenteric border
B+=f'<path d="M{x0+4},{cy-ry+7} L{x1+10},{cy-ry+7}" stroke="#1F5F9E" stroke-width="2.4" stroke-dasharray="7 5" stroke-linecap="round"/>'
B+=f'<path d="M{x0},{cy-ry-26} V{cy-ry-14} M{x0},{cy-ry-20} H{x1} M{x1},{cy-ry-26} V{cy-ry-14}" stroke="{TEXT}" stroke-width="1.2" fill="none"/>'+T((x0+x1)/2,cy-ry-30,'2 to 2.5 cm',15.5,500,TEXT,'middle')
B+=lab(350,cy-ry+12,x1-6,cy-ry+7,['Longitudinal','incision'],['antimesenteric border'],blue=True)
B+=lab(350,cy+142,x1-2,cy+ry+60,['Mesentery'])
B+=T(60,146,'1. Short ileal segment',18,650)
# ---------- 2. detubularized plate
px0,px1,py0,py1=560,952,222,382
plate=f'M{px0},{py0} C{px0+120},{py0-7} {px1-120},{py0-7} {px1},{py0} C{px1+6},{py0+50} {px1+6},{py1-50} {px1},{py1} C{px1-120},{py1+7} {px0+120},{py1+7} {px0},{py1} C{px0-6},{py1-50} {px0-6},{py0+50} {px0},{py0}Z'
B+=pedicle((px0+px1)/2,py1-4,py1+124,2)
B+=f'<g filter="url(#sh)"><path d="{plate}" transform="translate(0 9)" fill="url(#edge)" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/><path d="{plate}" fill="url(#muc)" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/></g>'
rnd=random.Random(7);F=f'<clipPath id="c2"><path d="{plate}"/></clipPath><g clip-path="url(#c2)">'
for k in range(9):
    y=py0+12+k*(py1-py0-20)/8;P=[(px0-8+j*(px1-px0+16)/40,y+3.2*math.sin(j*.55+k*1.7)+rnd.uniform(-1,1)) for j in range(41)]
    F+=f'<path d="{pl(P)}" fill="none" stroke="#B9655C" stroke-width="3.2" opacity=".5" filter="url(#b2)" transform="translate(0 2.6)"/><path d="{pl(P)}" fill="none" stroke="#FBDDD4" stroke-width="2.2" opacity=".85" stroke-linecap="round"/>'
B+=F+'</g>'
B+=arrow(px1+34,py1-6,px1+34,py0+6)+arrow(px1+34,py0+6,px1+34,py1-6)+T(px1+48,(py0+py1)/2-4,'Old bowel',15,450)+T(px1+48,(py0+py1)/2+15,'axis',15,450)
B+=f'<path d="M{px0},{py0-30} V{py0-18} M{px0},{py0-24} H{px1} M{px1},{py0-30} V{py0-18}" stroke="{TEXT}" stroke-width="1.2" fill="none"/>'+T((px0+px1)/2,py0-34,'Former circumference',15.5,500,TEXT,'middle')
B+=T(520,146,'2. Opened flat, mucosa up',18,650)+lab((px0+px1)/2-70,py1+90,(px0+px1)/2-27,py1+72,['Mesenteric pedicle'],a='end')+lab(px1+48,py1+52,px1-40,py1+4,['Long edges'],['sutured together','in step 3'],blue=True)+f'<path d="M{px1+38},{py1+46} L{px1-40},{py0-2}" stroke="#fff" stroke-width="3.6" opacity="0"/>'
B+=arrow(452,352,530,352,SUB,2.6)
# ---------- 3. retubularized over a catheter
tx0,tx1,ty,tr=404,796,690,26
B+=pedicle((tx0+tx1)/2,ty+tr-6,ty+tr+116,3)
B+=tubes([(f'M{tx1-4},{ty} L{tx1+92},{ty}',15,'cath')])
tube=f'M{tx0},{ty-tr} L{tx1},{ty-tr} A9,{tr} 0 0 1 {tx1},{ty+tr} L{tx0},{ty+tr} A9,{tr} 0 0 1 {tx0},{ty-tr}Z'
B+=f'<g filter="url(#sh)"><path d="{tube}" fill="url(#ser)" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/></g>'
B+=f'<clipPath id="c3"><path d="{tube}"/></clipPath><g clip-path="url(#c3)">{spread((tx0+tx1)/2,ty+tr,tr*1.9,96,9)}</g>'
B+=f'<ellipse cx="{tx0}" cy="{ty}" rx="9" ry="{tr}" fill="url(#edge)" stroke="{INK}" stroke-width="1.4"/><ellipse cx="{tx0}" cy="{ty}" rx="5.5" ry="{tr-7}" fill="#8A3F38" stroke="{INK}" stroke-width=".9"/>'
B+=tubes([(f'M{tx0-84},{ty} L{tx0+1},{ty}',15,'cath')])
sl=[(tx0+14+k*(tx1-tx0-18)/40,ty-tr+8) for k in range(41)]
B+=f'<path d="{pl(sl)}" stroke="{INK}" stroke-width="1" opacity=".5" fill="none"/>'+sutures(sl,27,9,t0=.01,t1=.99)
B+=f'<path d="M{tx0},{ty-tr-30} V{ty-tr-18} M{tx0},{ty-tr-24} H{tx1} M{tx1},{ty-tr-30} V{ty-tr-18}" stroke="{TEXT}" stroke-width="1.2" fill="none"/>'+T((tx0+tx1)/2,ty-tr-34,'5 to 6 cm',15.5,500,TEXT,'middle')
B+=lab(930,ty-64,tx1-60,ty-tr+8,['Running suture line'],blue=True)
B+=lab(930,ty+22,tx1+70,ty+2,['Catheter,','12 to 14 Fr'])
B+=lab(930,ty+104,(tx0+tx1)/2+27,ty+tr+62,['Mesenteric pedicle'],['at the middle of','the channel'])
B+=T(60,594,'3. Closed across the old axis over a catheter',18,650)
B+=T(60,ty-18,'The long edges are sutured',15.5,400,SUB)+T(60,ty+3,'together. The former',15.5,400,SUB)+T(60,ty+24,'circumference becomes the',15.5,400,SUB)+T(60,ty+45,'length of the channel.',15.5,400,SUB)
B+=f'<path d="M40,556H1160" stroke="{RULE}"/>'
B+=T(40,888,'Sizes are illustrative. Double Monti and spiral Monti variants extend the reach of the channel.',15,400,SUB)
svg=page(910,'Yang-Monti channel: transverse retubularization','A short ileal segment is opened lengthwise, then closed across its original axis over a catheter.',B,defs)
open('yang-monti.svg','w').write(svg)
