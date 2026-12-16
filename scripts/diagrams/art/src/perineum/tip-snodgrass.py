import sys,pathlib,math;sys.path.insert(0,'..')
import numpy as np;from PIL import Image
from wstyle import *
from tex import erectile
MARK='#3F3A8C';RAW='#A8332F';SUT='#2B5C9E'
# spongy tissue for the sections
A=erectile(700,460,17,21,1.6,web='#EBB3A2',lac='#B65A50',lac2='#D07A6A');Image.fromarray(A.clip(0,255).astype('uint8')).save('spongy.webp',quality=80)
ink=f'stroke="{INK}" stroke-linejoin="round" stroke-linecap="round"'
GL="M125,20 C97,20 62,68 57,126 C55,150 69,164 92,161 C105,159 114,152 125,152 C136,152 145,159 158,161 C181,164 195,150 193,126 C188,68 153,20 125,20Z"
HOOD="M56,214 C26,188 16,132 40,100 C58,78 86,90 94,118 L156,118 C164,90 192,78 210,100 C234,132 224,188 194,214Z"
SH="M73,156 C71,220 69,290 67,356 L183,356 C181,290 179,220 177,156Z"
def cath(d,w=11): return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w+2.6}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#BFDCEC" stroke-width="{w}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#F4FAFD" stroke-width="{w*.25}" stroke-linecap="round" transform="translate(-2.4 0)"/>'
def stitches(x,y0,y1,n,w=6,c=SUT):
    s=''
    for i in range(n):
        y=y0+(y1-y0)*i/(n-1);s+=f'<path d="M{x-w},{y-2.2} L{x+w},{y+2.2}" stroke="{c}" stroke-width="2" stroke-linecap="round"/>'
    return s
SKIN="M67,356 C69,296 71,246 68,218 C42,198 24,150 44,112 C57,88 82,92 93,118 L157,118 C168,92 193,88 206,112 C226,150 208,198 182,218 C179,246 181,296 183,356Z"
def base(stage):
    g=f'<path d="{SKIN}" fill="url(#skn)" {ink} stroke-width="1.7"/><path d="M50,116 C38,146 46,184 70,206 M200,116 C212,146 204,184 180,206" fill="none" stroke="#C58E7A" stroke-width="1.3" opacity=".7"/><path d="M60,124 C54,146 58,170 72,190 M190,124 C196,146 192,170 178,190" fill="none" stroke="#C58E7A" stroke-width="1" opacity=".5"/>'
    if stage<4: g+=f'<path d="M125,198 C124,250 126,300 125,356" fill="none" stroke="#C9967F" stroke-width="1.6" opacity=".8"/>'
    g+=f'<path d="{GL}" fill="url(#gl)" {ink} stroke-width="1.7"/><path d="M70,120 C74,84 92,52 112,36" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".28"/><path d="M64,140 C74,154 92,154 104,148 M186,140 C176,154 158,154 146,148" fill="none" stroke="#A85F62" stroke-width="1.3" opacity=".7"/>'
    return g
