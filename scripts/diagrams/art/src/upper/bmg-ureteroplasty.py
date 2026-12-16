from up import *
import random
CX=[128,410,692,974];Y0,Y1=150,610
def wf(t,rep=False):
    w=50-8*t+7*math.exp(-((t-.24)/.11)**2)
    return w*(1-(.10 if rep else .56)*math.exp(-((t-.5)/.115)**2))
def outline(cx,rep=False,n=70):
    L=[];R=[]
    for i in range(n+1):
        t=i/n;y=Y0+(Y1-Y0)*t;w=wf(t,rep)/2;L.append((cx-w,y));R.append((cx+w,y))
    return L,R
defs=UDEFS+'''<filter id="b1" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter><filter id="b2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter>
<radialGradient id="lob" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#FDF0BC"/><stop offset=".6" stop-color="#F5DA8A"/><stop offset="1" stop-color="#E6BF62"/></radialGradient>
<linearGradient id="lum" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7C352F"/><stop offset=".5" stop-color="#B8625A"/><stop offset="1" stop-color="#8A3F38"/></linearGradient>
<linearGradient id="graft" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E79C97"/><stop offset=".4" stop-color="#F8C9C3"/><stop offset="1" stop-color="#DB8B86"/></linearGradient>
<radialGradient id="wallr" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#F1C7AC"/><stop offset="1" stop-color="#C98F72"/></radialGradient>
<radialGradient id="scarr" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#F6EEE6"/><stop offset="1" stop-color="#D8C8BA"/></radialGradient>'''
for i,cx in enumerate(CX):
    defs+=f'<linearGradient id="ur{i}" gradientUnits="userSpaceOnUse" x1="{cx-30}" y1="0" x2="{cx+30}" y2="0"><stop offset="0" stop-color="#B07A5D"/><stop offset=".3" stop-color="#EDC2A3"/><stop offset=".45" stop-color="#F6D6BE"/><stop offset=".78" stop-color="#D9A383"/><stop offset="1" stop-color="#A66F53"/></linearGradient>'
def ureter(i,rep=False,scar=True,stent=False):
    cx=CX[i];L,R=outline(cx,rep);d=pl(L+R[::-1],True)
    s=f'<g filter="url(#sh)"><path d="{d}" fill="url(#ur{i})" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/></g>'
    s+=f'<clipPath id="uc{i}"><path d="{d}"/></clipPath><g clip-path="url(#uc{i})">'
    if scar:
        ym=(Y0+Y1)/2;s+=f'<ellipse cx="{cx}" cy="{ym}" rx="{34 if rep else 26}" ry="78" fill="#F3ECE4" opacity="{.5 if rep else .92}" filter="url(#b1)"/>'
        rnd=random.Random(5+i)
        for k in range(16 if not rep else 0):
            y=ym-60+rnd.random()*120;x=cx-12+rnd.random()*24;s+=f'<path d="M{x:.1f},{y:.1f} q{rnd.uniform(-4,4):.1f},{rnd.uniform(6,12):.1f} {rnd.uniform(-3,3):.1f},{rnd.uniform(14,24):.1f}" fill="none" stroke="#C9B6A6" stroke-width=".9" opacity=".8"/>'
    # adventitial vessels
    rnd=random.Random(11+i)
    for side,col in ((-1,'#B4514B'),(1,'#5F79A8')):
        P=[]
        for k in range(24):
            t=k/23;y=Y0+(Y1-Y0)*t;w=wf(t,rep)/2;P.append((cx+side*(w-6-2.2*math.sin(t*9+side)),y))
        s+=f'<path d="{pl(P)}" fill="none" stroke="{col}" stroke-width="1.25" opacity=".75"/>'
        for k in range(3,22,3):
            x,y=P[k];s+=f'<path d="M{x:.1f},{y:.1f} q{-side*5:.1f},{6+rnd.random()*4:.1f} {-side*(9+rnd.random()*5):.1f},{16+rnd.random()*8:.1f}" fill="none" stroke="{col}" stroke-width=".8" opacity=".6"/>'
    s+='</g>'
    # cut ends
    for y,t in ((Y0,0),(Y1,1)):
        w=wf(t,rep)/2;s+=f'<ellipse cx="{cx}" cy="{y}" rx="{w:.1f}" ry="7.5" fill="#E8B79B" stroke="{INK}" stroke-width="1.4"/><ellipse cx="{cx}" cy="{y}" rx="{w*.52:.1f}" ry="3.6" fill="#7C352F" stroke="{INK}" stroke-width=".9"/>'
    return s
