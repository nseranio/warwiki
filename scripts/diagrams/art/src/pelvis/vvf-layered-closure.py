import sys,pathlib,math,random
H=pathlib.Path(__file__).parent;sys.path[:0]=[str(H),str(H.parent)]
from wstyle import *
import fbase
R=random.Random(7)
SUT='#1F5E9C';HOT='#B3403A'
# ---------- locator ----------
S=1.42;OX,OY=40-200*S,128-128*S
P=lambda x,y:(round(OX+x*S,1),round(OY+y*S,1))
tract='<path d="M342,256.6 C350,258 360,262 374.5,267.5 L373.2,270.6 C360,265.5 350,262 341,260.5Z" fill="#F4EEA0" stroke="#7E2A26" stroke-width="1.1" stroke-linejoin="round"/>'
loc=f'<g mask="url(#fade)"><g transform="translate({OX} {OY}) scale({S})">{fbase.INNER}{tract}</g></g>'
bx=P(357,263.5);loc+=f'<circle cx="{bx[0]}" cy="{bx[1]}" r="30" fill="none" stroke="#fff" stroke-width="5"/><circle cx="{bx[0]}" cy="{bx[1]}" r="30" fill="none" stroke="{TEXT}" stroke-width="1.6"/>'
def sl(tx,ty,x,y,t,a='start'):
    px,py=P(x,y);ex=tx+(-7 if a=='start' else 7)
    return f'<path d="M{ex},{ty-5} L{px},{py}" stroke="#fff" stroke-width="3.2"/><path d="M{ex},{ty-5} L{px},{py}" stroke="{TEXT}" stroke-width="1.1"/><circle cx="{px}" cy="{py}" r="2.5" fill="{TEXT}" stroke="#fff" stroke-width=".9"/>'+T(tx,ty,t,15.5,450,TEXT,a).replace('<text','<text paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round"',1)
loc+=sl(52,206,262,236,'Bladder','start') if 0 else ''
loc+=T(P(282,243)[0],P(282,243)[1],'Bladder',15.5,450,TEXT,'middle')+sl(318,474,343,318,'Vagina')+T(P(282,166)[0],P(282,166)[1],'Uterus',15.5,450,TEXT,'middle')+T(P(437,270)[0],P(437,270)[1],'Rectum',15.5,450,TEXT,'middle')
loc+=T(40,540,'Midsagittal view. The circle marks the',15,400,SUB)+T(40,560,'fistula between the bladder base and',15,400,SUB)+T(40,580,'the anterior vaginal wall.',15,400,SUB)
# ---------- tissue strips ----------
def wave(seed,amp,per):
    r=random.Random(seed);ph=[r.uniform(0,6.28) for _ in range(3)]
    return lambda x:amp*(.6*math.sin(x/per+ph[0])+.3*math.sin(x/(per*.43)+ph[1])+.25*math.sin(x/(per*2.3)+ph[2]))
def band(x0,x1,top,bot,fill,stroke=INK,sw=1.1,extra=''):
    xs=[x0+i*(x1-x0)/90 for i in range(91)]
    d='M'+'L'.join(f'{x:.1f},{top(x):.1f}' for x in xs)+'L'+'L'.join(f'{x:.1f},{bot(x):.1f}' for x in xs[::-1])+'Z'
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'
def fibers(x0,x1,top,bot,n,cols,seed,lw=(1.2,2.6),ln=(26,60)):
    r=random.Random(seed);o=''
    for _ in range(n):
        x=r.uniform(x0+4,x1-4);t=r.uniform(.12,.88);y=top(x)+(bot(x)-top(x))*t;l=r.uniform(*ln);a=r.uniform(-.09,.09)
        xa,xb=max(x0+2,x-l/2),min(x1-2,x+l/2)
        o+=f'<path d="M{xa:.1f},{y-a*l/2:.1f} Q{x:.1f},{y+r.uniform(-3,3):.1f} {xb:.1f},{y+a*l/2:.1f}" fill="none" stroke="{r.choice(cols)}" stroke-width="{r.uniform(*lw):.1f}" stroke-linecap="round" opacity="{r.uniform(.45,.9):.2f}"/>'
    return o