def plate(w,y0=40,y1=196): return f"M{125-w},{y0+6} C{125-w-1},90 {125-w},150 {125-w-1},{y1-8} C{125-w-1},{y1+4} {125+w+1},{y1+4} {125+w+1},{y1-8} C{125+w},150 {125+w+1},90 {125+w},{y0+6} C{125+w-2},{y0-2} {125-w+2},{y0-2} {125-w},{y0+6}Z"
def stage(n):
    g=base(n)
    if n==1:
        g+=f'<path d="{plate(8)}" fill="url(#pl)" stroke="#A9675C" stroke-width="1.1"/><path d="M125,48 V176" stroke="#C98C80" stroke-width="1.4" opacity=".7"/><ellipse cx="125" cy="186" rx="4.4" ry="7" fill="#5E1F22" {ink} stroke-width="1"/>'
        g+=f'<path d="M113,44 C111,96 112,150 110,186 C109,208 141,208 140,186 C138,150 139,96 137,44" fill="none" stroke="{MARK}" stroke-width="2.6" stroke-dasharray="7 5" stroke-linecap="round"/>'
    if n==2:
        for s in (-1,1):   # raw grooves where the glans wings are freed
            g+=f'<path d="M{125+s*13},44 C{125+s*22},92 {125+s*22},146 {125+s*15},192 C{125+s*13},150 {125+s*14},96 {125+s*13},44Z" fill="{RAW}" stroke="#6E1F1E" stroke-width=".9"/>'
        g+=f'<path d="M110,194 C112,210 138,210 140,194" fill="none" stroke="{RAW}" stroke-width="3" stroke-linecap="round"/>'
        g+=f'<path d="{plate(13)}" fill="url(#pl)" stroke="#A9675C" stroke-width="1.1"/>'
        g+=f'<path d="M125,46 C119,90 119,150 125,184 C131,150 131,90 125,46Z" fill="{RAW}" stroke="#6E1F1E" stroke-width=".9"/><path d="M125,52 V178" stroke="#5C1716" stroke-width="1.2"/><ellipse cx="125" cy="188" rx="4.6" ry="6" fill="#5E1F22" {ink} stroke-width="1"/>'
    if n==3:
        for s in (-1,1): g+=f'<path d="M{125+s*13},44 C{125+s*22},92 {125+s*22},146 {125+s*15},192 C{125+s*13},150 {125+s*14},96 {125+s*13},44Z" fill="{RAW}" stroke="#6E1F1E" stroke-width=".9"/>'
        g+=f'<path d="{plate(13,40,118)}" fill="url(#pl)" stroke="#A9675C" stroke-width="1.1"/><path d="M125,46 C120,70 120,96 124,112 L126,112 C130,96 130,70 125,46Z" fill="{RAW}" stroke="#6E1F1E" stroke-width=".8"/>'
        g+=cath('M125,-14 V150',11)
        # closed neourethra below, opening as a V above
        g+=f'<path d="M112,112 C111,100 117,96 125,110 C133,96 139,100 138,112 C140,140 139,170 137,194 C136,206 114,206 113,194 C111,170 110,140 112,112Z" fill="url(#tube)" {ink} stroke-width="1.3"/><path d="M125,112 V198" stroke="#A9675C" stroke-width="1.2"/>'+stitches(125,120,194,8)
    if n==4:
        # ventral shaft skin open, dartos flap laid over the neourethra
        g+=f'<path d="M97,162 C95,220 96,290 95,356 L155,356 C154,290 155,220 153,162Z" fill="#F0D9CF" stroke="#B88B79" stroke-width="1.2"/>'
        g+=f'<path d="M110,150 C108,200 110,280 112,356 L138,356 C140,280 142,200 140,150Z" fill="url(#tube)" stroke="#C59488" stroke-width=".9" opacity=".75"/>'
        FL="M214,150 C204,186 196,206 178,224 C158,246 132,256 108,250 C96,228 94,196 100,160 C116,154 136,152 152,156 C174,160 196,156 214,150Z"
        g+=f'<g clip-path="url(#skc)"><path d="{FL}" fill="#8A5A3A" opacity=".25" transform="translate(2 4)"/><path d="{FL}" fill="url(#dar)" stroke="#9C6B3C" stroke-width="1.3"/>'
        g+='<g fill="none" stroke="#C2463B" stroke-width="1.15" stroke-linecap="round" opacity=".85"><path d="M206,166 C180,180 150,184 108,180"/><path d="M196,190 C172,204 146,214 112,214"/><path d="M178,186 C170,200 160,214 148,232"/><path d="M152,184 C146,172 138,164 130,160"/><path d="M140,212 C132,224 124,234 114,240"/><path d="M168,180 C166,170 162,164 158,160"/></g></g>'+f'<path d="M182,218 C196,206 208,186 212,160" fill="none" {ink} stroke-width="1.7"/>'
        g+=f'<path d="{GL}" fill="url(#gl)" {ink} stroke-width="1.7"/><path d="M70,120 C74,84 92,52 112,36" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".28"/>'
        g+=f'<path d="M125,56 V150" stroke="#8E4D50" stroke-width="1.4"/>'+stitches(125,66,142,6,7)
        g+=f'<path d="M125,24 C120,34 120,46 125,54 C130,46 130,34 125,24Z" fill="#5E1F22" {ink} stroke-width="1"/>'+cath('M125,-14 V44',9)
    return g
