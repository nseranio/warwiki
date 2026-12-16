from up import *
M=440;Yb=650
defs='''<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="18"/></filter>
<filter id="soft3" x="-20%" y="-10%" width="140%" height="120%"><feGaussianBlur stdDeviation="9"/></filter><linearGradient id="vfade" gradientUnits="userSpaceOnUse" x1="0" y1="780" x2="0" y2="862"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><linearGradient id="psoas" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E7B5A6"/><stop offset=".5" stop-color="#F1CBBE"/><stop offset="1" stop-color="#E7B5A6"/></linearGradient>'''
bg=f'<path d="M150,120 C330,96 560,96 740,120 C770,330 760,640 700,960 L190,960 C120,640 120,330 150,120Z" fill="#FBEADF" filter="url(#soft)" opacity=".85"/>'
# psoas muscles, faint, behind everything
bg+=f'<g opacity=".45" filter="url(#soft3)"><path d="M{M-58},130 C{M-70},300 {M-120},520 {M-190},760 L{M-120},780 C{M-70},560 {M-24},330 {M-18},130Z" fill="url(#psoas)"/><path d="M{M+58},130 C{M+70},300 {M+120},520 {M+190},760 L{M+120},780 C{M+70},560 {M+24},330 {M+18},130Z" fill="url(#psoas)"/></g>'
# vessels
IV,AO=M-30,M+30
ivc=f'M{IV},112 L{IV},590';civr=f'M{IV},590 C{IV-6},640 {M-80},690 {M-128},770 L{M-176},850';civl=f'M{IV},590 C{IV+30},640 {M+70},680 {M+120},772 L{M+168},850'
aor=f'M{AO},112 L{AO},556';ciar=f'M{AO},556 C{AO-12},610 {M-70},660 {M-148},752 L{M-208},850';cial=f'M{AO},556 C{AO+10},610 {M+78},660 {M+146},752 L{M+206},850'
rra=f'M{AO},292 C{M-40},300 {M-110},286 {M-190},292';lra=f'M{AO},284 C{M+80},292 {M+120},276 {M+190},276'
rrv=f'M{IV},282 C{M-70},284 {M-120},272 {M-190},278';lrv=f'M{IV+4},268 C{M+40},262 {M+110},262 {M+190},258'
V=tubes([(rra,13,'artery')],'butt')
V+=tubes([(civr,30,'vein'),(civl,30,'vein'),(ivc,44,'vein'),(rrv,19,'vein')],'butt')
V+=tubes([(ciar,24,'artery'),(cial,24,'artery'),(aor,38,'artery'),(lra,13,'artery')],'butt')+fills([(aor,38,'artery')],'butt')
V+=tubes([(lrv,19,'vein')],'butt')+fills([(ivc,44,'vein')],'butt')
# cut ends of the great vessels at the top
V+=f'<ellipse cx="{IV}" cy="112" rx="23.3" ry="7" fill="#3C5380" stroke="{INK}" stroke-width="1.3"/><ellipse cx="{AO}" cy="112" rx="20.3" ry="6.2" fill="#7E2F2B" stroke="{INK}" stroke-width="1.3"/>'
KS=.62
kid=embed('kidney-right.webp',M-300,150,round(270*KS,1),round(483*KS,1),'filter="url(#sh)"')+embed('kidney-left.webp',M+133,135,round(270*KS,1),round(483*KS,1),'filter="url(#sh)"')
kr=lambda x,y:(M-300+x*KS,150+y*KS); kl=lambda x,y:(M+133+(270-x)*KS,135+y*KS)
bx=M-110;BS=.30
blad=embed('bladder.webp',bx,Yb,round(744*BS,1),round(1037*BS,1),'filter="url(#sh)"')
stubR=(bx+20,Yb+84);stubL=(bx+744*BS-20,Yb+84)
# recipient (right) ureter
a=kr(240,296);b=kr(259,474)
rec=bez(a,(a[0]+9,a[1]+40),(b[0]-2,b[1]-50),b,16)+bez(b,(b[0]+5,b[1]+50),(M-128,560),(M-118,598),24)[1:]+bez((M-118,598),(M-112,632),(stubR[0]-14,Yb+30),stubR,14)[1:]
# donor (left) ureter crossing in front of the great vessels
a=kl(240,296);b=kl(259,474)
AN=along(rec,.585)
don=bez(a,(a[0]-9,a[1]+40),(b[0]+2,b[1]-50),b,16)+bez(b,(b[0]-10,b[1]+70),(M+96,486),(M+30,503),30)[1:]+bez((M+30,503),(M-30,514),(AN[0]+60,AN[1]-22),(AN[0]+5,AN[1]+2),30)[1:]
# distal donor ureter left in place
sick=bez((M+134,556),(M+130,600),(stubL[0]+16,Yb+20),stubL,24)
U=tubes([(pl(sick),11,'sick')])
lig=sick[0];U+=f'<path d="M{lig[0]-9},{lig[1]+5} L{lig[0]+9},{lig[1]+3}" stroke="#1F5F9E" stroke-width="2.4" stroke-linecap="round"/><path d="M{lig[0]+7},{lig[1]+3} l7,-6 M{lig[0]+7},{lig[1]+3} l8,3" stroke="#1F5F9E" stroke-width="1.4" stroke-linecap="round"/>'
U+=tubes([(pl(rec),11,'ureter')])+tubes([(pl(don),11,'ureter')])
# anastomosis: hide the donor's end outline inside the recipient, add sutures
U+=f'<clipPath id="ca"><circle cx="{AN[0]:.1f}" cy="{AN[1]:.1f}" r="7"/></clipPath><g clip-path="url(#ca)">{fills([(pl(rec),11,"ureter")])}</g>'
ring=[(AN[0]+6.5+3*math.cos(t),AN[1]+9*math.sin(t)-2) for t in [i/12*2*math.pi for i in range(13)]]
U+=sutures(ring,7,5,w=1.3,t0=0,t1=.86)
body=bg+f'<mask id="vm"><rect y="113" width="1200" height="800" fill="url(#vfade)"/></mask><g mask="url(#vm)">{V}</g>'+kid+U+blad
L=''
L+=lab(120,136,IV-18,150,['Inferior','vena cava'],a='end')
L+=lab(120,268,M-292,300,['Right kidney'],a='end')
x,y,_=along(rec,.38);L+=lab(120,452,x-5,y,['Recipient','ureter'],['healthy'],a='end',blue=True)
L+=lab(120,594,AN[0]+2,AN[1]+10,['End-to-side','anastomosis'],a='end',blue=True)
L+=lab(120,800,bx+40,Yb+150,['Bladder'],a='end')
L+=lab(800,136,AO+16,150,['Aorta'])
L+=lab(800,230,M+290,270,['Left kidney'])
x,y,_=along(don,.52);L+=lab(800,372,x+4,y-3,['Donor ureter'],['crosses the midline in a gentle','curve, without tension or kinking'],blue=True)
L+=lab(800,500,AO+6,560,['Aortic bifurcation'])
x,y,_=along(sick,.3);L+=lab(800,574,x+5,y,['Diseased distal ureter'],['excluded'])
# inset: the anastomosis enlarged
ix,iy=800,668
I=f'<g transform="translate({ix} {iy})"><clipPath id="ci"><rect width="360" height="270" rx="10"/></clipPath><g clip-path="url(#ci)"><rect width="360" height="270" fill="#FDF4EC"/>'
r=bez((96,-20),(92,60),(100,180),(96,300),40)
d=bez((380,96),(300,100),(210,112),(124,146),40)
I+=tubes([(pl(d),50,'ureter')],'butt')+tubes([(pl(r),54,'ureter')],'butt')
# adventitial vessels
for P in (bez((80,-10),(74,60),(86,150),(78,290)),bez((112,-10),(118,40),(108,70),(114,96)),bez((114,176),(120,210),(108,250),(114,290))): I+=f'<path d="{pl(P)}" fill="none" stroke="#B4514B" stroke-width="1.3" opacity=".7"/>'
for P in (bez((370,82),(300,84),(220,92),(150,116)),): I+=f'<path d="{pl(P)}" fill="none" stroke="#B4514B" stroke-width="1.3" opacity=".7"/>'
# stoma: opened recipient wall joined to the spatulated donor end
st=[(121+10*math.cos(t)*1.0,146+44*math.sin(t)) for t in [i/40*2*math.pi for i in range(41)]]
I+=f'<path d="{pl(st,True)}" fill="#7A3B33" stroke="{INK}" stroke-width="1.2"/><path d="{pl([(121+5*math.cos(t),148+34*math.sin(t)) for t in [i/40*2*math.pi for i in range(41)]],True)}" fill="#4E241F" opacity=".7"/>'
I+=sutures(st,15,9,w=1.8,t0=0,t1=.935)
I+=f'</g><rect width="360" height="270" rx="10" fill="none" stroke="{RULE}" stroke-width="1.4"/>'
I+=T(12,-10,'Anastomosis, enlarged',15,650,SUB)
I+=T(160,222,'Recipient ureter:',13.5,600)+T(160,240,'medial ureterotomy,',13.5,400,SUB)+T(160,258,'usually 1.5 to 2 cm',13.5,400,SUB)
I+=T(160,36,'Donor ureter:',13.5,600)+T(160,54,'spatulated end',13.5,400,SUB)
I+='</g>'
svg=page(980,'Transureteroureterostomy','Anterior view. The donor ureter crosses the retroperitoneum to an end-to-side anastomosis with the healthy recipient ureter.',body+L+I,defs+UDEFS)
open('tuu.svg','w').write(svg)