def lens(cx,t0,t1,hw,waist=0,n=40):
    L=[];R=[]
    for k in range(n+1):
        u=k/n;y=Y0+(Y1-Y0)*(t0+(t1-t0)*u);h=hw*math.sin(math.pi*u)**.62*(1-waist*math.exp(-((u-.5)/.2)**2));L.append((cx-h,y));R.append((cx+h,y))
    return L,R
def stent_end(cx,y,up):
    # the stent leaving the cut end of the ureter segment
    sg=-1 if up else 1
    d=f'M{cx},{y} L{cx},{y+sg*26}'
    return tubes([(d,7,'stent')])
def lb(tx,ty,px,py,lines,sub=(),blue=False,a='start'):
    ex=tx+(-8 if a=='start' else 8);c=BLUE if blue else TEXT
    s=f'<path d="M{ex},{ty-5} L{px},{py}" stroke="#fff" stroke-width="3.4"/><path d="M{ex},{ty-5} L{px},{py}" stroke="{TEXT}" stroke-width="1.1"/><circle cx="{px}" cy="{py}" r="2.6" fill="{TEXT}" stroke="#fff" stroke-width="1"/>'
    for k,l in enumerate(lines): s+=T(tx,ty+k*20,l,16,650 if blue else 450,c,a)
    for k,l in enumerate(sub): s+=T(tx,ty+len(lines)*20+k*18-1,l,14,400,SUB,a)
    return s
ym=(Y0+Y1)/2
B=''
# 1 stricture
B+=ureter(0)
B+=lb(196,ym-64,CX[0]+8,ym-10,['Stricture'],blue=True)+lb(196,Y0+70,CX[0]+19,Y0+86,['Adventitia','and vessels'],['preserved'])
# 2 ureterotomy
B+=ureter(1)
L,R=lens(CX[1],.27,.73,10.5,.42);d=pl(L+R[::-1],True)
B+=f'<path d="{d}" fill="url(#lum)" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>'
Li,Ri=lens(CX[1],.3,.7,4,.5);B+=f'<path d="{pl(Li+Ri[::-1],True)}" fill="#5B2420" opacity=".75"/>'
B+=f'<path d="{pl(offset(L,-1.8))}" fill="none" stroke="#F7DDD0" stroke-width="2" opacity=".9"/><path d="{pl(offset(R,1.8))}" fill="none" stroke="#F7DDD0" stroke-width="2" opacity=".9"/>'
B+=lb(478,ym-64,CX[1]+7,ym-30,['Longitudinal','ureterotomy'],['ureter not transected'],blue=True)+lb(478,ym+92,CX[1]+4,Y0+(Y1-Y0)*.70,['Healthy lumen','at both ends'])
# 3 graft and stent
B+=stent_end(CX[2],Y0,True)+stent_end(CX[2],Y1,False)+ureter(2,rep=True)
L,R=lens(CX[2],.27,.73,15.5);d=pl(L+R[::-1],True)
B+=f'<g filter="url(#sh)"><path d="{d}" fill="url(#graft)" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/></g>'
rnd=random.Random(3)
for k in range(46):
    u=rnd.uniform(.1,.9);y=Y0+(Y1-Y0)*(.27+.46*u);h=15.5*math.sin(math.pi*u)**.62-4;x=CX[2]+rnd.uniform(-h,h);B+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r=".8" fill="#C9736E" opacity=".55"/>'
B+=sutures(L,13,7.5)+sutures(R,13,7.5)
B+=lb(760,ym-64,CX[2]+9,ym-26,['Buccal mucosa','graft'],['onlay, mucosa facing','the lumen'],blue=True)+lb(760,Y1-56,CX[2]+4,Y1+20,['Double-J stent'])
# 4 wrap
B+=stent_end(CX[3],Y0,True)+stent_end(CX[3],Y1,False)+ureter(3,rep=True)
rnd=random.Random(21);lob=[]
for k in range(150):
    t=rnd.uniform(.2,.8);y=Y0+(Y1-Y0)*t;sp=46*math.sin(math.pi*(t-.2)/.6)**.5+8;x=CX[3]+rnd.uniform(-sp,sp)+ (10 if t>.5 else 0);lob.append((x,y,rnd.uniform(6,13)))
