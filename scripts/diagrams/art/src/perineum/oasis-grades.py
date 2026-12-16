import sys,pathlib,math;sys.path.insert(0,'..')
import numpy as np
from wstyle import *
exec(open('oasis_base.py').read().split("if __name__")[0])
k=.9;K2=1.343;PWd,PHt=181*K2,248*K2
CXl,YF=465.5-375,590-520            # midline and fourchette in panel coordinates
yy=lambda y:y-520
def lens(y0,y1,w,seed,n=9,skew=.45):
    r=np.random.default_rng(seed);L=[];R=[]
    for i in range(1,n):
        t=i/n;y=y0+(y1-y0)*t;h=w/2*math.sin(math.pi*t**skew)**.8
        L.append((CXl-h+r.uniform(-1.6,1.6),y+r.uniform(-2,2)));R.append((CXl+h+r.uniform(-1.6,1.6),y+r.uniform(-2,2)))
    bot=(CXl+r.uniform(-1,1),y1)
    def side(p):
        d=''
        for i in range(len(p)-1):
            m=((p[i][0]+p[i+1][0])/2,(p[i][1]+p[i+1][1])/2);d+=f' Q{p[i][0]:.1f},{p[i][1]:.1f} {m[0]:.1f},{m[1]:.1f}'
        return d+f' Q{p[-1][0]:.1f},{p[-1][1]:.1f} '
    return f'M{CXl},{y0}'+side(R)+f'{bot[0]:.1f},{bot[1]:.1f}'+side(L[::-1])+f'{CXl},{y0}Z'
G=[('First degree',['Vaginal mucosa or perineal','skin only. No muscle.'],(568,622,16,None)),
   ('Second degree',['Into the perineal muscles.','Sphincter intact.'],(552,642,40,634)),
   ('3a',['Less than 50% of EAS','thickness torn.'],(550,663,48,650)),
   ('3b',['More than 50% of EAS','thickness torn.'],(550,671,50,661)),
   ('3c',['EAS and IAS torn.','Anorectal epithelium intact.'],(548,679,52,677)),
   ('Fourth degree',['Sphincter complex and','anorectal epithelium torn.'],(548,700,54,712))]
ink=f'stroke="{INK}" stroke-linejoin="round"'
labia=f'<path d="M{CXl-46},-10 C{CXl-44},30 {CXl-26},58 {CXl},{YF+6} C{CXl+26},58 {CXl+44},30 {CXl+46},-10" fill="none" stroke="#C98F7C" stroke-width="1.7" opacity=".9"/><path d="M{CXl-60},-10 C{CXl-56},36 {CXl-34},70 {CXl},{YF+15} C{CXl+34},70 {CXl+56},36 {CXl+60},-10" fill="none" stroke="#D9A994" stroke-width="1.3" opacity=".7"/>'
def panel(i,x,y):
    y0,y1,w,dp=G[i][2];d=lens(yy(y0),yy(y1),w,10+i)
    g=f'<g transform="translate({x} {y}) scale({K2})"><clipPath id="pp{i}"><rect width="181" height="248" rx="8"/></clipPath><clipPath id="wd{i}"><path d="{d}"/></clipPath><g clip-path="url(#pp{i})"><use href="#fskin"/>{labia}'
    if dp is None:
        g+=f'<path d="{d}" fill="#C9605A" stroke="#7A2420" stroke-width="1.6" stroke-linejoin="round"/><path d="{lens(yy(y0)+6,yy(y1)-8,5,40)}" fill="#8E2B28"/>'
    else:
        g+=f'<g clip-path="url(#wd{i})"><use href="#fdeep"/><path d="{d}" fill="none" stroke="#5A1512" stroke-width="9" opacity=".5" filter="url(#b3)"/></g>'
        f=lens(yy(y0)+5,yy(dp),max(8,w*.3),30+i,skew=.6)
        g+=f'<path d="{f}" fill="#5E1513" stroke="#3E0D0C" stroke-width=".8" stroke-linejoin="round"/><path d="{lens(yy(y0)+10,yy(dp)-3,max(4,w*.12),50+i,skew=.6)}" fill="#A02C28"/>'
        g+=f'<path d="{d}" fill="none" stroke="#7A2420" stroke-width="1.4" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#F6C9B6" stroke-width="1.2" stroke-linejoin="round" transform="translate(0 0) scale(1)" opacity=".0"/>'
    return g+f'</g><rect width="181" height="248" rx="8" fill="none" stroke="{RULE}" stroke-width="1.5"/></g>'