def dots(x0,x1,top,bot,n,cols,seed,rr=(1.2,2.6)):
    r=random.Random(seed);o=''
    for _ in range(n):
        x=r.uniform(x0+4,x1-4);t=r.uniform(.15,.85);y=top(x)+(bot(x)-top(x))*t
        o+=f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r.uniform(*rr)*1.5:.1f}" ry="{r.uniform(*rr):.1f}" fill="{r.choice(cols)}" opacity=".7"/>'
    return o
def add(f,k): return lambda x:f(x)+k
def strip(x0,x1,y,panel):
    """returns svg and key y positions. Layers from bladder (top) to vagina (bottom)."""
    cx=(x0+x1)/2
    w1,w2,w3,w4,w5=wave(panel*10+1,2.2,9),wave(panel*10+2,2,38),wave(panel*10+3,2.2,46),wave(panel*10+4,2,52),wave(panel*10+5,4.2,15)
    gap=84 if panel==2 else 22
    def open_(x):  # dissected plane only in the closure panel, tapering at both ends
        if panel==1: return 0
        t=(x-x0)/(x1-x0);return 0
    dimp=lambda x,c,d:d*math.exp(-((x-c)/16)**2)
    cb=cx-52;cv=cx+62
    b0=lambda x:y+w1(x)+(dimp(x,cb,5) if panel==2 else 0)          # urothelium surface
    b1=add(b0,9)                                                    # urothelium / lamina propria
    b2=lambda x:y+22+w2(x)+(dimp(x,cb,3) if panel==2 else 0)        # lamina propria / detrusor
    b3=lambda x:y+78+w3(x)                                          # detrusor outer
    b4=lambda x:b3(x)+ (4 if panel==1 else 3) + open_(x)*0          # areolar (bladder side)
    v0=lambda x:y+78+gap+ w4(x)+open_(x)                            # vaginal muscularis top
    v1=lambda x:y+78+gap+34+w4(x)*.6+open_(x)                       # muscularis / epithelium
    v2=lambda x:y+78+gap+52+w5(x)+open_(x)-(dimp(x,cv,5) if panel==2 else 0)   # epithelial surface
    g=''
    # lumens
    g+=f'<rect x="{x0}" y="{y-58}" width="{x1-x0}" height="70" fill="url(#urine)"/><rect x="{x0}" y="{y+78+gap+40}" width="{x1-x0}" height="74" fill="url(#vlum)"/>'
    # septum / areolar tissue (panel 1 fused, panel 2 opened plane is white with wisps at the ends)
    if panel==1:
        g+=band(x0,x1,b3,v0,'#F4E2D0')+fibers(x0,x1,b3,v0,46,['#E3C6AE','#EBD3BF','#D9B79E'],31,(.8,1.6),(18,40))
    else:
        g+=band(x0,x1,b3,v0,'#FBF3EC',stroke='none')
        g+=band(x0,x1,b3,add(b3,7),'#F4E2D0',sw=.9)+band(x0,x1,add(v0,-7),v0,'#F4E2D0',sw=.9)
    g+=band(x0,x1,b2,b3,'url(#det)')+fibers(x0,x1,add(b2,3),add(b3,-3),120,['#B65F52','#A9544A','#DB9486','#C4705F'],11+panel)+dots(x0,x1,b2,b3,22,['#8E4038'],21+panel,(1.6,3))
    g+=band(x0,x1,b1,b2,'#F1CCBF')+dots(x0,x1,b1,b2,34,['#D58E84','#C9766E'],41+panel,(.8,1.5))
    g+=band(x0,x1,b0,b1,'#E6A79B')
    g+=band(x0,x1,v0,v1,'url(#vmus)')+fibers(x0,x1,add(v0,3),add(v1,-3),70,['#C98377','#E7B3A6','#BF7468'],51+panel,(1,2.2))
    g+=band(x0,x1,v1,v2,'#F3CABD')+fibers(x0,x1,add(v1,2),add(v2,-3),40,['#E3AA9C'],61+panel,(.7,1.2),(10,22))
    # soft fade at the cut ends
    g+=f'<rect x="{x0-3}" y="{y-62}" width="30" height="{340}" fill="url(#fdl)"/><rect x="{x1-27}" y="{y-62}" width="30" height="{340}" fill="url(#fr)"/>'
    return g,dict(cx=cx,cb=cb,cv=cv,b0=b0,b1=b1,b2=b2,b3=b3,v0=v0,v1=v1,v2=v2,gap=gap)