# pedicle of omentum coming from the right
for k in range(46):
    u=k/45;x=CX[3]+40+u*150;y=ym+40+u*70+rnd.uniform(-16,16)*(1-.3*u);lob.append((x,y,rnd.uniform(8,13)))
W=f'<g filter="url(#sh)">'+''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r+1.3:.1f}" fill="{INK}"/>' for x,y,r in lob)+''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#lob)" stroke="#CFA24A" stroke-opacity=".45" stroke-width=".7"/>' for x,y,r in lob)+'</g>'
for k in range(60):
    x,y,r=rnd.choice(lob);W+=f'<path d="M{x-r*.5:.1f},{y+r*.2:.1f} q{r*.5:.1f},{r*.5:.1f} {r:.1f},{-r*.1:.1f}" fill="none" stroke="#C99A3E" stroke-width=".8" opacity=".7"/>'
ves=bez((CX[3]+200,ym+118),(CX[3]+120,ym+70),(CX[3]+40,ym+60),(CX[3]+6,ym-20))
W+=f'<path d="{pl(ves)}" fill="none" stroke="#B4514B" stroke-width="2" opacity=".85"/><path d="{pl(offset(ves,5))}" fill="none" stroke="#5F79A8" stroke-width="2" opacity=".8"/>'
for t,dx,dy in ((.5,-8,-30),(.65,-22,-24),(.8,-18,22),(.9,14,-26),(.72,10,30)):
    x,y,_=along(ves,t);W+=f'<path d="M{x:.1f},{y:.1f} q{dx*.3:.1f},{dy*.7:.1f} {dx:.1f},{dy:.1f}" fill="none" stroke="#B4514B" stroke-width="1.1" opacity=".75"/>'
B+=f'<clipPath id="wc"><rect x="{CX[3]-90}" y="{Y0}" width="{1172-CX[3]+90}" height="{Y1-Y0}"/></clipPath><g clip-path="url(#wc)">{W}</g><linearGradient id="fadeR" gradientUnits="userSpaceOnUse" x1="1090" y1="0" x2="1168" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><rect x="1090" y="{ym+40}" width="90" height="200" fill="url(#fadeR)"/>'
B+=lb(CX[3]+78,ym-98,CX[3]+34,ym-40,['Omentum or','perinephric fat'],['vascular bed for','the free graft'],blue=True)
# step titles
for i,(n,t) in enumerate(((1,'Stricture'),(2,'Ureterotomy'),(3,'Graft onlay over a stent'),(4,'Omental or fat wrap'))): B+=T(CX[i]-60,Y1+62,f'{n}. {t}',18,650)
# cross-sections
YC=812;B+=f'<path d="M40,{Y1+92}H1160" stroke="{RULE}"/>'+T(40,Y1+122,'Cross-sections at the level of the repair, anterior surface up',16.5,650,SUB)
def ring(cx,cy,r0,r1,a0,a1,n=60):
    P=[(cx+r1*math.cos(math.radians(a0+(a1-a0)*k/n)),cy+r1*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n+1)]
    Q=[(cx+r0*math.cos(math.radians(a1-(a1-a0)*k/n)),cy+r0*math.sin(math.radians(a1-(a1-a0)*k/n))) for k in range(n+1)]
    return pl(P+Q,True)
def star(cx,cy,r,amp,k=6,rot=0,n=72):
    return pl([(cx+(r+amp*math.cos(k*2*math.pi*j/n))*math.cos(2*math.pi*j/n+rot),cy+(r+amp*math.cos(k*2*math.pi*j/n))*math.sin(2*math.pi*j/n+rot)) for j in range(n)],True)
