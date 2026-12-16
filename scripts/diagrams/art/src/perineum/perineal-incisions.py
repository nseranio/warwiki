import sys,pathlib;sys.path.insert(0,'..')
import numpy as np
from wstyle import *
exec(open('peri_skin.py').read())
k=.482;PW,PH=664*k,960*k;Y=118;XS=[206,532,858]
MARK='#3F3A8C'
def inc(d): return f'<path d="{d}" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity=".75"/><path d="{d}" fill="none" stroke="{MARK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="15 9"/>'
rng=np.random.default_rng(5)
rug=''
for s_ in (-1,1):
    for j in range(9):
        y=18+j*25+rng.uniform(-5,5);x0=331+s_*(14+rng.uniform(0,10));n=int(3+rng.integers(0,2));x=x0;d=f'M{x:.0f},{y:.0f}'
        wmax=[52,70,92,108,120,124,118,104,78][j]
        for q in range(n):
            dx=s_*rng.uniform(22,34)
            if abs(x+dx-331)>wmax: break
            d+=f' q{dx/2:.0f},{rng.uniform(-9,-3):.0f} {dx:.0f},{rng.uniform(-2,5):.0f}';x+=dx
        rug+=f'<path d="{d}"/>'
SC="M250,-30 C244,6 204,40 186,96 C168,152 190,214 236,240 C270,258 306,254 331,243 C356,254 392,258 426,240 C472,214 494,152 476,96 C458,40 418,6 412,-30Z"
scrotum=f'''<path d="M150,214 C230,268 300,292 331,292 C362,292 432,268 512,214 C440,296 380,318 331,318 C282,318 222,296 150,214Z" fill="#A9705A" opacity=".4" filter="url(#soft)"/>
<path d="{SC}" fill="#EDBFA6" stroke="{INK}" stroke-width="2.2"/><g clip-path="url(#scc)"><ellipse cx="258" cy="140" rx="92" ry="120" fill="url(#scr)"/><ellipse cx="404" cy="140" rx="92" ry="120" fill="url(#scr)"/>
<path d="M331,-30 C326,60 335,150 331,243" fill="none" stroke="#B07B65" stroke-width="7" opacity=".35" filter="url(#soft2)"/><path d="M331,-30 C327,60 334,150 331,243" fill="none" stroke="#A8745F" stroke-width="2.2"/>
<g fill="none" stroke="#C4927C" stroke-width="1.8" stroke-linecap="round" opacity=".75">{rug}</g>
<path d="{SC}" fill="none" stroke="#B5826C" stroke-width="16" opacity=".4" filter="url(#soft2)"/></g><path d="{SC}" fill="none" stroke="{INK}" stroke-width="2.2"/>
<path d="M331,246 C333,300 329,400 331,494" fill="none" stroke="#D3A48F" stroke-width="2" opacity=".8"/>'''
def panel(x,d,first=False):
    g=f'<g transform="translate({x} {Y}) scale({k})"><g clip-path="url(#pc)"><rect width="664" height="960" fill="#FBE1CE"/>'
    g+=(embed('peri-skin.webp',0,0,664,960).replace('<image ','<image id="peri" ') if first else '<use href="#peri"/>')
    return g+scrotum+inc(d)+f'</g><rect width="664" height="960" rx="14" fill="none" stroke="{RULE}" stroke-width="2.4"/></g>'
D=['M331,262 V446','M214,466 C212,340 262,266 331,266 C400,266 450,340 448,466','M331,262 V392 M331,392 C318,436 280,474 214,500 M331,392 C344,436 382,474 448,500']
defs=f'''<clipPath id="pc"><rect width="664" height="960" rx="14"/></clipPath><filter id="soft"><feGaussianBlur stdDeviation="9"/></filter><filter id="soft2"><feGaussianBlur stdDeviation="5"/></filter><clipPath id="scc"><path d="{SC}"/></clipPath>
<radialGradient id="scr" cx=".45" cy=".5" r=".55"><stop offset="0" stop-color="#F9DCCA"/><stop offset="1" stop-color="#EDBFA6" stop-opacity="0"/></radialGradient>'''
body=''.join(panel(x,D[i],i==0) for i,x in enumerate(XS))
P=lambda i,x,y:(round(XS[i]+x*k,1),round(Y+y*k,1))
body+=lab(180,214,*P(0,250,130),['Scrotum'],a='end')+lab(180,330,*P(0,300,360),['Bulbospongiosus'],['over the bulbar','urethra'],a='end')+lab(180,424,*P(0,331,560),['Anus'],a='end')+lab(180,490,*P(0,150,640),['Gluteus','maximus'],a='end')
names=[('Midline vertical','Midline exposure'),('Inverted U','Wider perineal exposure'),('Lambda','Branched exposure')]
for i,(n,s) in enumerate(names):
    cx=XS[i]+PW/2;body+=T(cx,Y+PH+34,n,19,650,TEXT,'middle')+T(cx,Y+PH+58,s,15.5,400,SUB,'middle')
body+=f'<path d="M40,{Y+PH+84}H1160" stroke="{RULE}"/><path d="M40,{Y+PH+112}h34" stroke="{MARK}" stroke-width="5" stroke-dasharray="15 9" stroke-linecap="round"/>'+T(86,Y+PH+118,'Skin incision',15.5,400,SUB)+T(240,Y+PH+118,'Skin is drawn translucent so the superficial perineal muscles show through.',15.5,400,SUB)
H=int(Y+PH+146)
pathlib.Path('perineal-incisions.svg').write_text(page(H,'Perineal skin incisions for bulbar and posterior urethroplasty','Male perineum in lithotomy, viewed from below. Scrotum is anterior (top), anus posterior.',body,defs))