X0,X1=452,948
# panel 1
y1=214;s1,k=strip(X0,X1,y1,1);cx=k['cx']
ty0,ty1=k['b0'](cx)-3,k['v2'](cx)+3
def tr(w0,wm,w1_):  # hourglass tract outline
    ym=(k['b3'](cx)+k['v0'](cx))/2
    return f'M{cx-w0},{ty0} C{cx-w0+3},{ty0+34} {cx-wm},{ym-22} {cx-wm},{ym} C{cx-wm},{ym+20} {cx-w1_+2},{ty1-30} {cx-w1_},{ty1} L{cx+w1_},{ty1} C{cx+w1_-2},{ty1-30} {cx+wm},{ym+20} {cx+wm},{ym} C{cx+wm},{ym-22} {cx+w0-3},{ty0+34} {cx+w0},{ty0}Z'
ym=(ty0+ty1)/2
def side(s,w0,wm,w1_,fl=10):
    return f'M{cx+s*(w0+fl)},{ty0+3} C{cx+s*w0},{ty0+6} {cx+s*(w0-2)},{ty0+30} {cx+s*wm},{ym} C{cx+s*(w1_-3)},{ty1-34} {cx+s*w1_},{ty1-8} {cx+s*(w1_+fl)},{ty1-3}'
def rev(s,w0,wm,w1_,fl=10):
    return f'L{cx+s*(w1_+fl)},{ty1-3} C{cx+s*w1_},{ty1-8} {cx+s*(w1_-3)},{ty1-34} {cx+s*wm},{ym} C{cx+s*(w0-2)},{ty0+30} {cx+s*w0},{ty0+6} {cx+s*(w0+fl)},{ty0+3}'
for s in(-1,1):
    s1+=f'<path d="{side(s,36,27,33,4)} {rev(s,19,12,17)}Z" fill="url(#scar)" stroke="none"/>'
s1+=f'<path d="{side(-1,19,12,17)} L{cx+27},{ty1-3} {rev(1,19,12,17)[1:].replace(f"{cx+27},{ty1-3} ","",1) if 0 else rev(1,19,12,17)}Z" fill="url(#trg)" stroke="none"/>'
for s in(-1,1):
    s1+=f'<path d="{side(s,19,12,17)}" fill="none" stroke="#E6A79B" stroke-width="5" stroke-linecap="round"/><path d="{side(s,19,12,17)}" fill="none" stroke="{INK}" stroke-width="1.15" stroke-linecap="round" transform="translate({-s*1.6} 0)"/>'