PWd=.9;XS=[206,440,674,908];Y=112
names=[('1. Distal hypospadias',['Parallel incisions are marked','along the urethral plate.']),('2. Incise the plate',['A midline incision lets','the plate widen.']),('3. Tubularize over a catheter',['The neourethra is closed','in two layers.']),('4. Cover and close',['Dartos flap over the neourethra.','New meatus at the glans tip.'])]
body=''
for i,x in enumerate(XS):
    body+=f'<g transform="translate({x} {Y}) scale({PWd})"><g clip-path="url(#tp)">{stage(i+1)}</g><rect x="232" y="342" width="1" height="1" fill="none"/></g>'
    body+=f'<path d="M{x+52},{Y+330*PWd} H{x+172}" stroke="#fff" stroke-width="0"/>'
    cx=x+125*PWd;body+=f'<rect x="{x+40}" y="{Y+262}" width="140" height="48" fill="url(#fade)"/>'+T(cx,Y+346,names[i][0],18,650,TEXT,'middle')
    for j,l in enumerate(names[i][1]): body+=T(cx,Y+370+j*20,l,15,400,SUB,'middle')
P=lambda i,x,y:(round(XS[i]+x*PWd,1),round(Y+y*PWd,1))
body+=lab(190,150,*P(0,84,100),['Glans wing'],a='end')+lab(190,204,*P(0,121,128),['Urethral plate'],a='end')+lab(190,258,*P(0,123,187),['Hypospadiac','meatus'],a='end')+lab(190,330,*P(0,46,176),['Dorsal hooded','prepuce'],a='end')
body+=lab(1122,Y+34,*P(3,127,40),['New','meatus'])+lab(1122,Y+214,*P(3,172,206),['Dartos','flap'])+lab(XS[1]+214,Y+150,*P(1,125,120),[],a='start')[:0]
# sections
SY=Y+480
def sec(cx,cy,kind):
    g=f'<g transform="translate({cx} {cy}) scale(1.12)">'
    wing="C-48,-66 -84,-44 -86,2 C-88,48 -46,70 0,70 C46,70 88,48 86,2 C84,-44 48,-66"
    out={1:f"M-13,-60 {wing} 13,-60 C8,-58 6,-50 0,-50 C-6,-50 -8,-58 -13,-60Z",2:f"M-25,-58 {wing} 25,-58 C17,-55 12,-49 6,-47 L0,-12 L-6,-47 C-12,-49 -17,-55 -25,-58Z",3:f"M-3,-63 {wing} 3,-63 C2,-60 1,-58 0,-56 C-1,-58 -2,-60 -3,-63Z"}[kind]
    g+=f'<clipPath id="sc{kind}"><path d="{out}"/></clipPath><g clip-path="url(#sc{kind})"><use href="#spg" transform="translate(-160 -110) scale(.46)"/><path d="{out}" fill="none" stroke="#E7AFA6" stroke-width="13"/><path d="{out}" fill="none" stroke="#C98684" stroke-width="13" stroke-dasharray="0" opacity="0"/></g><path d="{out}" fill="url(#secv)" {ink} stroke-width="1.5"/>'
    ep=lambda d:f'<path d="{d}" fill="none" stroke="#A9675C" stroke-width="7.6" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#F8D6CC" stroke-width="5.4" stroke-linecap="round" stroke-linejoin="round"/>'
    if kind==1: g+=ep("M-11,-59 C-7,-57 -5,-49.5 0,-49.5 C5,-49.5 7,-57 11,-59")
    if kind==2: g+=f'<path d="M-6,-47 L0,-12 L6,-47Z" fill="{RAW}" stroke="#6E1F1E" stroke-width="1.1" stroke-linejoin="round"/>'+ep("M-23,-57 C-16,-54.5 -12,-49 -7,-47.5")+ep("M23,-57 C16,-54.5 12,-49 7,-47.5")
    if kind==3:
        g+=f'<path d="M-24,-40 C-24,-56 -10,-58 0,-58 C10,-58 24,-56 24,-40 C24,-8 -24,-8 -24,-40Z" fill="url(#dar)" stroke="#9C6B3C" stroke-width="1"/>'
        g+=f'<circle cy="-34" r="16.5" fill="#F8D6CC" stroke="#A9675C" stroke-width="1.1"/><path d="M-8.5,-19.9 A16.5,16.5 0 0 0 8.5,-19.9 L5.6,-24.6 A11,11 0 0 1 -5.6,-24.6Z" fill="{RAW}" stroke="#6E1F1E" stroke-width=".8"/><circle cy="-34" r="11" fill="#fff" stroke="#A9675C" stroke-width=".9"/><circle cy="-34" r="8.4" fill="#BFDCEC" {ink} stroke-width="1.2"/><circle cy="-34" r="4.2" fill="#fff" stroke="#6C9DBB" stroke-width=".9"/><path d="M-3.4,-52 L3.4,-49" stroke="{SUT}" stroke-width="1.9" stroke-linecap="round"/><path d="M-4,-59.6 L4,-57" stroke="{SUT}" stroke-width="1.9" stroke-linecap="round"/>'
    return g+'</g>'