def xs(i,kind):
    cx=CX[i]+6;cy=YC;s='<g filter="url(#sh)">'
    R={1:40,2:42,3:44,4:44}[kind];rin={1:7,2:22,3:26,4:26}[kind]
    if kind==4:
        rnd=random.Random(8);lo=[]
        for k in range(90):
            a=k/90*2*math.pi*3+rnd.uniform(-.1,.1);rr=R+9+(k%3)*7+rnd.uniform(-2,2);lo.append((cx+rr*math.cos(a),cy+rr*math.sin(a),rnd.uniform(6,10)))
        s+=''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r+1.1:.1f}" fill="{INK}"/>' for x,y,r in lo)+''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#lob)" stroke="#CFA24A" stroke-opacity=".45" stroke-width=".7"/>' for x,y,r in lo)
        for k in range(7):
            a=k*.9+.3;s+=f'<circle cx="{cx+(R+17)*math.cos(a):.1f}" cy="{cy+(R+17)*math.sin(a):.1f}" r="2.2" fill="#B4514B" stroke="{INK}" stroke-width=".5"/>'
    gap=0 if kind==1 else (24 if kind==2 else 38)
    a0,a1=-90+gap,270-gap
    if kind==1:
        s+=f'<circle cx="{cx}" cy="{cy}" r="{R+4}" fill="#EFD3BF" stroke="{INK}" stroke-width="1.2"/><circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#wallr)" stroke="{INK}" stroke-width="1"/>'
        s+=f'<circle cx="{cx}" cy="{cy}" r="{R-12}" fill="url(#scarr)" stroke="#B9A796" stroke-width=".8" stroke-dasharray="2 2"/><circle cx="{cx}" cy="{cy}" r="{rin+4}" fill="#E7A29A" stroke="{INK}" stroke-width=".9"/><path d="{star(cx,cy,4,1.8,5)}" fill="#FBF1EC" stroke="{INK}" stroke-width=".8"/>'
    else:
        s+=f'<path d="{ring(cx,cy,rin,R+4,a0,a1)}" fill="#EFD3BF" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
        s+=f'<path d="{ring(cx,cy,rin,R,a0,a1)}" fill="url(#wallr)" stroke="{INK}" stroke-width="1" stroke-linejoin="round"/>'
        s+=f'<path d="{ring(cx,cy,rin+5,R-3,a0+6,a1-6)}" fill="url(#scarr)" opacity=".8"/>'
        s+=f'<path d="{ring(cx,cy,rin,rin+4.5,a0,a1)}" fill="#E7A29A" stroke="{INK}" stroke-width=".9" stroke-linejoin="round"/>'
    if kind>=3:
        g0,g1=-90-gap-2,-90+gap+2
        s+=f'<path d="{ring(cx,cy,rin,rin+11,g0,g1)}" fill="url(#graft)" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/><path d="{ring(cx,cy,rin,rin+3.5,g0+1,g1-1)}" fill="#EDA7A1" opacity=".9"/>'
        for a in (g0+2,g1-2): s+=f'<circle cx="{cx+(rin+8)*math.cos(math.radians(a)):.1f}" cy="{cy+(rin+8)*math.sin(math.radians(a)):.1f}" r="3.2" fill="#1F5F9E" stroke="#fff" stroke-width=".9"/>'
        s+=f'<circle cx="{cx}" cy="{cy+4}" r="12" fill="#8FC0DE" stroke="{INK}" stroke-width="1.2"/><circle cx="{cx}" cy="{cy+4}" r="6" fill="#EAF5FB" stroke="#3F78A4" stroke-width=".9"/>'
    for k in range(5):
        a=math.radians(20+k*38 if kind>1 else 20+k*70);s+=f'<circle cx="{cx+(R+2)*math.cos(a):.1f}" cy="{cy+(R+2)*math.sin(a):.1f}" r="1.5" fill="#B4514B"/>'
    return s+'</g>'
for i in range(4): B+=xs(i,i+1)
cl=[['Scarred wall,','narrow lumen'],['Opened along','the anterior wall'],['Graft closes the','wall over the stent'],['Wrap surrounds','the repair']]
for i in range(4):
    for k,l in enumerate(cl[i]): B+=T(CX[i]+(92 if i==3 else 74),YC-6+k*19,l,14.5,400,'#443B39')
B+=T(40,YC+112,'An anterior (ventral) onlay is shown. The graft may also be placed as a posterior (dorsal) onlay.',15,400,SUB)
svg=page(950,'Buccal mucosa graft ureteroplasty','Onlay repair of a ureteral stricture: longitudinal ureterotomy, graft onlay over a double-J stent, and a vascular wrap.',B,defs)
open('bmg-ureteroplasty.svg','w').write(svg)