RX=976
def L1(ty,px,py,lines,sub=(),blue=False): return lab(RX,ty,px,py,lines,sub,blue=blue)
s1+=T(X0+16,y1-34,'Bladder lumen',16.5,650,'#7A6A1F')+T(X0+16,k['v2'](X0)+52,'Vaginal lumen',16.5,650,'#9A5A50')
s1+=L1(y1+2,X1-40,k['b0'](X1-40)+5,['Urothelium'])+L1(y1+44,X1-56,(k['b2'](X1)+k['b3'](X1))/2,['Detrusor muscle'])+L1(y1+92,X1-90,(k['b3'](X1)+k['v0'](X1))/2,['Vesicovaginal septum'])+L1(y1+140,X1-56,(k['v0'](X1)+k['v1'](X1))/2,['Vaginal wall'])
s1+=lab(RX,y1-40,cx+4,ty0+44,['Fistula tract'],blue=True)
s1+=lab(RX,y1+190,cx+24,ty1-30,['Scarred edge'])
# panel 2
y2=590;s2,q=strip(X0,X1,y2,2);cb,cv=q['cb'],q['cv']
# flap: fat tongue entering from the right in the opened plane
fy=lambda x:(q['b3'](x)+q['v0'](x))/2
fl=f'M{X1+6},{fy(X1)-17} C{X1-120},{fy(X1-120)-20} {cb+40},{fy(cb)-20} {cb-50},{fy(cb-52)-12} C{cb-78},{fy(cb-70)-4} {cb-76},{fy(cb-70)+10} {cb-48},{fy(cb-48)+14} C{cb+40},{fy(cb)+21} {X1-120},{fy(X1-120)+19} {X1+6},{fy(X1)+17}Z'
s2+=f'<path d="{fl}" fill="url(#fatf)" stroke="{INK}" stroke-width="1.1" stroke-dasharray="6 3.5"/>'
rr=random.Random(9)
for i in range(95):
    xx=rr.uniform(cb-56,X1-6);yy=fy(xx)+rr.uniform(-12,12)*(.6 if xx<cb-30 else 1)
    s2+=f'<ellipse cx="{xx:.1f}" cy="{yy:.1f}" rx="{rr.uniform(5,8):.1f}" ry="{rr.uniform(3.4,5):.1f}" fill="#FBE9B4" stroke="#D9B45C" stroke-width=".8" opacity=".9"/>'
s2+=f'<path d="M{X1-150},{fy(X1-150)} C{X1-110},{fy(X1-110)-3} {X1-70},{fy(X1-70)+3} {X1-34},{fy(X1-34)}" fill="none" stroke="#C0564B" stroke-width="1.6"/>'
# healed lines and stitches
def stitch(x,ya,yb,w=13,col=SUT):
    ym=(ya+yb)/2;h=(yb-ya)/2
    return f'<ellipse cx="{x}" cy="{ym:.1f}" rx="{w}" ry="{h:.1f}" fill="none" stroke="#fff" stroke-width="5"/><ellipse cx="{x}" cy="{ym:.1f}" rx="{w}" ry="{h:.1f}" fill="none" stroke="{col}" stroke-width="2.4"/>'
def knot(x,y,col=SUT): return f'<path d="M{x-5},{y-6} L{x},{y} L{x+6},{y-5}" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round"/><circle cx="{x}" cy="{y}" r="2.6" fill="{col}"/>'
s2+=f'<path d="M{cb},{q["b0"](cb)} V{q["b3"](cb)+6}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="2.5 2.5"/><path d="M{cv},{q["v0"](cv)-6} V{q["v2"](cv)}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="2.5 2.5"/>'
s2+=stitch(cb,q['b0'](cb)+5,q['b2'](cb)+20,11)+knot(cb,q['b2'](cb)+20)
s2+=stitch(cb,q['b2'](cb)+14,q['b3'](cb)-2,19)+knot(cb,q['b3'](cb)-2)
s2+=stitch(cv,q['v0'](cv)+5,q['v2'](cv)-6,15)+knot(cv,q['v0'](cv)+5)
# offset guides
oy=q['v2'](cx)+62
s2+=f'<path d="M{cb},{q["b3"](cb)+12} V{oy+8} M{cv},{q["v2"](cv)+8} V{oy+8}" stroke="{SUB}" stroke-width="1.1" stroke-dasharray="3 4"/><path d="M{cb},{oy}H{cv}" stroke="{TEXT}" stroke-width="1.5"/><path d="M{cb},{oy}l9,-4.5v9Z M{cv},{oy}l-9,-4.5v9Z" fill="{TEXT}"/>'
s2+=T((cb+cv)/2,oy+24,'Suture lines offset',16.5,650,TEXT,'middle')
# mobilization arrows in the plane
for sx,d in((X0+34,-1),(X1-200,1)):
    pass
