import sys,pathlib,math
H=pathlib.Path(__file__).parent;sys.path[:0]=[str(H),str(H.parent)]
from wstyle import *
import axial2 as X
GREEN='#2F6E5E'
def section(cid,lost,seed):
    drop=22 if lost else 0
    g=X.fat_bg(seed)+X.sidewall(seed)+X.levator(seed+5)+X.rectum()
    vg,VA=X.vagina(drop,seed)
    g+=X.fascia((X.ATFP[0],X.ATFP[1]),VA['sulcusL'],torn=lost)+X.fascia((-X.ATFP[0],X.ATFP[1]),VA['sulcusR'])
    g+=vg
    ug,U=X.urethra(dy=drop*.85,open_=lost,dx=-4 if lost else 0)
    g+=ug+X.atfp(-1)+X.atfp(1)+X.bones()
    A=dict(VA,U=U)
    return X.slice_(cid,g),A
def place(cx,cy,S,p): return (round(cx+p[0]*S,1),round(cy+p[1]*S,1))
S=.86;CYS=740
ga,A=section('ma',False,1);gb,B=section('mb',True,2)
PA=lambda p:place(400,CYS,S,p);PB=lambda p:place(880,CYS,S,p)
body=f'<g transform="translate(400 {CYS}) scale({S})">{ga}</g><g transform="translate(880 {CYS}) scale({S})">{gb}</g>'
def push(P,U,lab_=True):
    x,y=P((U[0],U[1]-U[3]-2));y0=P((0,-214))[1]
    s=f'<path d="M{x},{y0} V{y-13}" stroke="#fff" stroke-width="7" opacity=".9"/><path d="M{x},{y0} V{y-13}" stroke="{GREEN}" stroke-width="3.4"/><path d="M{x},{y-2} l-8,-14 h16Z" fill="{GREEN}" stroke="#fff" stroke-width="1"/>'
    return s+(T(x+10,y0+10,'Cough',16,650,GREEN) if lab_ else '')
body+=push(PA,A['U'])+push(PB,B['U'])
# labels, left panel
L=''
for t,ty,p,bl in((['Pubic bone'],578,(-100,-150),0),(['Urethra'],626,(A['U'][0]-A['U'][2]+3,A['U'][1]),0),(['Arcus tendineus','fascia pelvis'],672,X.ATFP,0),(['Endopelvic fascia'],736,(-112,-79),0),
                (['Vagina'],776,(-44,-52),0),(['Obturator internus'],816,(-165,20),0),(['Levator ani'],856,(-96,46),0),(['Ischioanal fat'],892,(-130,100),0)):
    L+=lab(178,ty,*PA(p),t,a='end',blue=bl)
L+=lab(624,880,*PA((26,20)),['Rectum'])
# right panel
L+=lab(1098,632,*PB((B['U'][0]+3,B['U'][1])),['Urethra','open'])
L+=lab(1098,690,*PB((-104,-82)),['Fascia','detached']) if 0 else ''
L+=lab(682,592,*PB((-118,-80)),['Fascia','detached'],a='end')
L+=lab(1098,796,*PB(B['mid']),['Support','sags'])
cap=T(400,940,'Support intact',19,650,TEXT,'middle')+T(400,966,'The urethra is pressed against the vaginal wall',15.5,400,SUB,'middle')+T(400,986,'and fascia, and the lumen closes.',15.5,400,SUB,'middle')
cap+=T(880,940,'Support lost',19,650,TEXT,'middle')+T(880,966,'The supporting layer gives way. Lax support',15.5,400,SUB,'middle')+T(880,986,'may impair urethral closure.',15.5,400,SUB,'middle')
# top: real pelvic floor from above
AX,AY,AW,AH=300,124,600,360
f=lambda x,y:(round(AX+x*AW/1500,1),round(AY+y*AH/900,1))
art=f'<mask id="fm" maskUnits="userSpaceOnUse" x="{AX}" y="{AY}" width="{AW}" height="{AH}"><rect x="{AX}" y="{AY}" width="{AW}" height="{AH}" fill="url(#fade2)"/></mask><g mask="url(#fm)">'+embed(H/'floor.webp',AX,AY,AW,AH)+'</g>'
sy=f(0,345)[1]
art+=f'<path d="M{AX+60},{sy}H{AX+AW-60}" stroke="#fff" stroke-width="4"/><path d="M{AX+60},{sy}H{AX+AW-60}" stroke="{BLUE}" stroke-width="2" stroke-dasharray="9 6"/>'
art+=T(AX+AW-56,sy+5,'Section',15,650,BLUE).replace('<text','<text paint-order="stroke" stroke="#fff" stroke-width="4"',1)
TL=''
for t,ty,p in((['Pubic symphysis'],162,(690,130)),(['Urethra'],236,(700,350)),(['Vagina'],300,(660,452)),(['Levator ani'],380,(420,600)),(['Rectum'],446,(650,690))):
    TL+=lab(286,ty,*f(*p),t,a='end')
for t,ty,p in((['Arcus tendineus','(white line)'],196,(1040,380)),(['Obturator','internus'],330,(1440,470))):
    TL+=lab(914,ty,*f(*p),t)
TL+=T(914,420,'Pelvic floor seen',15,400,SUB)+T(914,440,'from above,',15,400,SUB)+T(914,460,'anterior at top',15,400,SUB)
TL+=T(40,516,'Axial sections at the midurethra',17.5,650)
defs=X.DEFS+'<linearGradient id="fade2" x1="0" y1="0" x2="0" y2="1"><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
(H/'continence-hammock.svg').write_text(page(1010,'Urethral support: the hammock hypothesis','The urethra rests on the anterior vaginal wall and endopelvic fascia, attached on each side to the pelvic sidewall. Sphincter function also contributes.',art+TL+body+L+cap,defs))
