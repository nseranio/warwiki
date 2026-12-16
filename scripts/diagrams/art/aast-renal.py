import base64,math,random,pathlib
H=pathlib.Path(__file__).parent
IMG='data:image/webp;base64,'+base64.b64encode((H/'kidney-section.webp').read_bytes()).decode()
F="font-family=\"Inter,'Helvetica Neue',Helvetica,Arial,sans-serif\""
def T(x,y,s,size=17,w=400,c='#26201F',a='start'): return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{a}" {F}>{s}</text>'
def poly(p): return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in p)+'Z'
def smooth(p,closed=True):
    n=len(p);s=f'M{p[0][0]:.1f},{p[0][1]:.1f}'
    for i in range(n if closed else n-1):
        g=lambda k:p[k%n] if closed else p[min(max(k,0),n-1)]
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        s+=f' C{b[0]+(c[0]-a[0])/6:.1f},{b[1]+(c[1]-a[1])/6:.1f} {c[0]-(d[0]-b[0])/6:.1f},{c[1]-(d[1]-b[1])/6:.1f} {c[0]:.1f},{c[1]:.1f}'
    return s+('Z' if closed else '')
def resample(p,step):
    o=[p[0]]
    for (x0,y0),(x1,y1) in zip(p,p[1:]):
        n=max(1,int(math.hypot(x1-x0,y1-y0)/step))
        o+=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n) for i in range(1,n+1)]
    return o
