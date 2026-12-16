import re,pathlib,math
H=pathlib.Path(__file__).parent
b=(H/'male-sagittal.svg').read_text()
inner=re.search(r'<svg[^>]*>(.*)</svg>',b,re.S).group(1)
# warm the original grey airbrush shading; neutralise the blue/magenta raster
n=[-1]
def im(m):
    i=re.search(r'data-i="(\d+)"',m.group(0)); i=int(i.group(1)) if i else -1
    f={27:'bone',0:'warm',2:'warm',61:'warm',58:'warm'}.get(i)
    return m.group(0).replace('<image','<image filter="url(#%s)"'%f,1) if f else m.group(0)
m21=re.search(r'<image[^>]*data-i="21"[^>]*?(/>|></image>)',inner).group(0)
R='<clipPath id="svz"><path d="M410,279 L403,262 L420,236 L434,208 L464,208 L464,279Z"/></clipPath>'
inner=inner.replace(m21,m21+R+'<g clip-path="url(#svz)">'+m21.replace('<image','<image filter="url(#tan)"',1).replace('data-i="21"','data-i="99"')+'</g>')
inner=re.sub(r'<image[^>]*>',im,inner)
inner=re.sub(r'(<rect[^>]*data-i="6"[^>]*)',lambda m:re.sub(r'style="[^"]*"','',m.group(1)).replace('<rect','<rect style="fill:#DDA798"',1),inner)
INK='#3B2F2E';F="font-family=\"Inter,'Helvetica Neue',Helvetica,Arial,sans-serif\""
def T(x,y,s,size=17,w=400,c='#26201F',a='start'): return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{a}" {F}>{s}</text>'
defs='''<defs>
<filter id="warm" color-interpolation-filters="sRGB"><feColorMatrix values=".34 0 0 0 .66  0 .98 0 0 .02  0 0 1.2 0 -.2  0 0 0 1 0"/></filter>
<filter id="bone" color-interpolation-filters="sRGB"><feColorMatrix values=".96 0 0 0 0  0 .92 0 0 0  0 0 .9 0 0  0 0 0 1 0"/></filter><filter id="bowel" color-interpolation-filters="sRGB"><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0"/></filter>
<filter id="tan" color-interpolation-filters="sRGB"><feColorMatrix values=".12 .3 .1 0 .46  .1 .26 .1 0 .36  .1 .24 .1 0 .32  0 0 0 1 0"/></filter>
<filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="1.6"/><feOffset dx="1" dy="1.8"/><feComponentTransfer><feFuncA type="linear" slope=".28"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="prb" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#EAF5FB"/><stop offset=".45" stop-color="#B9DAEC"/><stop offset="1" stop-color="#6FA5C6"/></radialGradient>
<linearGradient id="cuf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8DB9D3"/><stop offset=".3" stop-color="#E3F1F8"/><stop offset=".65" stop-color="#B7D6E7"/><stop offset="1" stop-color="#6C9DBB"/></linearGradient>
<linearGradient id="pmp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7FB0CC"/><stop offset=".35" stop-color="#EAF5FA"/><stop offset=".7" stop-color="#B4D4E6"/><stop offset="1" stop-color="#6B9CBA"/></linearGradient>
<linearGradient id="blk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#AEB9C0"/><stop offset=".35" stop-color="#F7F9FA"/><stop offset="1" stop-color="#A3AEB6"/></linearGradient>
<radialGradient id="sp" cx=".45" cy=".4" r=".7"><stop offset="0" stop-color="#E9BDB2"/><stop offset="1" stop-color="#CF9186"/></radialGradient>
</defs>'''
bladder='<path d="M256,178 C258,169 270,164 292,158 C330,150 372,148 408,139 C432,136 449,148 451,164 C452,186 446,202 434,220 C422,236 404,250 388,253 C372,255 356,250 342,240 C320,226 300,210 278,200 C264,196 256,188 256,178Z" fill="#DDA596" opacity=".85"/>'
# bladder wall fill goes after the first shading images, before outlines
k=inner.index('data-i="1"'); k=inner.rindex('<path',0,k)
j=inner.index('data-i="3"'); j=inner.rindex('<path',0,j)