secs=[('Narrow plate',['Too tight to roll','into a tube.']),('Incised plate',['The midline incision','opens and the plate','widens.']),('Tubularized',['Rolled over a catheter.','The raw strip','re-epithelializes.'])]
body+=f'<path d="M40,{SY-46}H1160" stroke="{RULE}"/>'+T(40,SY-18,'Urethral plate in cross-section, ventral side up',16.5,650,SUB)
for i,(n,ls) in enumerate(secs):
    x=52+i*384;body+=sec(x+100,SY+92,i+1)+T(x+214,SY+62,n,18,650)
    for j,l in enumerate(ls): body+=T(x+214,SY+87+j*21,l,15.5,400,'#443B39')
defs=f'''<clipPath id="skc"><path d="{SKIN}"/></clipPath><clipPath id="tp"><rect x="-10" y="-20" width="270" height="362"/></clipPath><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".8" stop-color="#fff"/></linearGradient>
<linearGradient id="skn" gradientUnits="userSpaceOnUse" x1="30" y1="0" x2="220" y2="0"><stop offset="0" stop-color="#DCA78D"/><stop offset=".28" stop-color="#F7D9C6"/><stop offset=".62" stop-color="#F2CBB4"/><stop offset="1" stop-color="#D59A80"/></linearGradient>
<linearGradient id="hood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#D9A088"/><stop offset=".3" stop-color="#EFC4AE"/><stop offset=".7" stop-color="#E9B9A2"/><stop offset="1" stop-color="#CE927A"/></linearGradient>
<radialGradient id="gl" cx=".38" cy=".35" r=".8"><stop offset="0" stop-color="#EDB4B1"/><stop offset=".6" stop-color="#DC9494"/><stop offset="1" stop-color="#BC6E72"/></radialGradient>
<linearGradient id="pl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E9AFA2"/><stop offset=".5" stop-color="#F8D6CC"/><stop offset="1" stop-color="#E9AFA2"/></linearGradient>
<linearGradient id="tube" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#D9978B"/><stop offset=".4" stop-color="#F9DAD1"/><stop offset="1" stop-color="#CF8A7E"/></linearGradient>
<linearGradient id="dar" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F9E2B4"/><stop offset="1" stop-color="#EDC283"/></linearGradient>
<radialGradient id="secv" cx=".4" cy=".34" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".15"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#5A1E1A" stop-opacity=".28"/></radialGradient>
{embed('spongy.webp',0,0,700,460).replace('<image ','<image id="spg" ')}'''
H=SY+200
pathlib.Path('tip-snodgrass.svg').write_text(page(H,'Tubularized incised plate repair (TIP, Snodgrass)','Distal hypospadias, ventral view. Glans at the top.',body,defs))