def tear(line,w0,w1,seed,step=13,rough=.42):
    """ragged laceration: width w0 at the surface tapering to w1 at depth"""
    r=random.Random(seed);c=resample(line,step);n=len(c);L=[];R=[];L2=[];R2=[]
    wob=0
    for i,(x,y) in enumerate(c):
        a=c[max(0,i-1)];b=c[min(n-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];m=math.hypot(dx,dy) or 1;nx,ny=-dy/m,dx/m
        t=i/(n-1);w=(w0*(1-t)**.75+w1);wob=wob*.5+r.uniform(-1,1)*w*.25
        l=w*(1+r.uniform(-rough,rough))*.5;q=w*(1+r.uniform(-rough,rough))*.5;e=3.5+5*(1-t)+r.uniform(0,4)
        L.append((x+nx*(l+wob),y+ny*(l+wob)));R.append((x-nx*(q-wob),y-ny*(q-wob)))
        L2.append((x+nx*(l+wob+e),y+ny*(l+wob+e)));R2.append((x-nx*(q-wob+e),y-ny*(q-wob+e)))
    tip=c[-1];body=L+[tip]+R[::-1];rim=L2+[tip]+R2[::-1]
    s=f'<path d="{poly(rim)}" fill="#E5B3A6" stroke="#7E3A36" stroke-width="1.6" stroke-linejoin="round"/>'
    s+=f'<path d="{poly(body)}" fill="url(#deep)" stroke="#2E0508" stroke-width="1.4" stroke-linejoin="round"/>'
    inner=[(c[i][0]+r.uniform(-.14,.14)*w0*(1-i/n),c[i][1]+r.uniform(-.14,.14)*w0*(1-i/n)) for i in range(n)]
    s+=f'<path d="{smooth(inner[:max(3,int(n*.8))],False)}" fill="none" stroke="#A3262A" stroke-width="{max(2,w0*.14):.1f}" stroke-linecap="round" opacity=".75"/>'
    for i in range(2,n-2,3):      # side fissures
        x,y=(L if i%2 else R)[i];k=1 if i%2 else -1;ln=r.uniform(8,22)*(1-i/n*.6);a=c[i-1];b=c[i+1];m=math.hypot(b[0]-a[0],b[1]-a[1]) or 1
        nx,ny=-(b[1]-a[1])/m*k,(b[0]-a[0])/m*k;tx,ty=(b[0]-a[0])/m,(b[1]-a[1])/m
        s+=f'<path d="M{x:.1f},{y:.1f} l{nx*ln*.5+tx*4:.1f},{ny*ln*.5+ty*4:.1f} l{nx*ln*.5-tx*2:.1f},{ny*ln*.5-ty*2:.1f}" fill="none" stroke="#4A0D10" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    return s
def clot(p,seed,edge='#4A0B0F',op=1):
    d=smooth(p);i=f'c{seed}'
    r=random.Random(seed);xs=[a for a,_ in p];ys=[b for _,b in p]
    s=f'<clipPath id="{i}"><path d="{d}"/></clipPath><g opacity="{op}"><path d="{d}" fill="url(#clot)" stroke="{edge}" stroke-width="3" stroke-linejoin="round"/><g clip-path="url(#{i})">'
    s+=f'<rect x="{min(xs)-20}" y="{min(ys)-20}" width="{max(xs)-min(xs)+40}" height="{max(ys)-min(ys)+40}" filter="url(#grain)" opacity=".5"/>'
    s+=f'<path d="{d}" fill="none" stroke="#2B0407" stroke-width="22" opacity=".35" filter="url(#soft)"/>'
    return s+'</g></g>'
def gloss(p,w=7,o=.4): return f'<path d="{smooth(p,False)}" fill="none" stroke="#F3B9AE" stroke-width="{w}" stroke-linecap="round" opacity="{o}" filter="url(#soft2)"/>'
def K(x): return f'<g mask="url(#km)">{x}</g>'
def kid(extra=''): return f'<use href="#kid"{extra}/>'
def fascia(dx=0): return f'<path d="{smooth([(520,-42),(330,-18),(205,90),(172,260),(205,360)],False)} " fill="none" stroke="#6F6A68" stroke-width="5" stroke-dasharray="4 15" stroke-linecap="round"/><path d="{smooth([(520,-42),(700,-8),(860,110),(975,290),(1015,500),(990,720),(880,900),(700,1040),(480,1084),(330,1062),(245,1015)],False)}" fill="none" stroke="#6F6A68" stroke-width="5" stroke-dasharray="4 15" stroke-linecap="round"/>'
# ---- I subcapsular hematoma: lens between capsule and cortex on the convex border
g1=fascia()+kid()
outer=[(768,196),(812,236),(848,300),(876,372),(894,450),(901,530),(893,610),(874,690),(846,742)]
innr=[(822,700),(806,640),(790,570),(780,495),(776,420),(772,340),(766,262)]
g1+=clot(outer+innr,11)+f'<path d="{smooth(outer,False)}" fill="none" stroke="#E8A092" stroke-width="9" stroke-linecap="round"/><path d="{smooth([(x+5,y-1) for x,y in outer],False)}" fill="none" stroke="#8C3E38" stroke-width="2.4"/>'+gloss([(848,360),(864,440),(868,520)])
# contusion in the lower pole cortex
g1+='<ellipse cx="640" cy="852" rx="74" ry="40" transform="rotate(-32 640 852)" fill="url(#bruise)"/>'
# ---- II perirenal hematoma + shallow tear
peri=[(742,118),(800,140),(862,190),(915,262),(955,350),(978,450),(984,550),(972,650),(942,735),(898,800),(846,846),(800,850),(800,760),(820,600),(820,400),(780,240)]
g2=fascia()+clot(peri,12)+gloss([(930,345),(952,440),(957,530)],8,.35)+kid()+K(tear([(950,500),(915,498),(880,492),(832,500)],50,5,21,9))
# ---- III deeper tear, collecting system spared
g3=fascia()+kid()+K(tear([(960,596),(916,590),(860,584),(800,566),(742,572),(690,562),(640,560)],60,6,31))
# ---- IV tear into the calyx with urine leak
leak=[(880,430),(925,400),(958,440),(982,520),(990,610),(975,700),(940,778),(890,832),(842,850),(830,790),(840,600)]
g4=fascia()
g4+=f'<path d="{smooth(leak)}" fill="url(#urine)" stroke="#B98A1E" stroke-width="3"/>'+gloss([(945,470),(962,540),(966,610)],8,.8).replace('#F3B9AE','#FFFDF0')
g4+=kid()+K(tear([(960,604),(916,600),(860,588),(800,570),(742,574),(690,563),(640,562),(585,560),(528,556)],62,15,41))
g4+=f'<path d="{smooth([(505,552),(560,560),(620,562),(690,566),(745,575),(800,572),(860,592),(930,612)],False)}" fill="none" stroke="#E3B43C" stroke-width="12" stroke-linecap="round" opacity=".95"/><path d="{smooth([(505,549),(560,557),(620,559),(690,563),(745,572),(800,569),(860,589),(930,608)],False)}" fill="none" stroke="#FFF1B0" stroke-width="3" stroke-linecap="round"/>'
# ---- V shattered kidney: fragments pulled apart over clot, hilum avulsed, devascularised tone
r=random.Random(5)
def crack(a,b,amp=16,n=12):
    o=[]
    for i in range(n+1):
        t=i/n;k=0 if i in(0,n) else r.uniform(-amp,amp);dx,dy=b[0]-a[0],b[1]-a[1];m=math.hypot(dx,dy);o.append((a[0]+dx*t-dy/m*k,a[1]+dy*t+dx/m*k))
    return o
h1,h2,hl=(575,395),(648,650),(338,470)
c_top=crack(h1,(452,-60),22,14);c_ru=crack(h1,(1010,215),22,14);c_hil=crack(h1,hl,14,8);c_mid=crack(h1,h2,20,9)
c_r=crack(h2,(1060,610),22,13);c_br=crack(h2,(800,1140),20,13);c_bl=crack(h2,(270,1010),24,14)
fr=[(c_hil[::-1]+c_top+[(60,-60),(60,470)],(-20,-16,-3)),(c_top[::-1]+c_ru+[(1010,-60)],(14,-26,2)),
(c_ru[::-1]+c_mid+c_r+[(1200,610),(1200,215)],(30,0,2)),(c_r[::-1]+c_br+[(1200,1140),(1200,610)],(26,26,-3)),
(c_br[::-1]+c_bl+[(270,1200),(800,1200)],(-2,32,2)),(c_bl[::-1]+c_mid[::-1]+c_hil+[(40,470),(40,1010)],(-18,12,-2))]
bl=[(400,-12),(520,-24),(690,14),(840,124),(945,290),(985,480),(968,690),(872,872),(700,1010),(480,1052),(330,1030),(250,950),(222,800),(250,640),(310,520),(300,420),(228,300),(222,160),(296,50)]
g5=clot(bl,15,op=.97)
g5+='<g transform="translate(-30 10)"><g clip-path="url(#hil)"><use href="#kid"/></g></g>'
for k,(p,(dx,dy,ro)) in enumerate(fr):
    g5+=f'<g transform="translate({dx} {dy}) rotate({ro} 600 505)"><clipPath id="f{k}"><path d="{poly(p)}"/></clipPath><g clip-path="url(#f{k})"><g clip-path="url(#nohil)"><use href="#kid" filter="url(#dusk)"/><g mask="url(#km)"><path d="{poly(p)}" fill="none" stroke="#2E0508" stroke-width="17" opacity=".8"/><path d="{poly(p)}" fill="none" stroke="#D3A79A" stroke-width="5.5"/></g></g></g></g>'
g5+=fascia()
PAN=[('I',g1,['Contusion or subcapsular','hematoma']),('II',g2,['Laceration 1 cm or less,','perirenal hematoma']),('III',g3,['Laceration over 1 cm,','collecting system spared']),('IV',g4,['Laceration into the collecting','system with urine leak']),('V',g5,['Shattered kidney or hilar','avulsion, devascularized'])]
S=.335;pos=[(62,110),(442,110),(822,110),(62,590),(442,590)]
body=''
for (n,g,d),(x,y) in zip(PAN,pos):
    body+=f'<g transform="translate({x-18} {y+22}) scale({S})">{g}</g>'
    body+=T(x+4,y+424,'Grade '+n,20,700,'#185FA5')+T(x+4,y+448,d[0],16)+T(x+4,y+468,d[1],16)
# key
kx,ky=850,660;it=[('Collecting system','<rect x="-13" y="-9" width="26" height="18" rx="5" fill="#F6D3A0" stroke="#B88A50" stroke-width="1.3"/>'),
('Hematoma','<rect x="-13" y="-9" width="26" height="18" rx="8" fill="url(#clot)" stroke="#4A0B0F" stroke-width="1.3"/>'),
('Laceration','<path d="M-14,-6 L-4,-3 L4,-4 L14,0 L4,3 L-4,4 L-14,7Z" fill="url(#deep)" stroke="#E5B3A6" stroke-width="2"/>'),
('Urine leak','<rect x="-13" y="-9" width="26" height="18" rx="8" fill="url(#urine)" stroke="#B98A1E" stroke-width="1.3"/>'),
('Gerota’s fascia','<path d="M-14,0H14" stroke="#6F6A68" stroke-width="2" stroke-dasharray="1.6 5" stroke-linecap="round"/>')]
body+=T(kx-16,ky-30,'Key',17,650)
for i,(l,s) in enumerate(it): body+=f'<g transform="translate({kx} {ky+i*36})">{s}</g>'+T(kx+30,ky+i*36+6,l,16)
defs=f'''<defs><image id="kid" href="{IMG}" width="1020" height="1129"/>
<linearGradient id="deep" x1="1" x2="0"><stop offset="0" stop-color="#7C161B"/><stop offset=".5" stop-color="#4A090D"/><stop offset="1" stop-color="#2A0306"/></linearGradient>
<linearGradient id="clot" x1=".1" x2=".9" y1="0" y2="1"><stop offset="0" stop-color="#A02A2C"/><stop offset=".5" stop-color="#7A1519"/><stop offset="1" stop-color="#560C11"/></linearGradient>
<radialGradient id="bruise"><stop offset="0" stop-color="#4B0E1C" stop-opacity=".85"/><stop offset=".6" stop-color="#5E1526" stop-opacity=".5"/><stop offset="1" stop-color="#5E1526" stop-opacity="0"/></radialGradient>
<linearGradient id="urine" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#FBE9A0"/><stop offset="1" stop-color="#E9BC45"/></linearGradient>
<filter id="soft"><feGaussianBlur stdDeviation="9"/></filter><filter id="soft2" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.6"/></filter>
<filter id="grain" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".022 .03" numOctaves="4" seed="7"/><feColorMatrix values="0 0 0 0 .2  0 0 0 0 .02  0 0 0 0 .04  1.9 0 0 0 -.75"/></filter>
<filter id="dusk" color-interpolation-filters="sRGB"><feColorMatrix values=".52 .24 .06 0 -.02  .24 .46 .06 0 -.04  .22 .26 .28 0 -.04  0 0 0 1 0"/></filter>
<filter id="wht"><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 1 0"/></filter><mask id="km" maskUnits="userSpaceOnUse" x="-60" y="-60" width="1300" height="1400"><use href="#kid" filter="url(#wht)"/></mask><clipPath id="hil"><path d="M-40,330 L230,330 L300,400 L322,440 L300,470 L318,500 L296,530 L316,566 L288,600 L296,628 L258,634 L236,680 L218,745 L206,850 L200,1200 L-40,1200Z"/></clipPath>
<clipPath id="nohil"><path d="M300,-100 L1300,-100 L1300,1300 L228,1300 L231,850 L233,745 L244,684 L268,640 L318,640 L360,600 L352,560 L374,530 L352,498 L372,470 L352,440 L366,400 L270,330 L200,200 L240,60Z"/></clipPath></defs>'''
W,Hh=1200,1080
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" role="img">{defs}<rect width="{W}" height="{Hh}" fill="#fff"/>
{T(44,50,'AAST renal injury scale (2018)',27,700)}{T(44,80,'Representative injury patterns. Consult the full 2018 scale for vascular and bleeding criteria.',16.5,400,'#554B49')}{body}</svg>'''
(H/'scenes/aast-renal.svg').write_text(svg)