def tube(d):
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="5.6" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#C5DFEC" stroke-width="4.2" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#F4FAFD" stroke-width="1.2" stroke-linecap="round" transform="translate(-.8 -.8)"/>'
def conn(x,y,r): return f'<g transform="translate({x} {y}) rotate({r})"><rect x="-6" y="-3.8" width="12" height="7.6" rx="1.6" fill="url(#blk)" stroke="{INK}" stroke-width=".8"/><path d="M-2,-3.8V3.8M2,-3.8V3.8" stroke="{INK}" stroke-width=".5"/></g>'
t_prb='M229,219 C225,238 226,262 236,288 C246,312 268,330 279,346 C284,354 285,362 285,372'
t_cuf='M341,318 C334,296 312,276 284,266 C262,259 244,262 244,278 C245,300 274,322 287,342 C292,351 292,362 292,372'
dev=f'''<g filter="url(#sh)">{tube(t_cuf)}{tube(t_prb)}{conn(232.5,278,70)}{conn(263,260.8,4)}</g>
<g filter="url(#sh)"><path d="M232,171 C248,171 258,182 258,196 C258,210 247,221 233,221 C218,221 207,210 207,196 C207,182 217,171 232,171Z" fill="url(#prb)" stroke="{INK}" stroke-width="1.1"/><path d="M217,186 C221,179 227,176 233,176" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".9"/><path d="M226,220 l6,0 l-1,5 l-4.4,0z" fill="url(#blk)" stroke="{INK}" stroke-width=".7"/></g>
<g filter="url(#sh)" transform="translate(344 331) rotate(9)">
<path d="M-14,-18 C-8,-20.5 8,-20.5 14,-18 C16.5,-10 16.5,11 14,19 C8,22 -8,22 -14,19 C-16.5,11 -16.5,-10 -14,-18Z" fill="url(#cuf)" stroke="{INK}" stroke-width="1.1"/>
<path d="M-14.6,-7 C-6,-4.6 6,-4.6 14.6,-7 M-15.4,5 C-6,8 6,8 15.4,5" fill="none" stroke="#4F7F9C" stroke-width=".9"/>
<path d="M-10.5,-18.6 V20.2 M10.5,-18.6 V20.2" stroke="#4F7F9C" stroke-width=".5" stroke-dasharray="1.6 1.3"/>
<rect x="-5" y="-21.5" width="10" height="6.4" rx="2" fill="url(#blk)" stroke="{INK}" stroke-width=".8"/></g>
<g filter="url(#sh)"><path d="M281,396 C274,402 271,414 273,426 C275,438 281,444 288.5,444 C296,444 302,438 304,426 C306,414 303,402 296,396Z" fill="url(#pmp)" stroke="{INK}" stroke-width="1.1"/><path d="M279,407 C277,415 277,424 280,432" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" opacity=".9"/>
<rect x="278" y="371" width="21" height="27" rx="4" fill="url(#blk)" stroke="{INK}" stroke-width="1.1"/><ellipse cx="288.5" cy="384" rx="4.6" ry="5.4" fill="#DDE5EA" stroke="{INK}" stroke-width=".9"/></g>'''
S=1.62; OX=232-170*S; OY=112-52*S
P=lambda x,y:(round(OX+x*S,1),round(OY+y*S,1))
def lab(lines,tx,ty,x,y,a='start',bold=False,blue=False):
    px,py=P(x,y); ex=tx+(-10 if a=='start' else 10)
    s=f'<path d="M{ex},{ty-6} L{px},{py}" stroke="#fff" stroke-width="3.6"/><path d="M{ex},{ty-6} L{px},{py}" stroke="#26201F" stroke-width="1.15"/><circle cx="{px}" cy="{py}" r="2.8" fill="#26201F" stroke="#fff" stroke-width="1"/>'
    for i,l in enumerate(lines): s+=T(tx,ty+i*21,l,18 if i==0 else 15.5,(650 if bold else 450) if i==0 else 400,('#185FA5' if blue else '#26201F') if i==0 else '#554B49',a)
    return s
L=''.join([
 lab(['Pressure-regulating','balloon'],30,250,212,192,'start') if 0 else '',
])
def labL(lines,ty,x,y,blue=False,sub=None):
    px,py=P(x,y); s=f'<path d="M206,{ty-6} L{px},{py}" stroke="#fff" stroke-width="3.6"/><path d="M206,{ty-6} L{px},{py}" stroke="#26201F" stroke-width="1.15"/><circle cx="{px}" cy="{py}" r="2.8" fill="#26201F" stroke="#fff" stroke-width="1"/>'
    for i,l in enumerate(lines): s+=T(198,ty+i*22,l,17.5,650 if blue else 450,'#185FA5' if blue else '#26201F','end')
    for i,l in enumerate(sub or []): s+=T(198,ty+len(lines)*22+i*19-1,l,15,400,'#554B49','end')
    return s