def cap(i,x,y):
    s=T(x+PWd/2,y+PHt+30,G[i][0],18.5,650,TEXT,'middle')
    for j,l in enumerate(G[i][1]): s+=T(x+PWd/2,y+PHt+53+j*20,l,15,400,SUB,'middle')
    return s
Y1=118;Y2=Y1+PHt+136;X=[40+i*(PWd+(1120-4*PWd)/3) for i in range(4)]
AW=400*k
body=f'<g transform="translate(40 {Y1}) scale({k})"><clipPath id="pa"><rect width="400" height="370" rx="12"/></clipPath><g clip-path="url(#pa)">{embed("fem-anat.webp",0,0,400,370)}</g><rect width="400" height="370" rx="12" fill="none" stroke="{RULE}" stroke-width="2.2"/></g>'
A=lambda x,y:(round(40+(x-265)*k,1),round(Y1+(y-470)*k,1))
lx=40+AW+22
body+=lab(lx,Y1+34,*A(476,520),['Vagina'])+lab(lx,Y1+82,*A(540,560),['Bulbospongiosus'])+lab(lx,Y1+130,*A(600,612),['Transverse perineal','muscle'])+lab(lx,Y1+200,*A(513,700),['External anal','sphincter (EAS)'])+lab(lx,Y1+268,*A(494,746),['Internal anal','sphincter (IAS)'])+lab(lx,Y1+332,*A(470,770),['Anorectal','epithelium'])
body+=T(40+AW/2,Y1+PHt+30,'Skin removed',18.5,650,TEXT,'middle')+T(40+AW/2,Y1+PHt+53,'Perineum viewed from below, vagina at the top.',15,400,SUB,'middle')
body+=embed('fem-skin.webp',0,0,270,370).replace('<image ','<image id="fskin" ').join(['<g display="none">','</g>']) if 0 else ''
P2=lambda x,y:(round(X[0]+(x-375)*K2,1),round(Y2+(y-520)*K2,1))
for i,(x,y) in enumerate([(X[2],Y1),(X[3],Y1),(X[0],Y2),(X[1],Y2),(X[2],Y2),(X[3],Y2)]): body+=panel(i,x,y)+cap(i,x,y)
tag=lambda tx,ty,px,py,t:f'<path d="M{tx-4},{ty-5} L{px},{py}" stroke="#fff" stroke-width="3"/><path d="M{tx-4},{ty-5} L{px},{py}" stroke="{TEXT}" stroke-width="1"/><circle cx="{px}" cy="{py}" r="2.4" fill="{TEXT}" stroke="#fff" stroke-width=".8"/>'+T(tx,ty,t,14,650,TEXT)
body+=tag(X[0]+PWd-44,Y2+PHt-96,*P2(505,690),'EAS')+tag(X[0]+PWd-44,Y2+PHt-60,*P2(489,712),'IAS')
body+=f'<path d="M40,{Y2-34}H{X[2]+PWd}" stroke="{INK}" stroke-width="1.2"/><path d="M40,{Y2-34}v10M{X[2]+PWd},{Y2-34}v10" stroke="{INK}" stroke-width="1.2"/>'+T(40,Y2-44,'Third degree: anal sphincter complex torn',16.5,650,TEXT)
defs=f'<filter id="b3"><feGaussianBlur stdDeviation="3"/></filter>'+embed('fem-skin.webp',0,0,181,248).replace('<image ','<image id="fskin" ')+embed('fem-deep.webp',0,0,181,248).replace('<image ','<image id="fdeep" ')
H=int(Y2+PHt+128)
body+=T(40,H-22,'Third and fourth degree tears are obstetric anal sphincter injuries (OASIS). Skin is drawn translucent in the tear panels.',15,400,SUB)
pathlib.Path('oasis-grades.svg').write_text(page(H,'Obstetric perineal tears by degree','Sultan classification. Each panel shows the deepest structure torn.',body,defs))
