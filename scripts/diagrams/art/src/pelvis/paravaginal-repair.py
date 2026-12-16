import sys,pathlib,math
H=pathlib.Path(__file__).parent;sys.path[:0]=[str(H),str(H.parent)]
from wstyle import *
import axial2 as X
SUT='#185FA5'
def section(cid,mode,seed):
    drop=24 if mode=='defect' else 0
    g=X.fat_bg(seed)+X.sidewall(seed)+X.levator(seed+5)+X.rectum()
    vg,VA=X.vagina(drop,seed)
    L=(X.ATFP[0],X.ATFP[1]);R=(-X.ATFP[0],X.ATFP[1])
    g+=X.fascia(R,VA['sulcusR'])
    if mode=='defect': g+=X.fascia(L,VA['sulcusL'],torn=True)
    else: g+=X.fascia(L,VA['sulcusL'])
    g+=vg
    bg,BC=X.bladder(drop)
    g+=bg+X.atfp(-1)+X.atfp(1)+X.bones()
    if mode=='repair':
        sx,sy=VA['sulcusL'];ax,ay=L
        for k,dy in enumerate((-3.5,3.5)):
            p0=(sx+2,sy+dy*.6);p1=(ax+3,ay+dy)
            d=f'M{p0[0]:.1f},{p0[1]:.1f} C{p0[0]-22:.1f},{p0[1]+7:.1f} {p1[0]+20:.1f},{p1[1]+7:.1f} {p1[0]:.1f},{p1[1]:.1f}'
            g+=f'<path d="{d}" fill="none" stroke="#fff" stroke-width="4.2"/><path d="{d}" fill="none" stroke="{SUT}" stroke-width="2"/>'
            g+=f'<circle cx="{p0[0]:.1f}" cy="{p0[1]:.1f}" r="2.3" fill="{SUT}"/>'
    return X.slice_(cid,g),VA,BC
S=.8;CYS=740
ga,A,AB=section('ma','defect',1);gb,B,BB=section('mb','repair',2)
PA=lambda p:(round(396+p[0]*S,1),round(CYS+p[1]*S,1));PB=lambda p:(round(852+p[0]*S,1),round(CYS+p[1]*S,1))
body=f'<g transform="translate(396 {CYS}) scale({S})">{ga}</g><g transform="translate(852 {CYS}) scale({S})">{gb}</g>'
L=''
for t,ty,p in((['Pubic bone'],578,(-100,-150)),(['Bladder'],626,(-30,-100)),(['Arcus tendineus','fascia pelvis'],672,X.ATFP),(['Vaginal sulcus','detached'],736,A['sulcusL']),
              (['Obturator internus'],816,(-165,20)),(['Levator ani'],856,(-96,46)),(['Ischioanal fat'],892,(-130,100))):
    L+=lab(178,ty,*PA(p),t,a='end')
L+=lab(600,880,*PA((26,20)),['Rectum'])
L+=lab(706,600,*PB((X.ATFP[0]+34,X.ATFP[1]+6)),['Sutures to','the arcus'],a='end',blue=True)
L+=lab(1062,700,*PB(B['sulcusL']),['Sulcus','restored'])
L+=lab(1062,800,*PB((40,-48)),['Vagina'])
cap=T(396,940,'Lateral defect',19,650,TEXT,'middle')+T(396,966,'The fascia has come away from the arcus on one',15.5,400,SUB,'middle')+T(396,986,'side, and the vaginal sulcus descends.',15.5,400,SUB,'middle')
cap+=T(852,940,'Repair',19,650,TEXT,'middle')+T(852,966,'Sutures reattach the lateral vaginal support',15.5,400,SUB,'middle')+T(852,986,'toward the arcus tendineus.',15.5,400,SUB,'middle')
AX,AY,AW,AH=300,124,600,360
f=lambda x,y:(round(AX+(1500-x)*AW/1500,1),round(AY+y*AH/900,1))
art=f'<mask id="fm" maskUnits="userSpaceOnUse" x="{AX}" y="{AY}" width="{AW}" height="{AH}"><rect x="{AX}" y="{AY}" width="{AW}" height="{AH}" fill="url(#fade2)"/></mask><g mask="url(#fm)"><g transform="translate({2*AX+AW} 0) scale(-1 1)">'+embed(H/'floor.webp',AX,AY,AW,AH)+'</g></g>'
sy=f(0,470)[1]
art+=f'<path d="M{AX+60},{sy}H{AX+AW-60}" stroke="#fff" stroke-width="4"/><path d="M{AX+60},{sy}H{AX+AW-60}" stroke="{BLUE}" stroke-width="2" stroke-dasharray="9 6"/>'
art+=T(AX+AW-56,sy+5,'Section',15,650,BLUE).replace('<text','<text paint-order="stroke" stroke="#fff" stroke-width="4"',1)
W=[(482,300),(455,352),(428,405)]
dd='M'+' L'.join(f'{x},{y}' for x,y in W)
art+=f'<path d="{dd}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".9"/><path d="{dd}" fill="none" stroke="#8C2F2A" stroke-width="2.6" stroke-dasharray="7 5" stroke-linecap="round"/>'
TL=''
for t_,ty,p in((['Pubic symphysis'],162,(810,130)),(['Arcus tendineus,','detached segment'],236,'W'),(['Obturator','internus'],330,(1450,470))):
    TL+=lab(286,ty,*(W[0] if p=='W' else f(*p)),t_,a='end')
for t_,ty,p in((['Vagina'],250,(840,452)),(['Levator ani'],360,(330,640)),(['Rectum'],420,(850,690))):
    TL+=lab(914,ty,*f(*p),t_)
TL+=T(914,500,'Pelvic floor seen from',15,400,SUB)+T(914,520,'above, anterior at top',15,400,SUB)
TL+=T(40,530,'Axial sections at the bladder base',17.5,650)
defs=X.DEFS+'<linearGradient id="fade2" x1="0" y1="0" x2="0" y2="1"><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
(H/'paravaginal-repair.svg').write_text(page(1010,'Paravaginal support repair','A conceptual view of a lateral attachment defect and its repair. Not a complete account of anterior wall support.',art+TL+body+L+cap,defs))