L+=labL(['Pressure-regulating','balloon'],262,211,196,True,['pressure range','per device IFU'])
L+=labL(['Pubic symphysis'],408,276,236)
L+=labL(['Tubing'],478,243,300)
L+=labL(['Control pump'],700,276,418,True,['in the scrotum;','squeeze to void'])
L+=lab(['Bladder'],975,200,405,175)
L+=lab(['Prostate'],975,330,409,268)
L+=lab(['Rectum'],975,270,515,185)
L+=lab(['Cuff','occludes the bulbar urethra'],975,520,357,336,bold=True,blue=True)
L+=lab(['Bulbar urethra'],975,470,372,323)
L+=lab(['Corpus spongiosum'],975,600,395,348)
L+=labL(['Deactivation button'],628,285,382)
# cuff cross-sections
def xs(cx,cy,state):
    R=58; g=f'<g transform="translate({cx} {cy})">'
    g+=f'<circle r="{R}" fill="#F2F6F8" stroke="{INK}" stroke-width="1.6"/><circle r="{R-5}" fill="#F8E9E2" stroke="#8FA6B3" stroke-width="1"/>'
    d={'closed':30,'open':9,'half':20}[state]
    r=R-5-d
    if state=='open': r=R-5-7
    g+=f'<circle r="{r+1}" fill="url(#sp)"/>'
    for a in (-90,30,150):
        # pillow hugging the backing: outer arc, inner bulge
        w=57; a0,a1=math.radians(a-w),math.radians(a+w); Ro=R-5.5
        x0,y0,x1,y1=Ro*math.cos(a0),Ro*math.sin(a0),Ro*math.cos(a1),Ro*math.sin(a1)
        q=(2*(r-1)-Ro*math.cos(math.radians(w)))  # control radius so the mid point sits on r
        qx,qy=q*math.cos(math.radians(a)),q*math.sin(math.radians(a))
        g+=f'<path d="M{x0:.1f},{y0:.1f} A{Ro},{Ro} 0 0 1 {x1:.1f},{y1:.1f} Q{qx:.1f},{qy:.1f} {x0:.1f},{y0:.1f}Z" fill="url(#prb)" stroke="{INK}" stroke-width="1.1"/>'
    if state=='closed': g+=f'<path d="M-11,0 C-6,-1.6 6,-1.6 11,0 C6,1.6 -6,1.6 -11,0Z" fill="#8A3F3A" stroke="{INK}" stroke-width=".9"/>'
    if state=='half': g+=f'<path d="M-12,0 C-7,-5 7,-5 12,0 C7,5 -7,5 -12,0Z" fill="#F6E58E" stroke="{INK}" stroke-width="1"/>'
    if state=='open': g+=f'<path d="M-17,0 C-14,-13 14,-13 17,0 C14,13 -14,13 -17,0Z" fill="#F6E58E" stroke="{INK}" stroke-width="1.1"/>'
    return g+f'<rect x="-9" y="{-R-9}" width="18" height="12" rx="3" fill="url(#blk)" stroke="{INK}" stroke-width="1.1"/></g>'
B=''
for i,(st,h,ls) in enumerate([('closed','1. At rest',['Cuff is fluid filled.','The urethra is closed','and the patient is','continent.']),('open','2. To void',['Squeezing the pump moves','fluid from the cuff to the','balloon. The cuff opens.']),('half','3. Automatic refill',['Fluid returns gradually','from the balloon and','the cuff closes again.'])]):
    x=40+i*384; B+=xs(x+68,932,st)+T(x+146,892,h,18,650)
    for j,l in enumerate(ls): B+=T(x+146,917+j*21,l,15.5,400,'#443B39')
W,Hh=1200,1016
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" role="img">{defs}<rect width="{W}" height="{Hh}" fill="#fff"/>
{T(40,50,'Artificial urinary sphincter (AMS 800): three components',27,700)}{T(40,80,'Midsagittal male pelvis. The cuff, control pump and pressure-regulating balloon are connected by tubing and filled with fluid.',16.5,400,'#554B49')}
<g transform="translate({OX} {OY}) scale({S})">{inner}{dev}</g>{L}
<path d="M40,822H1160" stroke="#D8D0CC"/>{T(40,850,'Cuff and urethra in cross-section',16.5,650,'#554B49')}{B}</svg>'''.replace('xlink:href','href')
(H/'scenes/aus-components.svg').write_text(svg)