ay=fy(X0+90)+8
s2+=f'<path d="M{X0+150},{ay+4} H{X0+52}" stroke="#2F6E5E" stroke-width="2.4"/><path d="M{X0+40},{ay+4} l13,-6v12Z" fill="#2F6E5E"/>'
by_=q['v0'](X1-60)-17
s2+=f'<path d="M{X1-150},{by_} H{X1-52}" stroke="#2F6E5E" stroke-width="2.4"/><path d="M{X1-40},{by_} l-13,-6v12Z" fill="#2F6E5E"/>'
s2+=T(X0+16,y2-34,'Bladder lumen',16.5,650,'#7A6A1F')+T(X0+16,q['v2'](X0)+46,'Vaginal lumen',16.5,650,'#9A5A50')
s2+=lab(RX,y2-6,cb+10,q['b2'](cb)+2,['Bladder closure'],['two layers shown'],blue=True)
s2+=lab(RX,y2+66,X1-120,fy(X1-120),['Interposition flap'],['optional'])
s2+=lab(RX,y2+138,cv+15,q['v1'](cv)-4,['Vaginal closure'],blue=True)
s2+=lab(RX,y2+196,X0+96,ay+4,['Wide mobilization'],['of the two layers']) if 0 else ''
s2+=T(X1-162,by_+5.5,'Wide mobilization',15.5,450,'#2F6E5E','end').replace('<text','<text paint-order="stroke" stroke="#FBF3EC" stroke-width="5"',1)
# zoom leader from locator to panel 1
z=f'<path d="M{bx[0]+27},{bx[1]-13} L{X0-6},{y1-58} M{bx[0]+23},{bx[1]+19} L{X0-6},{k["v2"](X0)+70}" stroke="{SUB}" stroke-width="1" stroke-dasharray="4 4" fill="none"/>'
heads=T(X0,138,'1. Fistula',19,650)+T(X0+104,138,'Section through the bladder base and anterior vaginal wall',15.5,400,SUB)
heads+=T(X0,512,'2. Layered closure',19,650)+T(X0+178,512,'Each layer is mobilized and closed without tension',15.5,400,SUB)
defs=fbase.DEFS+f'''<filter id="bl" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="11"/></filter><mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="900"><rect x="52" y="140" width="340" height="356" rx="50" fill="#fff" filter="url(#bl)"/></mask>
<linearGradient id="urine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FDFBE6" stop-opacity="0"/><stop offset=".75" stop-color="#F7F0B4"/><stop offset="1" stop-color="#F3E99A"/></linearGradient>
<linearGradient id="vlum" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F8DDD4"/><stop offset=".5" stop-color="#FBECE6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="det" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D98C7C"/><stop offset=".5" stop-color="#C87565"/><stop offset="1" stop-color="#B96356"/></linearGradient>
<linearGradient id="vmus" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D89789"/><stop offset="1" stop-color="#E2A99C"/></linearGradient>
<linearGradient id="trg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3E99A"/><stop offset=".55" stop-color="#F6EBB8"/><stop offset="1" stop-color="#F8DDD4"/></linearGradient>
<linearGradient id="fatf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7DC93"/><stop offset="1" stop-color="#EBC676"/></linearGradient>
<linearGradient id="scar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#EFE1D6" stop-opacity="0"/><stop offset=".3" stop-color="#F1E6DD"/><stop offset=".7" stop-color="#F1E6DD"/><stop offset="1" stop-color="#EFE1D6" stop-opacity="0"/></linearGradient><linearGradient id="fdl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><linearGradient id="fr" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'''
(H/'vvf-layered-closure.svg').write_text(page(920,'Vesicovaginal fistula: layered closure','The bladder and vaginal layers are separated, then closed so that the suture lines do not overlap.',loc+z+heads+s1+s2,defs))
